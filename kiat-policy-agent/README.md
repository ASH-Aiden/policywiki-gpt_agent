# KIAT 산업기술정책 에이전트

[전체 ZIP과 설정 복원 방법](docs/restore.md) · [2026년 12월 22일 대조 기록](docs/restore-audit.md)

산업기술 정책자료의 수집·선정·집필·원문 대조·문서 조판을 위한 배포본입니다. 통합 플러그인 `kiat-policy-publication` 한 개에 13개 스킬과 필요한 지원 파일을 묶습니다.

이 저장소는 지침·스킬·도구와 재설정 안내를 제공합니다. 기존 운영 에이전트의 Gmail 계정, 개인 메모리, 대화·실행 기록 또는 예약 자체를 복제하지 않습니다. 실행은 사용자가 권한을 가진 ChatGPT 클라우드 환경에서 수행하며, 사용자 PC의 전원·로컬 폴더·데스크톱 한글·Codex CLI를 실행 전제로 요구하지 않습니다.

## 기본 실행 범위

기본값은 **검토모드(`review`)**입니다. 정책브리프 1건과 동향워치 2건을 작성하고 다음 다섯 파일을 제공하는 데서 마칩니다.

| 산출물 | 내용 |
|---|---|
| 정책브리프 MD | 선정 원문 1건의 정책 분석 |
| 동향워치 MD | 서로 다른 원문 2건의 동향 요약 |
| HWPX | 정해진 양식에 조판한 한글 문서 |
| PDF | HWPX에서 변환하고 면 배치를 확인한 문서 |
| 선정목록 MD | 실제 판독 후보, 선정·교체 이유, 원문 및 검증 위치 |

검토모드에서는 이메일 발송·메일 초안 작성·홈페이지 게시·새 예약 등록을 수행하지 않습니다. 발송 스킬이 포함되어 있어도 기본 실행에서는 호출하지 않습니다. 외부 전달이나 예약 설정은 해당 실행 범위에 대한 별도 요청이 있을 때만 진행합니다.

## 조사·검증 원칙

- 공식 웹 발행처와 설치자가 지정한 Gmail 메일링에서 실제 자료를 수집합니다. 접근 실패와 신규 자료 없음은 구분해 기록합니다.
- 실행일 `D`와 수집 범위는 `Asia/Seoul` 기준으로 확정합니다. 정기 월요일 회차는 직전 금~일, 화~금요일 회차는 전날 수집분을 대상으로 하며, 수동 지정 범위와 재개 회차는 각각 명시합니다.
- 후보 선정 전과 검토 파일 제공 또는 승인된 발송 직전에 보낸편지함을 확인합니다. 한국시간 D-3 00:00부터 D일 조회 시점까지 수신자 제한 없이 조회하고 Claude·GPT·일간·주간·재발송 메일의 MD·PDF 전문을 대조합니다. 후보 목록 수록·상세 요약 배포·정식 발행을 구분합니다. 상세 요약을 확장할 때는 선행 자료와 추가 분석 근거를 밝히고, 정식 기발행 중복은 교체합니다.
- 과거의 같은 내용 HWPX는 대응 MD 또는 PDF로 대조합니다. 이번 회차의 HWPX 제작·검수·직접 PDF 변환은 수행합니다. 홈페이지는 보조 확인 경로입니다. [중복 대조 규칙](plugins/kiat-policy-publication/skills/kiat-select-topics/references/duplicate-review.md)
- 원문 수치·날짜·주요 사실을 정확한 쪽·절·문단에 연결합니다. 원문 사실과 편집자의 해석을 구분하고, 읽지 못한 자료를 검증 완료로 표시하지 않습니다.
- MD 내용, HWPX 구조, 실제 변환한 PDF의 글꼴·한글·면 배치를 함께 확인합니다. 자료나 실행 도구가 부족하면 실제 완료 범위와 남은 항목을 기록합니다.

위 원칙은 이 배포본의 운영 요구사항입니다. 실제 실행의 성공 여부는 회차별 수집·검증 기록으로 판단합니다.

## 포함 스킬

| 구분 | 스킬 |
|---|---|
| 회차 관리 | `kiat-manage-issue` |
| 공식 웹 수집 | `kiat-collect-web` |
| 지정 메일링 수집 | `kiat-collect-mailings` |
| 원문 판독 | `kiat-read-sources` |
| 후보 선정 | `kiat-select-topics` |
| 정책브리프 집필 | `kiat-write-policy-brief` |
| 동향워치 집필 | `kiat-write-trend-watch` |
| 문장·수치 검증 | `kiat-verify-claims` |
| 선정목록 편집 | `kiat-edit-source-register` |
| HWPX 조판 | `kiat-typeset-hwpx` |
| PDF 변환 | `kiat-render-pdf` |
| 최종 파일 검수 | `kiat-check-publication` |
| 승인된 회차 전달 | `kiat-send-issue` — 기본 검토모드에서는 사용하지 않음 |

## 설치

관리자는 ChatGPT의 `Admin → Plugins → Add → Import marketplace`에서 **Source**에 `https://github.com/ASH-Aiden/policywiki-gpt_agent`를 입력하고 **Path**는 비워 둡니다. 현재 설치에는 저장소 루트의 [`.agents/plugins/marketplace.json`](../.agents/plugins/marketplace.json)을 사용합니다. 해당 목록은 `kiat-policy-agent/plugins/kiat-policy-publication`의 [플러그인 manifest](plugins/kiat-policy-publication/plugin.json)를 가리킵니다. `kiat-policy-agent/.agents/plugins/marketplace.json`은 독립 배포본 원형으로 보존한 파일이며 현재 저장소 가져오기 경로로 지정하지 않습니다. 설치 절차와 Gmail·예약 설정은 [ChatGPT 설치 안내](docs/setup-chatgpt.md)를 따릅니다.

공식 근거: [OpenAI, Import and sync plugins from GitHub](https://learn.chatgpt.com/docs/enterprise/plugin-management)의 **Before you begin**, **Configure a marketplace sync**, **Supported formats** 절. 해당 문서에서 가져오기 권한과 파일 형식을 확인할 수 있습니다.

## 버전과 확인 범위

GitHub 배포 버전은 **1.0.5**입니다. 2026년 12월 2일 운영 에이전트의 기본·예약 지침과 통합 플러그인 1.0.4에서 확인한 보낸편지함 대조 방식을 적용했습니다. 설치자가 연결한 Gmail 프로필을 사용하며, 확인할 계정을 지정할 때는 `gmail.history_mailbox_email`에 설정합니다. [검증 기록](docs/verification.md)

배포 파일과 설치 안내는 이 저장소의 `main`에서 확인할 수 있습니다. 설치 결과와 실제 회차 수행 결과는 설치 환경의 기록으로 확인합니다.

2026년 12월 2일 기존 운영 에이전트에서 참조파일 이름 변경 후 한 줄 응답이 정상 반환되는 것을 확인했습니다. **이 관찰은 본 저장소의 ChatGPT 가져오기 성공이나 수집부터 보고서 제작까지 전체 과정의 성공을 입증하지 않습니다.** 배포본의 실제 검증 상태와 필요한 후속 시험은 [검증 기록](docs/verification.md)에 구분합니다.

## 포함 양식의 성격

HWPX 자원은 **기존 간행물을 바탕으로 한 샘플**이며 빈 양식이 아닙니다. 배포 준비에서는 판권의 ‘기획/진행’ 행 전체를 `담당 부서 및 연락처: 설치 기관에서 설정`으로 교체했습니다. 새 회차 생성 시 원고·제목·날짜·담당 부서 등 해당 회차의 값을 반영하고, 최종 HWPX와 실제 변환한 PDF에서 잔존 샘플 내용까지 검수해야 합니다.

## 글꼴 보관과 자동 복원

KoPub·Paperlogy 일반 글꼴 **12개 파일은 원본 바이트를 유지**합니다. Noto Sans CJK SC **2개 사본**은 각 글꼴 폴더에 `NotoSansCJKsc-Regular.otf.xz`로 보관하며, 압축본 1개는 **10,723,600바이트**이고 복원되는 OTF는 **16,437,340바이트**입니다. 복원한 글꼴은 배포 전 원본과 바이트가 정확히 일치합니다.

두 `hwpx2pdf.py`는 동봉 XZ 파일을 Python 표준 라이브러리 `lzma`로 실행환경의 임시 캐시에 복원하고, 원본 크기·SHA-256을 확인한 뒤 사용합니다. `cloud_pipeline.py --check-only`도 같은 복원 검사를 수행합니다. 이 복원 단계에는 외부 다운로드, 추가 패키지 설치, 사용자 PC가 필요하지 않습니다. 복원 식별값과 기존 이용조건은 [외부 구성요소 안내](THIRD_PARTY_NOTICES.md)의 제3절에 기록합니다.

## 이용·재배포 범위

저장소 `ASH-Aiden/policywiki-gpt_agent`의 2026년 12월 22일 조회 상태는 공개입니다. 기존 비공개 검토용 배포본의 이용조건과 고지는 그대로 유지합니다. 공개 재배포 허가 범위는 별도로 확정해야 하며, 이 문서는 MIT 등 오픈소스 라이선스를 부여하지 않습니다. 포함된 외부 글꼴·양식·코드에는 각 구성요소의 이용조건이 적용됩니다. [외부 구성요소 안내](THIRD_PARTY_NOTICES.md)와 [플러그인의 라이선스 자료](plugins/kiat-policy-publication/licenses/)를 확인합니다.

Gmail 원문·첨부, 인증정보, 개인 메모리·대화, 실제 수신자 목록은 공유용 예시로 포함하지 않습니다. 운영 중 생성하는 보고서와 근거 기록의 보존 위치도 설치자가 자신의 권한 범위에서 정합니다.
