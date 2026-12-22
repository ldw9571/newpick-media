# 뉴픽분양 (@newpickbunyang) 운영 플레이북

예약 작업이 매주 새 세션에서 이 문서를 읽고 콘텐츠를 만든다. 이 문서만 보고도 끝까지 할 수 있게 쓴다.

## 기본 정보
- 인스타: @newpickbunyang (비즈니스 계정, 분양·청약 정보, 전국 대상)
- Metricool brandId / blogId: **8566567** (계정 newpickbunyang@gmail.com), 타임존 Asia/Seoul
- 미디어 호스팅: 이 저장소(공개). 파일을 `YYYY-MM/` 폴더에 커밋·푸시한 뒤
  `https://raw.githubusercontent.com/ldw9571/newpick-media/main/YYYY-MM/파일명` 을 Metricool `media`에 넣는다.
  (Metricool이 받아서 자체 서버로 옮긴다. 푸시가 끝난 뒤에 예약할 것)
  (비공개 저장소라면 `gh api repos/<owner>/<repo>/contents/<경로> --jq .download_url`로 받은 임시 링크를 바로 넣어도 된다. Metricool이 예약 생성 시점에 복사해 가는 것을 2026-12-14 확인함)
  **저장소는 반드시 공개(Public)여야 한다.** Metricool이 "not publicly accessible" 오류를 내면 `gh api repos/ldw9571/newpick-media --jq .private`로 확인하고, true면 예약을 멈추고 보고 첫 줄에 "GitHub 저장소가 비공개로 바뀌어 업로드 못 했어요. Settings → Change visibility → Public으로 돌려주세요"라고 알린다.
- 브랜드: 어두운 배경 + 빨강(240,58,72)→주황(255,138,52) 그라데이션, 노랑(255,214,64) 포인트. 엔진에 이미 들어 있음.

## 주간 슬롯 (모두 19:10 KST)
**⛔ 절대 규칙 (사장님 지시 2026-12-09, 12-15 두 번 지적): 모든 게시물은 릴스(영상)로 만든다. 공고 소개·단지 소개·청년주택 등 어떤 주제든 카드뉴스(사진 여러 장 `type:"POST"`)로 올리지 않는다. `carousel.py`는 쓰지 않는다. 사장님이 "카드뉴스로"라고 그 대화에서 직접 말한 경우만 예외.**
- 예약 직전 최종 확인: `instagramData.type`이 `REEL`(또는 `TRIAL_REEL`)이고 `media`가 `.mp4` 하나인지 확인한다. `.jpg`가 들어 있으면 예약하지 말고 릴스로 다시 만든다.
**1일 1릴스 (사장님 지시 2026-12-22). 매일 19:10 KST, 하루에 한 번 실행되는 작업이 '내일' 릴스 1개를 만든다.**
| 요일 | 콘텐츠 |
|---|---|
| 월 | 꿀팁: "나도 해당될까?" 자격 체크 (질문형) |
| 화 | 꿀팁: 청약 실수·손해 방지 |
| 수 | 지난주 1순위 경쟁률 (흥행 vs 미달) |
| 목 | 꿀팁 또는 비교 (분양가·지역) |
| 금 | 다음 주 무순위·줍줍 |
| 토 | 이번 주 가장 주목할 공고 1곳 (신청 정보 + 첫 댓글 링크) |
| 일 | 다음 주 청약 일정 |
- 12월 데이터: 질문형 꿀팁(가점 계산 117회)이 가장 잘 됐다. 애매하면 질문형 꿀팁을 고른다.

꿀팁 주제 후보(안 쓴 것부터): 특별공급 종류 한눈에(신혼·생애최초·다자녀·신생아), 1순위 조건 체크리스트, 청약 실수 TOP5(중복 신청·부적격), 추첨제 vs 가점제, 무순위 자격, 당첨 후 계약까지 일정, 전매제한·실거주의무 기본, 같은 84㎡ 지역별 분양가 비교, 3기 신도시 진행 상황.
이미 쓴 주제는 `specs/` 파일명으로 확인 (gajeom=가점 계산, money=계약금·중도금·잔금).

## Metricool 무료 플랜 한도 (중요)
- 무료 플랜은 **한 달에 실제로 발행된 게시물 20개까지**(매월 1일 초기화). 유료(Starter)로 바꾸면 이 섹션은 무시.
- 예약 전에 이번 달 발행·예약 개수를 센다. 남은 자리가 부족하면 우선순위대로만 채운다:
  1) 일 청약 일정 2) 수 경쟁률 3) 금 줍줍 4) 월 꿀팁 5) 토 공고 6) 화 꿀팁 7) 목 꿀팁. 뺀 슬롯은 보고에 "한도 때문에 건너뜀"이라고 적는다.
  - 1일 1릴스는 한 달 30개라 무료 한도(20개)를 넘는다. 남은 자리 ÷ 남은 날로 하루씩 판단하고, 한도가 막히면 보고 첫 줄에 "Metricool Starter(월 $20~25)로 올리면 매일 올릴 수 있어요"라고 알린다.

## 작업 순서
1. 이 저장소를 add_repo(ldw9571/newpick-media, push) 후 clone. `pip install --break-system-packages pillow numpy` 필요 시. 한글 폰트는 `/usr/share/fonts/opentype/noto/NotoSansCJK-*.ttc` (index=1이 KR).
2. Metricool `getScheduledPosts`(brandId 8566567)로 앞으로 7일 예약 확인 → **이미 차 있는 슬롯·이미 다룬 주간은 건너뛴다.**
3. 리서치 (WebSearch). 일정: 리얼투데이·부동산114 "분양캘린더 N월 N째 주" 기사, 청약홈 기준 정리 사이트. 경쟁률: 청약홈 집계를 인용한 기사(파이낸셜뉴스, 이투데이 등). 줍줍: "무순위 청약 N월" 검색.
   - **숫자·날짜는 두 곳 이상에서 맞춰 본다.** 하나뿐이면 영상/캡션에 "청약홈 기준, 모집공고 확인" 문구 필수.
   - 1순위 평균 경쟁률과 1·2순위 합산·주택형 최고 경쟁률을 섞지 않는다. 어떤 기준인지 화면에 적는다.
   - 뉴스 사진·조감도 등 남의 이미지 사용 금지. 텍스트·그래픽만.
4. `specs/YYYY-MM-DD_주제.json` 작성 (아래 형식, 기존 specs 참고).
5. 렌더:
   - 릴스: `python3 engine/reel.py specs/X.json /tmp/out/X preview` → contact.jpg를 Read로 보고 글자 잘림·겹침 확인 → `python3 engine/reel.py specs/X.json /tmp/out/X` (음악·효과음 자동)
   - 카드뉴스: `python3 engine/carousel.py specs/X.json /tmp/out/X` → contact.jpg 확인
6. 결과물을 `YYYY-MM/`에 복사, 커밋(“Co-Authored-By” 줄 포함), push.
7. Metricool `createScheduledPost` — 릴스 종류:
   - **꿀팁·분석 릴스(화·목): `instagramData.type="REEL"`** — 오래 두고 보는 콘텐츠라 프로필 피드를 채우는 역할.
   - **시기성 릴스(일 일정·수 경쟁률·금 줍줍): 현재 `"TRIAL_REEL"`** (팔로워가 적은 초기 단계라 비팔로워에게 먼저 노출). `isAiGenerated:false`.
   - ⚠ **2026-12-09 트라이얼 릴스가 "does not meet the trial reel follower requirement" 오류로 발행 실패.** 인스타가 트라이얼 릴스를 허용할 때까지는 시기성 릴스도 `"REEL"`로 예약한다 (2026-12-12 실행부터 적용).
   - **자동 전환 규칙 (사장님 승인됨):** 토요일 실행 때 Metricool 분석으로 인스타 팔로워 수를 확인해서 **500명 이상이면** 이후 릴스를 `"REEL"`로 바꾼다. 이 문서의 위 줄을 "현재 REEL"로 고쳐 커밋·푸시하고, 보고 첫 줄에 "팔로워 500명 돌파로 일반 릴스로 전환했어요"라고 알린다. 한 번 전환하면 다시 트라이얼로 돌아가지 않는다.
   - 트라이얼 릴스 자동 공유(shareTrialAutomatically)는 API로 켜지지 않는다. 성과 보고에서 반응 좋은 트라이얼 릴스가 있으면 "인스타 앱에서 팔로워에게 공유하세요"라고 알린다.
   - **현재 승인 모드: `draft: false` (자동 게시, 사장님 승인 2026-12-22).** 확인 없이 바로 게시된다. 그래서 숫자·날짜 대조와 미리보기 확인을 더 꼼꼼히 한다.
8. 마지막에 한국어로 짧게 보고: 만든 콘텐츠, 예약 시간, 확인 필요한 점, Metricool 플래너 링크.

## 캡션 규칙
- 첫 줄: 훅(숫자·질문). 본문: ✔ 목록. 끝: **💬 댓글 유도 질문 한 줄(필수, 답하기 쉬운 질문: 점수·지역·경험·의견)** + 📌 저장 유도 + ※ 확인 문구.
- 예: "💬 계산해 보니 몇 점 나왔나요?", "💬 여러분 지역은 어디인가요? 댓글로 남겨주시면 다음 주에 정리해 드릴게요"

## 올리는 시간 최적화
- 2026-12-26 이후 토요일 실행부터: Metricool `getBestTimeToPostByNetwork`(instagram)와 최근 게시물 성과를 보고, 반응이 가장 좋은 시간대가 19:10과 1시간 이상 다르면 새 예약은 그 시간으로 잡고 보고에 바뀐 시간을 적는다.
- **해시태그는 5개까지** (인스타 제한). 예: #청약 #아파트청약 #내집마련 + 주제 태그 2개.
- **📎 실제 신청 정보 필수 (사장님 지시 2026-12-14).** "청약홈 접속 → 단지명 검색" 같은 누구나 아는 안내만 쓰면 안 된다. 게시물에 나오는 **공고마다** 아래를 공고 원문(공식 상세 페이지)에서 직접 확인해 넣는다:
  - 단지/주택명 · 위치 · 세대수(이번 공급분) · 전용면적
  - 금액: 분양가(주택형별 최고가) 또는 보증금·월세 범위
  - 일정: 특공/1순위/2순위 또는 접수 시작·마감(시각까지), 당첨 발표, 계약
  - 자격 한 줄: 거주지역·세대주·통장·소득 등 핵심
  - 문의처: 공고문에 적힌 견본주택·기관 전화번호, 공식 홈페이지
  - **공식 상세 페이지 주소(정확한 링크)**:
    - 청약홈 분양: `https://www.applyhome.co.kr/ai/aia/selectAPTLttotPblancDetail.do?houseManageNo=<주택관리번호>&pblancNo=<공고번호>` (주택관리번호는 청약홈·기사·정리 사이트에서 확인 후 WebFetch로 열어 내용 대조)
    - LH 임대·분양: `https://apply.lh.or.kr/lhapply/apply/wt/wrtanc/selectWrtancInfo.do?panId=<panId>&ccrCnntSysDsCd=03&uppAisTpCd=<..>&aisTpCd=<..>&mi=1026` (panId는 검색으로 찾고 WebFetch로 대조)
    - SH·GH·지자체: 해당 공고 게시글 주소
  - 주소는 인스타 캡션에서 눌리지 않으므로 **`firstCommentText`(첫 댓글)에 "단지명 — 주소" 목록으로 넣고**, 캡션에는 "공고 바로가기 주소는 첫 댓글에 있어요"라고 쓴다.
  - 여러 단지를 다루는 일정 총정리·줍줍 릴스도 단지마다 위 정보를 첫 댓글(최대 2,200자)에 정리한다. 상세 주소를 못 찾은 단지는 "공고명 정확히: [공고명]"과 기관 이름을 적고 보고에 "링크 못 찾음"으로 남긴다.
  - 공식 원문으로 확인 못 한 숫자는 쓰지 않는다.
- 상식·결과 게시물(가점, 계약금, 경쟁률 등)도 "어디서 확인하는지"를 정확한 메뉴 경로나 상세 주소로 적는다.
- 광고 현장(돈 받은 게시물)은 첫 줄에 "광고" 또는 "#광고" 표시 필수, 과장 표현(확정 수익, 무조건 오른다 등) 금지.

## 스펙 형식
릴스 (`reel.py`): `{"output": "파일.mp4", "scenes": [...]}`
- `hook`: chip, line1, big(카운트업은 "{n}" + count_to), line2, line3?, sticker?
- `list`: tag, title, count, rows: [[이름, 설명, 박스라벨, 박스값, 노트?]], h?(4개면 200, gap 26)
- `alert`: badge, title1, title2, chips[≤6], box_title, box_sub
- `cta`: line1, line2, notes[]
- **⭐ 기본 형식 = 짧은 릴스 (2026-12-22부터).** 12월 데이터: 3초 안에 넘긴 비율 90~96%, 평균 시청 2~5초. 그래서 8~12초, 메시지 하나.
  `{"fast": true, "scenes": [punch 1.8초 → list 또는 alert 1~2개(각 3.4~3.8초, 행 3개 이하, 노트 없이) → end 1.6초]}`
  - `punch`: `{"type":"punch","dur":1.8,"kicker":"청약 꿀팁","lines":["청약통장 있는데","1순위가 아니라고?"]}` — 0초부터 보이는 큰 한 문장(2줄, 줄당 12자 안팎). 질문·숫자·의외의 사실로. 장면 제목을 그대로 쓰지 말 것.
  - `end`: `{"type":"end","dur":1.6,"line1":"저장해 두고","line2":"청약 전에 체크!"}` — 첫 화면과 같은 배경이라 반복 재생이 자연스럽다.
  - `fast:true`면 전환 패널·label이 없고 애니메이션이 1.8배 빠르다. 자세한 숫자·자격·링크는 캡션과 첫 댓글로.
  - 표지: `python3 engine/reel.py specs/X.json OUT cover` → `cover.jpg`(punch 첫 프레임)를 `YYYY-MM/<이름>_cover.jpg`로 커밋, `videoThumbnailUrl`에 넣기.
  - 예시: `specs/2026-12-22_first_priority_short.json`, `specs/2026-12-23_competition_short.json`
- (예전 형식) `cover` 장면 + 긴 릴스 — 사장님이 길게 원할 때만: `{"type":"cover","dur":2.8,"chip":"1순위 12/15 · 16","lines":["서초 신축","남부터미널역 1분","8억대부터"],"pill":"12/16(수) 기타지역 1순위","sub":"서초 롯데캐슬 아트팰리스 · 146세대"}` — 주황→빨강 배경, 큰 흰 글씨 2~3줄(마지막 줄 노랑), 날짜 알약, 작은 설명. 줄마다 10자 안팎. 그다음 장면부터 list/alert/cta. (예전 `hook`은 쓰지 않는다)
- 표지 이미지: `python3 engine/reel.py specs/X.json /tmp/out/X cover` → `cover.jpg`를 `YYYY-MM/<이름>_cover.jpg`로 커밋하고, 예약 때 `videoThumbnailUrl`에 그 공개 주소를 넣는다 (프로필 격자에 이 표지가 보인다).
- 각 scene에 dur(초). 전체 18~26초 권장. 2번째 장면부터는 전환 패널 시간(약 0.5초)을 감안해 +0.6초.
- **`label`: 2번째~마지막 직전 장면마다 필수.** 전환 패널에 나오는 문구로 `["PART 1", "가장 뜨거웠던 곳은?"]` 형태. **장면 제목을 그대로 반복하지 말고** 궁금증을 주는 질문·예고 문구로 쓴다 (예: "반대로, 텅 빈 곳은?", "줍줍은 더 난리였어요", "세종은 4곳이 한 번에"). 마지막 cta 장면 앞에는 전환 패널이 자동으로 생략된다.

카드뉴스 (`carousel.py`): `{"prefix": "YYYY-MM-DD_주제", "slides": [...]}` (5~8장)
- `cover`: kicker, title(\n 줄바꿈, 마지막 줄 그라데이션), sub, hint
- `items`: num, title, items[{label, value, desc}], total?[라벨, 값]
- `table`: num, title, lead, rows[[왼쪽, 오른쪽]], footer
- `steps`: num, title, parts[{name, pct, amount, when, desc}] (3개)
- `example`: num, title, profile, rows[[l, r]], result[l, r], footer
- `cta`: title, accent, sub, footer
