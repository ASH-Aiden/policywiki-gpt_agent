# 배포본 대조 기록

기준일은 2026년 12월 22일이다. 대조 대상은 **KIAT 산업기술 동향워치 · 검증 발행**의 설치된 통합 발행판 1.0.4와 [수정 전 GitHub 1.0.5](https://github.com/ASH-Aiden/policywiki-gpt_agent/tree/157434397dad9735e29470db96c3f4dc958d202c)다. 아래는 복원 가능한 구성과 별도 확인이 필요한 사항이다.

## 1. 실제 확인 범위

**GitHub 실행 결과** — [12월 22일 실행 #1](https://github.com/ASH-Aiden/policywiki-gpt_agent/actions/runs/51019764956/job/157516533364)의 설정 ZIP 시험과 복원 검사 두 단계가 통과했다. 저장소를 새로 가져와 잠금 목록의 파일 107개, 13개 스킬·두 마켓플레이스·설정 데이터, HWPX 37개 항목과 XML·HPF 19개를 검사했다. 두 Noto 압축본과 해제한 글꼴의 SHA-256을 확인하고 대조용 68개 경로를 복원했다. 설정 검사 182개, 선정 보조기 시험 36건과 동일 DOI 후보 제외 모의시험이 통과했다. 아래 대용량 본문 수신 제한은 초기 개별 파일 조회에 해당한다. [후속 ZIP 검사 결과](https://github.com/ASH-Aiden/policywiki-gpt_agent/actions/workflows/verify-restore.yml)에서 실행별 커밋과 다운로드 방식을 확인할 수 있다.

| 구분 | 확인 결과 | 조치 |
|---|---|---|
| 기존 GitHub | 전체 파일 87개, 그중 통합 플러그인 71개. GitHub 표시는 public | 과거 문서의 비공개 전제를 정정했다. 기존 외부 구성요소와 권리 고지를 유지했다 |
| 통합 발행판 | 설치된 파일 68개. 텍스트 52개를 읽어 34개 일치, 18개 차이 확인 | 18개 차이는 [복원 데이터](../../restore/operating-source.json)에 기록했다. 계정과 작성자 주소는 두 개의 무효 예시값으로 분리했다 |
| 분리판과 개인판 | 수집·작성판의 공통 텍스트 각 22개·20개가 통합판과 일치. 개인용 13개 SKILL.md 중 12개 일치, 검증 스킬은 끝 빈 줄 차이 | [개인용 인터페이스 13개](../../restore/personal-interfaces.json)를 별도 보존했다. 개인용 SVG·스크립트 원본 전체는 직접 대조하지 못했다 |
| 원격 파일 | 기존 87개 중 85개는 조회한 바이트로 Git blob 해시를 다시 계산해 일치 확인. Noto XZ 2개는 원격 파일 크기·동일한 Git 객체 ID를 확인 | 큰 XZ 본문 수신이 중단돼 이 경로로는 재계산하지 못했다. [다운로드 검사](../../restore/verify.py)가 압축본·복원 후 SHA-256을 모두 검사한다 |
| HWPX | GitHub 템플릿 1,435,241바이트, 내부 37개 항목. Contents 15개와 BinData 14개를 포함 | 19개 XML·HPF와 나머지 자원의 전체 경로는 아래에 기록했다. 운영판과 용량이 다른 이유는 [기존 검증 기록](verification.md) 제2절의 판권 행 수정이다 |
| 신규 설치 | 검토용·정기 발행용을 분리했다. HTML 설정 생성 코드의 모의시험 182개 항목 통과 | 설정 3개 조합과 주소 오류, ZIP 항목 11개·이름·내용·CRC를 확인했다. 브라우저 화면과 실제 ChatGPT 설치는 별도 확인 대상이다 |

설치된 파일 68개와 배포판 71개의 차이 3개는 고지문 1개와 별도 라이선스 2개다. Noto 파일은 두 경로 모두 확장자가 달라져도 경로별로 1개씩 대응한다. [전체 검증 목록](../../restore/files.lock.json)은 목록 자신을 제외한 배포 파일들의 Git 객체 해시와 크기를 보존한다. 파일이 어느 커밋에서 왔는지도 함께 확인한다.

## 2. 운영 구성을 새로 설정할 때

- 12월 1일 설정 점검에서 관찰된 GPT-6.2 Astra / Max와 주중 01:00 Asia/Seoul, 12월 2일 이후 Gmail 보낸편지함 D-3~D 대조, 정기 회차의 검수 직후 자기 계정 한 곳으로 발송하는 방식을 반영했다. 이 모델을 지금도 선택할 수 있는지는 확인하지 못했다.
- 새 설치의 기본값은 review다. [별도 정기 지침](../agent/schedule-approved.md)은 기존 발행 절차와 통합판의 운영 기준을 조합해 만들었다. 소유자의 승인·계정·토큰·예약은 이식하지 않는다. 원본 에이전트나 운영 일정을 바꾸지 않는다.
- 기본 지침과 발행규격 §6에서 달랐던 원고 파일명의 밑줄을 발행규격에 맞췄다. 발행규격의 메일 미발송 원칙과 별도 승인을 받은 정기 실회차의 예외도 구분했다. 새 설치에서는 [계정 설정](../config/settings.example.json)과 [회차 상태](../config/run-state.example.json)를 각각 관리한다.
- 기존 자료의 심화 작성 표기와 계정·발송 권한의 표현이 두 버전에서 다르다. 새 설치는 기본 지침의 ‘기배포 수집자료의 심화 작성’과 배포본의 계정 검증을 적용한다. 운영판 문구는 대조용으로만 복원한다.
- 개인판 인터페이스의 아이콘은 각 스킬의 assets/icon.svg를 가리킨다. 이를 직접 적용하지 않고 설치본에서는 통합 플러그인 아이콘을 쓴다. 별도 HTML 대외 업로드 편집 기능은 이 13개 스킬에 속하지 않는다.

## 3. 원본과 같은 상태라고 판단할 수 없는 부분

12월 2일 진단 기록에는 원본 참조파일 총 78개와 별도 저장 메모리가 있었다. 이번 확인에서는 Agent Studio의 현재 편집 화면과 비공개 메모리 전체를 내보낼 수 없었다. 참조파일 78개와 통합판 68개는 집계 대상이 서로 다르다. 파일 수로 어떤 원본이 빠졌는지 확정하지 않는다. 현재 설치된 플러그인과 저장된 설정 기록을 사용했다.

| 기존 자료 | 새 설치에서 사용하는 자료 | 차이 |
|---|---|---|
| 기본·예약 지침 | [기본 지침](../agent/instructions.md), [요약 지침](../agent/studio.md), [검토](../agent/schedule-instructions.md)·[정기](../agent/schedule-approved.md) | 계정과 권한을 분리한 재구성본 |
| publication/editorial-standard.md | [발행규격](../plugins/kiat-policy-publication/skills/kiat-manage-issue/references/publication-standard.md) | 설치된 스킬 기준 |
| workflow.md, settings.json, AGENTS.md, issues/ | [실행 규칙](../plugins/kiat-policy-publication/skills/kiat-manage-issue/references/cloud-operation.md), [재개 지침](../agent/resume.md), [설정과 상태 양식](../config/) | 빈 양식으로 시작하며 과거 실행 이력 미포함 |
| selection.py, selection_history_institution.py | [참고용 두 구현](../agent/reference-scripts/), [현재 중복 검사기](../plugins/kiat-policy-publication/skills/kiat-select-topics/scripts/cloud_issue.py) | 이름 충돌을 피하고 실제 선정은 현재 검사기를 사용 |
| manuscripts.py, mail_text.py, render_issue.py | [원고 검수](../plugins/kiat-policy-publication/skills/kiat-check-publication/SKILL.md), [메일 규격](../plugins/kiat-policy-publication/skills/kiat-manage-issue/references/completion-mail.md), [조판 파이프라인](../plugins/kiat-policy-publication/skills/kiat-typeset-hwpx/scripts/cloud_pipeline.py) | 별도 메모리의 세 스크립트 원본은 확보하지 못했다. 존재하지 않는 경로를 실행하지 않는다 |
| 교정 예시·도구 ZIP·개별 XML·글꼴 | 동봉 양식·스크립트·글꼴, [복원 절차](restore.md) 제6절 | 원본 첨부 전체와 일대일 일치 미확인. 과거 발행문·연락처는 추가 공개하지 않았다 |

실제 가져오기, 연결 프로필·권한, 특정 수집일의 공식 원문·Gmail, HWPX 생성과 PDF 최종 시각 검수, 새 예약 실행과 도착 여부는 [설치 후 시험](restore.md)에서 따로 확인한다. 저장소의 검사 성공으로 실제 업무 완료를 표시하지 않는다. 외부 자원은 [기존 고지문](../THIRD_PARTY_NOTICES.md)의 KoPub 글꼴 및 KIAT 양식 관련 확인 범위를 참고한다.

## 4. 설치 판본의 68개 파일

¹ 설치된 문구와 배포본에서 달라진 줄을 묶었다. 운영 계정과 작성자 이메일은 예시값으로 치환했다. [복원 데이터](../../restore/operating-source.json)의 lines에서 두 숫자는 배포본을 LF로 나눈 0부터 시작하는 행의 시작 위치와 끝 제외 위치다. 문자열은 대체할 본문이다. 18개를 재조립하고 비공개 비교 과정에서 원래 값으로 대조해 18개 모두 일치함을 확인했다.

² 설치된 자산의 크기와 GitHub 파일 크기를 비교했다. 원본 바이너리 전체의 바이트 일치까지 확인한 것은 아니다. 설치판 크기는 파일 목록의 원본 값이다.

| 설치판 경로 | 원본 바이트 | 처리 |
|---|---:|---|
| `.app.json` | 99 | 텍스트 일치 |
| `.codex-plugin/plugin.json` | 1,559 | 원래 문구 복원 가능¹ |
| `assets/icon.png` | 1,812 | 바이트 수 일치² |
| `plugin.json` | 1,164 | 원래 문구 복원 가능¹ |
| `skills/kiat-check-publication/SKILL.md` | 4,237 | 원래 문구 복원 가능¹ |
| `skills/kiat-check-publication/agents/openai.yaml` | 274 | 텍스트 일치 |
| `skills/kiat-collect-mailings/SKILL.md` | 2,187 | 텍스트 일치 |
| `skills/kiat-collect-mailings/agents/openai.yaml` | 274 | 텍스트 일치 |
| `skills/kiat-collect-web/SKILL.md` | 2,475 | 텍스트 일치 |
| `skills/kiat-collect-web/agents/openai.yaml` | 268 | 텍스트 일치 |
| `skills/kiat-collect-web/references/sources.md` | 1,982 | 텍스트 일치 |
| `skills/kiat-edit-source-register/SKILL.md` | 3,743 | 원래 문구 복원 가능¹ |
| `skills/kiat-edit-source-register/agents/openai.yaml` | 294 | 텍스트 일치 |
| `skills/kiat-edit-source-register/references/register.md` | 2,963 | 원래 문구 복원 가능¹ |
| `skills/kiat-manage-issue/SKILL.md` | 4,474 | 원래 문구 복원 가능¹ |
| `skills/kiat-manage-issue/agents/openai.yaml` | 273 | 텍스트 일치 |
| `skills/kiat-manage-issue/references/cloud-operation.md` | 3,518 | 원래 문구 복원 가능¹ |
| `skills/kiat-manage-issue/references/completion-mail.md` | 4,137 | 원래 문구 복원 가능¹ |
| `skills/kiat-manage-issue/references/publication-standard.md` | 13,373 | 원래 문구 복원 가능¹ |
| `skills/kiat-read-sources/SKILL.md` | 2,436 | 텍스트 일치 |
| `skills/kiat-read-sources/agents/openai.yaml` | 277 | 텍스트 일치 |
| `skills/kiat-render-pdf/SKILL.md` | 2,291 | 텍스트 일치 |
| `skills/kiat-render-pdf/agents/openai.yaml` | 232 | 텍스트 일치 |
| `skills/kiat-render-pdf/assets/fonts/KoPub Dotum_Pro Bold.otf` | 2,123,484 | 바이트 수 일치² |
| `skills/kiat-render-pdf/assets/fonts/KoPub Dotum_Pro Light.otf` | 2,120,316 | 바이트 수 일치² |
| `skills/kiat-render-pdf/assets/fonts/KoPub Dotum_Pro Medium.otf` | 2,144,616 | 바이트 수 일치² |
| `skills/kiat-render-pdf/assets/fonts/NotoCJK-LICENSE.txt` | 14,712 | 텍스트 일치 |
| `skills/kiat-render-pdf/assets/fonts/NotoSansCJKsc-Regular.otf` | 16,437,340 | XZ → OTF |
| `skills/kiat-render-pdf/assets/fonts/Paperlogy-2ExtraLight.ttf` | 1,315,380 | 바이트 수 일치² |
| `skills/kiat-render-pdf/assets/fonts/Paperlogy-7Bold.ttf` | 1,307,936 | 바이트 수 일치² |
| `skills/kiat-render-pdf/assets/fonts/Paperlogy-8ExtraBold.ttf` | 1,304,560 | 바이트 수 일치² |
| `skills/kiat-render-pdf/scripts/hwpx2pdf.py` | 165,734 | 원래 문구 복원 가능¹ |
| `skills/kiat-render-pdf/scripts/pdf_references.py` | 2,887 | 텍스트 일치 |
| `skills/kiat-select-topics/SKILL.md` | 4,083 | 원래 문구 복원 가능¹ |
| `skills/kiat-select-topics/agents/openai.yaml` | 274 | 텍스트 일치 |
| `skills/kiat-select-topics/references/cloud_issue.schema.json` | 15,642 | 원래 문구 복원 가능¹ |
| `skills/kiat-select-topics/references/duplicate-review.md` | 8,206 | 원래 문구 복원 가능¹ |
| `skills/kiat-select-topics/scripts/cloud_issue.py` | 27,716 | 원래 문구 복원 가능¹ |
| `skills/kiat-select-topics/scripts/fixtures/synthetic_complete.json` | 7,801 | 텍스트 일치 |
| `skills/kiat-select-topics/scripts/test_cloud_issue.py` | 17,409 | 원래 문구 복원 가능¹ |
| `skills/kiat-send-issue/SKILL.md` | 3,478 | 원래 문구 복원 가능¹ |
| `skills/kiat-send-issue/agents/openai.yaml` | 274 | 텍스트 일치 |
| `skills/kiat-typeset-hwpx/SKILL.md` | 2,822 | 텍스트 일치 |
| `skills/kiat-typeset-hwpx/agents/openai.yaml` | 270 | 텍스트 일치 |
| `skills/kiat-typeset-hwpx/assets/KIAT_PolicyBrief_template.hwpx` | 1,435,285 | 연락처를 뺀 배포 양식 |
| `skills/kiat-typeset-hwpx/assets/fonts/KoPub Dotum_Pro Bold.otf` | 2,123,484 | 바이트 수 일치² |
| `skills/kiat-typeset-hwpx/assets/fonts/KoPub Dotum_Pro Light.otf` | 2,120,316 | 바이트 수 일치² |
| `skills/kiat-typeset-hwpx/assets/fonts/KoPub Dotum_Pro Medium.otf` | 2,144,616 | 바이트 수 일치² |
| `skills/kiat-typeset-hwpx/assets/fonts/NotoCJK-LICENSE.txt` | 14,712 | 텍스트 일치 |
| `skills/kiat-typeset-hwpx/assets/fonts/NotoSansCJKsc-Regular.otf` | 16,437,340 | XZ → OTF |
| `skills/kiat-typeset-hwpx/assets/fonts/Paperlogy-2ExtraLight.ttf` | 1,315,380 | 바이트 수 일치² |
| `skills/kiat-typeset-hwpx/assets/fonts/Paperlogy-7Bold.ttf` | 1,307,936 | 바이트 수 일치² |
| `skills/kiat-typeset-hwpx/assets/fonts/Paperlogy-8ExtraBold.ttf` | 1,304,560 | 바이트 수 일치² |
| `skills/kiat-typeset-hwpx/references/cloud-typesetting.md` | 3,573 | 텍스트 일치 |
| `skills/kiat-typeset-hwpx/references/layout.md` | 1,663 | 텍스트 일치 |
| `skills/kiat-typeset-hwpx/scripts/build_kiat_hwpx.py` | 39,390 | 텍스트 일치 |
| `skills/kiat-typeset-hwpx/scripts/build_kiat_hwpx_two_per_page.py` | 3,998 | 텍스트 일치 |
| `skills/kiat-typeset-hwpx/scripts/cloud_pipeline.py` | 12,851 | 원래 문구 복원 가능¹ |
| `skills/kiat-typeset-hwpx/scripts/hwpx2pdf.py` | 165,734 | 원래 문구 복원 가능¹ |
| `skills/kiat-typeset-hwpx/scripts/kiat_typeset.py` | 8,509 | 텍스트 일치 |
| `skills/kiat-typeset-hwpx/scripts/link_references.py` | 3,177 | 텍스트 일치 |
| `skills/kiat-typeset-hwpx/scripts/pdf_references.py` | 2,887 | 텍스트 일치 |
| `skills/kiat-verify-claims/SKILL.md` | 1,735 | 텍스트 일치 |
| `skills/kiat-verify-claims/agents/openai.yaml` | 274 | 텍스트 일치 |
| `skills/kiat-write-policy-brief/SKILL.md` | 2,419 | 텍스트 일치 |
| `skills/kiat-write-policy-brief/agents/openai.yaml` | 299 | 텍스트 일치 |
| `skills/kiat-write-trend-watch/SKILL.md` | 1,921 | 텍스트 일치 |
| `skills/kiat-write-trend-watch/agents/openai.yaml` | 292 | 텍스트 일치 |

## 5. 배포용 HWPX 내부 경로

- `mimetype`
- `version.xml`
- `settings.xml`
- `Contents/content.hpf`
- `Contents/header.xml`
- `Contents/masterpage0.xml`
- `Contents/masterpage1.xml`
- `Contents/masterpage2.xml`
- `Contents/masterpage3.xml`
- `Contents/masterpage4.xml`
- `Contents/masterpage5.xml`
- `Contents/masterpage6.xml`
- `Contents/masterpage7.xml`
- `Contents/memoExtended.xml`
- `Contents/section0.xml`
- `Contents/section1.xml`
- `Contents/section2.xml`
- `Contents/section3.xml`
- `BinData/image1.jpg`
- `BinData/image10.png`
- `BinData/image11.jpg`
- `BinData/image12.png`
- `BinData/image13.png`
- `BinData/image14.png`
- `BinData/image2.jpg`
- `BinData/image3.jpg`
- `BinData/image4.jpg`
- `BinData/image5.jpg`
- `BinData/image6.jpg`
- `BinData/image7.jpg`
- `BinData/image8.jpg`
- `BinData/image9.jpg`
- `META-INF/container.rdf`
- `META-INF/container.xml`
- `META-INF/manifest.xml`
- `Preview/PrvImage.png`
- `Preview/PrvText.txt`
