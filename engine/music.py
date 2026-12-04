"""배경음악 + 효과음 (직접 합성, 저작권 없음). 사용: music.py '[events, dur]' out.wav"""
import json, sys, wave, subprocess
import numpy as np
sr = 44100
ev, dur = json.loads(sys.argv[1]); OUT = sys.argv[2]
N = int(sr * dur); t = np.arange(N) / sr
rng = np.random.default_rng(1)
L = np.zeros(N); R = np.zeros(N)
bpm = 112; beat = 60 / bpm; bar = beat * 4
def mtof(m): return 440 * 2 ** ((m - 69) / 12)
def add(sig, start, gain=1.0, pan=0.0):
    i = int(start * sr); j = min(N, i + len(sig))
    if i >= N or j <= i: return
    L[i:j] += sig[:j - i] * gain * (1 - pan) ; R[i:j] += sig[:j - i] * gain * (1 + pan)
def lp(x, a):  # one-pole lowpass
    y = np.zeros_like(x); acc = 0.0
    for k in range(len(x)): acc += a * (x[k] - acc); y[k] = acc
    return y
def saw(f, n): ph = (np.arange(n) * f / sr) % 1; return 2 * ph - 1

# instruments
kt = np.arange(int(.35 * sr)) / sr
KICK = np.sin(2 * np.pi * (45 * kt + 90 / 28 * (1 - np.exp(-kt * 28)))) * np.exp(-kt * 9)
ct = np.arange(int(.25 * sr)) / sr
CLAP = rng.normal(0, 1, len(ct)) * np.exp(-ct * 22); CLAP = CLAP - lp(CLAP, .15)
ht = np.arange(int(.06 * sr)) / sr
HAT = rng.normal(0, 1, len(ht)) * np.exp(-ht * 70); HAT = HAT - lp(HAT, .5)

prog = [(57, [57, 60, 64, 67]), (53, [53, 57, 60, 64]), (48, [48, 52, 55, 59]), (55, [55, 59, 62, 66])]  # Am9-ish, Fmaj7, Cmaj7, G
nb = int(dur / bar) + 1
pad_n = int(bar * sr)
duck = np.ones(N)
for b in range(nb):
    s = b * bar; root, ch = prog[b % 4]
    # pad
    pt = np.arange(pad_n) / sr
    pad = sum(saw(mtof(m), pad_n) + saw(mtof(m) * 1.004, pad_n) for m in ch)
    pad = lp(pad, .035) * np.minimum(pt / .4, 1) * np.minimum((bar - pt) / .2, 1)
    add(pad * .05, s, pan=0)
    # bass on eighths
    for k in range(8):
        n8 = int(beat / 2 * sr); bt = np.arange(n8) / sr
        bs = lp(saw(mtof(root - 12), n8), .08) * np.exp(-bt * 6)
        add(bs * .22, s + k * beat / 2)
    # pluck arp 16ths
    arp = [ch[0] + 12, ch[2] + 12, ch[1] + 12, ch[3] + 12]
    for k in range(16):
        n16 = int(.3 * sr); pt2 = np.arange(n16) / sr
        pl = (np.sin(2 * np.pi * mtof(arp[k % 4]) * pt2) + .3 * np.sin(4 * np.pi * mtof(arp[k % 4]) * pt2)) * np.exp(-pt2 * 14)
        add(pl * .045, s + k * beat / 4, pan=.35 if k % 2 else -.35)
    for k in range(4):
        st = s + k * beat
        if st > 0.2:  # leave a breath at the very start
            add(KICK * .55, st)
            i = min(N, int(st * sr)); j = min(N, i + int(.25 * sr))
            if j > i: duck[i:j] = np.minimum(duck[i:j], .45 + .55 * np.linspace(0, 1, j - i) ** .5)
        if k in (1, 3): add(CLAP * .18, st)
        add(HAT * .10, st + beat / 2, pan=.2)
        add(HAT * .05, st + beat / 4 * 3, pan=-.2)

# sidechain on everything except kick: approximate by applying duck then re-adding kick is costly; apply mild duck globally
L *= duck ** .6; R *= duck ** .6

# SFX
for (tm, kind) in ev:
    if kind == 'whoosh':
        n = int(.55 * sr); x = rng.normal(0, 1, n); env = np.sin(np.linspace(0, np.pi, n)) ** 2
        sw = np.concatenate([lp(x[:n // 2], .05), lp(x[n // 2:], .25)]) * env
        add(sw * .35, tm - .12, pan=0)
    else:
        n = int(.12 * sr); pt = np.arange(n) / sr
        pop = np.sin(2 * np.pi * (900 * pt - 2500 * pt ** 2)) * np.exp(-pt * 35)
        add(pop * .12, tm)

mix = np.stack([L, R], 1)
fade = np.minimum(1, (dur - t) / 1.2)[:, None] * np.minimum(1, t / .05)[:, None]
mix *= fade; mix = np.tanh(mix / np.abs(mix).max() * 1.6) * .85
w = wave.open(OUT, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((mix * 32767).astype(np.int16).tobytes()); w.close()
print('ok', dur)
