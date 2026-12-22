# KIAT 산업기술 동향워치 · 검증 발행 복원 안내

[ZIP 내려받기](https://github.com/ASH-Aiden/policywiki-gpt_agent/archive/refs/heads/main.zip) · [검증 범위](restore-audit.md) · [직접 설치 절차](setup-chatgpt.md)

## 1. 설치 자료 만들기

전체 ZIP을 짧은 경로에 풀어 최상위 [restore.html](../../restore.html)을 브라우저로 연다. GitHub 파일 보기 화면에서는 소스만 보인다. 저장소의 `restore/` 폴더와 HTML을 같은 위치에 둔다. 설치 도구에는 서버 연결과 별도 패키지가 필요 없다. 이 작업과 정기 실행은 구분된다. 정기 실행은 ChatGPT 클라우드에서 진행한다.

최초 시험은 **검토용**을 선택하고 주소는 비워 둬도 된다. 생성한 `KIAT-private-review.zip`의 압축을 푼다. 설정 ZIP의 11개 파일을 아래처럼 사용한다.

| 파일 | 적용 위치와 용도 |
|---|---|
| 00_시작.md | 설치 순서와 해당 묶음의 실행 범위 |
| 01_이름과설명.txt | 이름·설명·시작 질문·모델 참고값·실제 확인할 스킬 13개 |
| 02_기본지침.txt | 새 에이전트의 Instructions에 전문을 붙여 넣는다. 계정별 설정이 포함된다 |
| 03_예약추가지침.txt | 정기 실행을 선택한 경우 ChatGPT 채널의 예약 추가 지침에 적용한다 |
| 04_검토시험.md | 단순 응답 진단과 실제 검토 회차의 요청문. 날짜는 실행할 회차로 지정한다 |
| references/KIAT_기본지침.md | 회차 적용 범위·일정·수집·중복·집필·조판·검증·전달 규칙 |
| references/KIAT_산업기술_정책브리프_동향워치_발행규격.md | 원문 판독량·선정·제목·본문·YAML·면 배치·출고 기준 |
| references/KIAT_완료메일_발송규격.md | 별도 승인된 회차의 발송 시점·제목·본문·첨부 규격 |
| references/KIAT_운영참조.md | 웹·메일링 목록, 수집 및 판정 기록, 선정목록, 회차 상태와 재개 |
| private/settings.json | 02에 들어간 설정의 보존본. 인증정보를 넣지 않는다 |
| private/run-state.example.json | 새 회차용 빈 상태 양식. 직전 회차의 실제 증거는 별도 보존한다 |

**첨부할 것은 references의 네 파일이다.** 02·03은 각 입력란에 넣는다. 같은 이름으로 이전 판본과 새 판본을 겹쳐 올리지 않는다. 실제 설치에서 사용할 수 있는 파일 형식과 도구를 확인한다. 설치 후 비공개 ZIP 및 출력은 권한이 있는 보관 위치로 옮긴다. GitHub에 올리지 않는다.

## 2. 도구와 스킬 연결

1. ChatGPT 워크스페이스 관리자가 **Admin → Plugins → Add → Import marketplace**에서 Source에 `https://github.com/ASH-Aiden/policywiki-gpt_agent`를 입력한다. Path는 비운다. 고정본을 복원한다면 ZIP을 받은 커밋과 같은 값을 선택한다. [루트 목록](../../.agents/plugins/marketplace.json)이 [통합판](../plugins/kiat-policy-publication/plugin.json)을 가리킨다.
2. 개별 Import results와 접근 정책을 확인하고 해당 환경에서 `kiat-policy-publication`을 설치한다. 같은 기능의 수집판·작성판·개인판을 중복 연결할 필요가 없다. [13개 목록과 순서](../config/agent.json)의 skills를 기준으로 하나씩 대조한다. GitHub에서 한 번 가져온 것만으로 실제 에이전트에 자동으로 연결됐다고 판단하지 않는다.
3. 새 비공개 에이전트에 01·02와 참조파일을 적용한다. 웹 검색·공식 PDF와 HTML 판독·클라우드 파일 읽기 및 Python 실행·전 쪽 시각 검토가 가능한지 확인한다. Gmail은 사용자 계정으로 직접 로그인하고 프로필·검색·본문·첨부 읽기 범위를 확인한다. 계정이 바뀌면 설정 파일을 다시 만든다.
4. 과거 관찰값은 GPT-6.2 Astra / Max다. 현재 제공되는 모델·추론 옵션과 실제 사용 모델은 새 설치에서 확인해 별도로 기록한다. 설정에서 본 모델명을 원고 작성 모델로 추정하지 않는다.

공식 안내는 [OpenAI, Import and sync plugins from GitHub](https://learn.chatgpt.com/docs/enterprise/plugin-management)의 **Before you begin** 첫 문단, **Configure a marketplace sync** 1~6단계, **Supported formats** 표와 **Configure workspace access**의 앱 권한 문단을 참고한다. [OpenAI, ChatGPT Workspace Agents](https://help.openai.com/en/articles/20001143-chatgpt-workspace-agents-for-enterprise-and-business)의 **Add tools, apps, skills, and channels** 첫 문단과 **Set up an agent schedule** 1~4단계에서 연결과 예약을 확인한다.

## 3. 검토에서 정기 발행으로 전환

1. 04의 단순 시험에서 실제 응답 본문이 보이는지 확인한다. 날짜를 지정해 검토 회차를 실행하고 [검수 기준](verification.md)의 제3절에 따라 실제 파일 5개를 확인한다. 도구와 이력의 미확인 범위는 별도 표시한다. 시험에서는 메일·초안·게시·예약을 실행하지 않는다.
2. 정기 운영을 승인했다면 설치 화면에서 **정기 발행용**을 고르고 본인이 연결할 Gmail 주소 한 곳을 입력한다. 보낸편지함 대조, 실제 From, 유일한 To가 모두 같다. 이 설정은 주소를 로컬 파일에만 기록한다. Gmail 로그인·실제 승인과 별개다.
3. 새 묶음의 02와 참조파일로 기존 검토용 자료를 교체한다. 실제 연결 프로필과 계정 설정을 비교하고, 이번 에이전트에 적용할 정기 발송 범위를 별도로 명시한다. 정기 운영을 승인할 때의 문안 예시는 다음과 같다.

> 월~금 서울시간 01:00에 시작하는 정기 회차에 한해 검수와 최종 중복 대조가 끝난 직후 연결한 본인 계정 한 곳으로 파일 5개를 한 번만 발송합니다. CC·BCC·초안·홈페이지 자동 게시는 사용하지 않습니다. 시험, 검토, 미리보기, 설정 확인과 기발송 여부가 불명확한 회차는 발송하지 않습니다.

4. 기존 예약의 활성 여부부터 확인한다. 필요한 경우 ChatGPT 채널의 **Add automation**에서 월~금 01:00, Asia/Seoul을 선택하고 정기 발행용 03 전문을 입력한다. 이 시각은 조사 시작 시각이다. 첫 회차는 실행 ID, 수집일, 최종 대조 시각, 5개 파일의 해시, 보낸편지함·받은편지함·게시 여부를 구분해 확인한다.
5. 검토용으로 되돌릴 때는 해당 예약의 실행 상태와 발송 승인을 확인해 정기 발송을 중지하고 검토용 02·참조파일로 교체한다. 같은 예약을 두 개 만들지 않는다.

## 4. 복원 직후 시험할 사례

| 상황 | 기대 결과 |
|---|---|
| 월요일 2026-12-07 실행 | 금 12-04~일 12-06 수집, 보낸편지함은 12-04 자정부터 12-07 조회 시점까지 |
| 화요일 2026-12-08 실행 | 12-07 수집, 보낸편지함은 12-05 자정부터 12-08 조회 시점까지 |
| 잠시 중단 후 다음날 재개 | 최초 D, run_id, 수집일과 확인 지점 유지 |
| 같은 원문이 과거 정식 회차에 있음 | DOI·문서번호·원문과 발표 내용을 확인하고 교체한 뒤 재검수 |
| 과거 상세 요약만 있음 | 선행 사용과 추가 분석의 근거를 밝히고 심화 작성으로 표시 |
| 기존 HWPX에 같은 MD가 있음 | 대응 MD의 전문으로 확인. 새 회차의 HWPX 제작과 직접 PDF 검수는 수행 |
| 주간·재발송·다른 수신자 메일 | 실제 발송일로 포함하고 MD·PDF 전부 확인 |
| 조회에 실패했거나 일부 판독 | 실제 확인 범위와 미확인 내용을 구분. 조회 0건으로 처리하지 않음 |
| 검토 요청·계정 불일치·기발송 불명 | 발송·초안을 수행하지 않고 근거와 사유 기록 |
| 전송 직전에 신규 정식 중복 발견 | 해당 주제 교체부터 문장 대조·조판·최종 파일 검수까지 재수행 |

## 5. 별도 프로그램 없이 지침을 직접 적용할 때

설치 도구를 열 수 없으면 [기본 지침](../agent/instructions.md) 전문을 Instructions에 넣는다. 입력 길이를 초과하면 [짧은 지침](../agent/studio.md)을 입력하고 기본 지침을 KIAT_기본지침.md로 첨부한다. [발행규격](../plugins/kiat-policy-publication/skills/kiat-manage-issue/references/publication-standard.md), [메일 규격](../plugins/kiat-policy-publication/skills/kiat-manage-issue/references/completion-mail.md)은 표에 적힌 한글 파일명으로 연결한다. 운영 참조에는 [클라우드 규칙](../plugins/kiat-policy-publication/skills/kiat-manage-issue/references/cloud-operation.md), [수집처](../config/sources.json), [중복 대조](../plugins/kiat-policy-publication/skills/kiat-select-topics/references/duplicate-review.md), [재개 절차](../agent/resume.md)를 함께 둔다. [설정 예시](../config/settings.example.json)는 기본 검토용이다. [검토 예약](../agent/schedule-instructions.md)과 [정기 발행 예약](../agent/schedule-approved.md)은 실제 승인 범위에 맞춰 하나만 사용한다.

## 6. 선택 사항인 다운로드 검사

저장소 최상위에서 실행한다. 일반 설치에는 아래 명령이 필요 없다. 파일 검사에는 Python 3.10 이상, 설정 ZIP 생성 시험에는 Node.js 18 이상이 필요하다. 각 명령은 외부 발송을 수행하지 않는다.

~~~sh
node restore/test-pack.js
python restore/verify.py
python restore/verify.py --preflight
python restore/verify.py --snapshot
~~~

- 기본 검사는 잠금 목록의 크기와 Git 해시, 마켓플레이스 양쪽 경로, 스킬 13개, 설정과 참조자료, Python 구문, HWPX CRC·XML, 글꼴과 복원판 68개 경로를 확인한다. 선정 보조기의 모의시험과 [동일 DOI 모의 입력](../examples/gmail-sent.synthetic.json)도 검사한다.
- `--preflight`는 동봉 파이프라인을 두 렌더러 경로에서 실행한다. 실행환경에 lxml, ReportLab, fontTools, Pillow, PyMuPDF가 필요하다. 이 검사는 패키지를 설치하지 않는다. 실제 회차의 생성·직접 PDF·시각 검수는 [조판 실행 안내](../plugins/kiat-policy-publication/skills/kiat-typeset-hwpx/references/cloud-typesetting.md)를 따른다.
- `--snapshot`은 검증 후 `kiat-policy-agent/private/masked-reference/`에 운영판 대조용 ZIP과 HWPX 내부 37개 파일을 복원한다. 기존 폴더가 있으면 덮어쓰지 않는다. 이 ZIP은 주소를 무효 예시값으로 바꾼 비교 자료로만 사용한다. 새 설치에는 저장소 통합판을 사용한다.
- 오류가 나면 실패 경로와 같은 커밋의 ZIP을 대조한다. 임의로 검사값을 변경하거나 원고·메일 증거로 모의 입력을 사용하지 않는다.

## 7. GitHub에서 내려받은 상태로 다시 검사하기

Actions에서 **KIAT offline restore checks**를 선택해 원하는 브랜치의 Run workflow를 실행한다. [검사 정의](../../.github/workflows/verify-restore.yml)가 추가되거나 바뀔 때도 같은 검사를 수행한다. 저장소 읽기 권한으로 해당 리비전을 가져와 모의 설정 ZIP 생성과 Python 기본 검사, Noto OTF·참조판 복원을 실행한다. 실제 Gmail, 예약, 외부 게시, 원고 조판을 호출하거나 회차 결과물을 업로드하지 않는다. `--preflight`는 실제 실행환경에서 별도로 확인한다.

검사 로그에서 **Testing GitHub download**는 GitHub의 해당 커밋 ZIP을 받았다는 뜻이다. 비공개 전환 등으로 ZIP을 받을 수 없으면 같은 커밋의 git archive를 사용하고 로그에 구분한다. 원격 ZIP의 모든 경로·바이트를 체크아웃과 대조한 뒤 풀어 놓은 파일로 검사한다. 설정 ZIP은 두 모드 모두 JavaScript 검사와 Python zipfile로 확인한다.
