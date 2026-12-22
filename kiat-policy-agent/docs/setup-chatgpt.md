# ChatGPT 클라우드 설치 안내

새로 복원할 때는 [ZIP 복원 안내](restore.md)를 먼저 확인하세요. 아래는 직접 설치하는 방법입니다.

이 안내는 `kiat-policy-publication` 통합 플러그인을 새 ChatGPT 환경에 설치하는 절차입니다. 기존 에이전트의 계정 연결·개인 메모리·예약을 자동 이전하는 절차가 아닙니다. 기본 실행 모드는 파일 검토용 `review`입니다.

GitHub 배포 버전은 **1.0.5**이며 대상은 저장소 `ASH-Aiden/policywiki-gpt_agent`입니다. 보낸편지함 MD·PDF 대조를 포함한 운영 기준과 검증 범위는 [검증 기록](verification.md)에서 확인할 수 있습니다.

## 1. 설치 전 준비

ChatGPT 워크스페이스 관리자와 저장소를 읽을 수 있는 GitHub 계정이 필요합니다. 공개·비공개 저장소 모두 가져올 수 있습니다. GitHub 조직에서 별도 접근 승인을 요구하면 이를 먼저 완료합니다.

설치자는 업무 수행에 필요한 공식 웹 조회, Gmail 연결, 파일 생성·실행 기능을 사용할 수 있어야 합니다. HWPX 생성기·PDF 변환기의 필요한 자원이 해당 클라우드 실행환경에 있는지 확인합니다. 부족한 기능이나 자원이 있으면 그 항목을 기록하며, 사용자 PC나 데스크톱 한글이 있다는 가정으로 완료 처리하지 않습니다.

공식 근거: [OpenAI GitHub 가져오기 안내](https://learn.chatgpt.com/docs/enterprise/plugin-management), **Before you begin** 첫 문단. 클라우드 문서 처리 자원 확인은 이 배포본의 운영 요구사항입니다.

## 2. GitHub 저장소 가져오기

1. ChatGPT에서 **Admin → Plugins → Add → Import marketplace**를 엽니다.
2. **Source**에 `https://github.com/ASH-Aiden/policywiki-gpt_agent`를 입력합니다. 브랜치·폴더 화면 주소를 넣지 않습니다.
3. **Path**는 비워 둡니다. 저장소 루트의 [`.agents/plugins/marketplace.json`](../../.agents/plugins/marketplace.json)을 사용하며, 이 파일의 `source.path`는 `./kiat-policy-agent/plugins/kiat-policy-publication`입니다. 배포 폴더 안의 `kiat-policy-agent/.agents/plugins/marketplace.json`은 독립 배포본 원형이므로 현재 가져오기 경로로 선택하지 않습니다.
4. **Branch, tag, or commit**에서 설치할 버전을 선택합니다. 재현 시험에는 고정 태그나 커밋을 기록하는 방식을 권합니다.
5. **Import marketplace**를 선택하고 필요한 GitHub 접근 인증을 완료합니다.
6. **Import results**에서 `kiat-policy-publication`의 개별 가져오기 결과를 확인합니다.

공식 근거: 위 안내의 **Configure a marketplace sync** 1~6단계, **Supported formats** 표. 저장소 내부 `source.path`는 플러그인이 위치한 저장소 내 상대경로이며, 사용자 PC 폴더를 뜻하지 않습니다.

## 3. 플러그인과 Gmail 설정

플러그인의 설치 대상과 필요한 앱을 워크스페이스에서 설정합니다. GitHub 가져오기는 Gmail 접근권한이나 계정 인증을 부여하지 않습니다. 사용자는 자신의 Gmail을 연결하고, 에이전트의 인증 유형을 **End-user account**로 설정합니다. 신규 수집에 사용할 메일링의 발신기관·조회 범위를 정합니다. 과거 자료 중복 대조에는 실제로 연결한 프로필의 보낸편지함을 사용합니다. 확인할 계정을 고정할 때는 [설정 예시](../config/settings.example.json)의 `gmail.history_mailbox_email`에 그 주소를 지정하고 선정 보조기에 `--expected-mailbox`로 전달합니다. 기입하지 않으면 연결한 계정의 실제 프로필을 기준으로 합니다. 검토모드에서도 수신자·발송 권한 설정 없이 이력 대조가 가능합니다.

웹 환경에서 사용 가능한 플러그인으로 인식되는지 확인합니다. `Desktop only` 표시가 나타나면 클라우드 설치 성공으로 판정하지 말고 원인을 기록합니다.

공식 근거:

- [OpenAI GitHub 가져오기 안내](https://learn.chatgpt.com/docs/enterprise/plugin-management)의 **Configure workspace access** 두 번째 문단, **Desktop-only plugins** 문단.
- [OpenAI Workspace Agents 안내](https://help.openai.com/en/articles/20001143-chatgpt-workspace-agents-for-enterprise-and-business)의 **Choose an authentication type** 첫 번째 항목.

## 4. 에이전트 구성

새 에이전트의 기본 지침에 [agent/instructions.md](../agent/instructions.md)를 적용하고, 사용 가능한 13개 KIAT 스킬과 필요한 참조자료를 연결합니다. 계정별 값은 예시에서 실제 사용 값으로 설정하되, 비밀번호·토큰을 지침이나 참조파일에 넣지 않습니다.

모델과 추론 설정은 설치 환경에서 실제 선택할 수 있는 항목을 사용하고 그 이름을 검증 기록에 남깁니다. 이 문서만으로 다른 계정에서 같은 모델·도구가 제공된다고 가정하지 않습니다. 기본 지침과 스킬에 이미 포함된 자료를 다시 대량 첨부하기보다 필요한 참조파일과 상대경로를 확인합니다.

참조파일에는 같은 경로·이름으로 서로 다른 내용을 두지 않습니다. 기존 자료의 `selection_history_institution.py`와 `selection.py`를 함께 사용하는 경우 각각의 역할과 참조 경로를 유지합니다.

포함 HWPX는 기존 간행물 샘플입니다. 빈 양식으로 간주하지 않습니다. 배포 준비에서 판권 ‘기획/진행’ 행을 `담당 부서 및 연락처: 설치 기관에서 설정`으로 교체했으므로, 설치 기관의 실제 값을 설정해야 합니다. 새 회차의 원고·제목·날짜를 생성 단계에서 교체하고, 최종 문서에 과거 샘플 내용이나 날짜가 남지 않았는지 실제 페이지를 검수합니다. 글꼴·양식 관련 조건은 [외부 구성요소 안내](../THIRD_PARTY_NOTICES.md)를 확인합니다.

동봉 글꼴 중 KoPub·Paperlogy **12개 파일은 원본 바이트를 유지**하고, Noto Sans CJK SC **2개 사본은 `.otf.xz`로 보관**합니다. Noto 압축본은 각 **10,723,600바이트**이며, 압축을 풀면 **16,437,340바이트**의 원본 OTF가 정확히 복원됩니다.

직접 변환에 사용하는 두 `hwpx2pdf.py`는 Python 표준 `lzma`로 Noto를 자동 복원합니다. 캐시는 `tempfile.gettempdir()`가 가리키는 실행환경 임시 디렉터리 아래 `kiat-bundled-fonts-v1/<원본 SHA-256>/`에 두며, 원본 크기·SHA-256을 확인한 파일을 사용합니다. `cloud_pipeline.py --check-only`도 같은 복원 함수를 통해 자원을 검사합니다. 이 복원에는 외부 네트워크, 추가 패키지, 사용자 PC가 필요하지 않습니다. 임시 캐시가 지워지면 동봉 압축본에서 다시 복원할 수 있습니다. 원본 해시와 이용조건은 [외부 구성요소 안내](../THIRD_PARTY_NOTICES.md) 제3절을 확인합니다.

공식 근거: Workspace Agents 안내의 **Add tools, apps, skills, and channels**, **Add skills**, **Add files and memory** 절. 이름 중복 방지와 환경별 실제 값 기록은 이 배포본의 운영 요구사항입니다.

## 5. 첫 검토 실행

먼저 다음 진단 요청으로 응답 본문이 실제 반환되는지 확인합니다.

```text
검토모드(review)의 단순 응답 진단입니다. 이번 요청에서는 자료 수집, 웹·Gmail 조회, 파일 생성, 메일 발송·초안 작성, 홈페이지 게시 및 예약 실행을 모두 수행하지 마세요. 도구를 사용하지 말고 다음 한 줄만 답하세요: KIAT 응답 확인 완료
```

단순 응답 확인 후에는 실행일과 수집 기간을 명시한 검토 회차를 한 번 수행합니다.

```text
검토모드(review)로 1회 실행해 주세요. 실행일 D와 한국시간 수집 범위를 먼저 확정하고, 공식 웹 및 내가 연결한 지정 Gmail 메일링에서 실제 자료를 수집하세요. 한국시간 D-3 00:00부터 D일 조회 시점까지 보낸편지함을 수신자 제한 없이 전 페이지 읽으세요. Claude·GPT·주간·재발송 등 관련 메일의 MD·PDF 전문에서 후보 목록·상세 요약·정식 발행을 구분하세요. 과거 동일 내용 HWPX는 대응 MD 또는 PDF로 대조하고 홈페이지는 보조로 확인하세요. 파일 제공 직전에 재조회하고 정식 중복이면 교체·재검수하세요. 정책브리프 1건과 동향워치 2건을 집필·원문 검증·조판하고, 정책브리프 MD·동향워치 MD·HWPX·PDF·선정목록 MD를 제공하세요. 이메일 발송·메일 초안 작성·홈페이지 게시·예약 생성 또는 변경은 하지 마세요.
```

실제 사용 시에는 `D`와 수집 시작·종료일을 날짜로 지정합니다. [검증 기록](verification.md)의 기준에 따라 실제 산출물과 원문 위치를 확인합니다. `Completed` 표시만으로 보고서 완료를 판정하지 않습니다.

## 6. 예약은 검토 실행 후 별도 설정

이 배포본을 가져오거나 위 시험을 실행하는 과정에서는 예약을 새로 만들지 않습니다. 정기 실행이 필요한 경우 사용자가 요일·시각·시간대·산출물·발송 범위를 확정한 다음, ChatGPT 채널의 **Add automation**에서 설정합니다. 한국시간 업무에는 `Asia/Seoul`을 사용하고 [예약용 지침](../agent/schedule-instructions.md)을 적용합니다.

검토모드 예약은 파일 제공에서 종료합니다. 이메일 발송 등을 허용할 경우에는 그 실행에 적용되는 수신자와 전달 범위를 별도로 정합니다. 기존 운영 에이전트의 예약이나 승인 내역을 새 설치자의 승인으로 간주하지 않습니다.

공식 근거: Workspace Agents 안내의 **Set up an agent schedule** 절. 예약 등록·변경과 단발 실행의 구분은 이 배포본의 운영 요구사항입니다.

## 7. 업데이트 확인

업데이트는 GitHub의 변경 내용을 검토한 뒤 적용합니다. 관리자 화면의 **Plugins → Marketplaces → 해당 목록 → Sync now**에서 동기화를 요청할 수 있습니다. 전체 동기화 완료 표시와 각 플러그인의 성공 여부를 함께 확인합니다.

공식 근거: [OpenAI GitHub 가져오기 안내](https://learn.chatgpt.com/docs/enterprise/plugin-management)의 **Keep plugins up to date** 첫 문단과 세 번째 문단.
