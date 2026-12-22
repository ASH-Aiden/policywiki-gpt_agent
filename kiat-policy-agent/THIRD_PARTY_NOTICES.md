# 제3자 구성요소 고지 및 확인 범위

> 아래 비공개 보관 관련 설명은 최초 배포 시점의 기록입니다. 2026년 12월 22일 GitHub 조회 상태는 공개입니다. 저장소 표시 변경으로 기존 이용조건이 변경되지는 않습니다.

확인일: 2026-12-02 (한국시간)

이 문서는 KIAT 에이전트 저장소에 포함된 글꼴 및 기관 양식의 고지와 확인 범위를 기록한다. 이번 대상은 사용자 자신의 비공개 GitHub 저장소이며 외부 사용자 초대나 공개 전환은 포함하지 않는다. 원본 에이전트의 파일은 변경하지 않았다. 저장소 자체에 적용할 라이선스와 글꼴의 라이선스는 별개이며, 아래 글꼴에 저장소의 일반 라이선스를 일괄 적용해서는 안 된다. 이 검토는 기관의 코드·문서 공유 권한을 판단하지 않는다.

## 1. 실제 원본에 포함된 글꼴

[HWPX 조판 글꼴](plugins/kiat-policy-publication/skills/kiat-typeset-hwpx/assets/fonts/)과 [PDF 렌더링 글꼴](plugins/kiat-policy-publication/skills/kiat-render-pdf/assets/fonts/) 양쪽에서 아래 파일을 확인했다. 원본 플러그인 v1.0.3의 글꼴 14개 사본 중 KoPub·Paperlogy 일반 글꼴 12개 파일은 원본 바이트를 유지한다. Noto Sans CJK SC 2개 사본은 `.otf.xz`로 압축 보관하며, 복원한 OTF가 원본과 바이트 단위로 정확히 일치함을 확인했다. 버전·저작권·내장 라이선스는 실제 글꼴의 OpenType `name` 테이블을 읽어 확인했다.

| 글꼴 | 파일 | 확인된 버전 | 재배포 검토 결과 |
|---|---|---|---|
| Paperlogy | `Paperlogy-2ExtraLight.ttf`, `Paperlogy-7Bold.ttf`, `Paperlogy-8ExtraBold.ttf` | 1.001 | SIL OFL 1.1 조건에 따른 재배포 허용 근거 확인 |
| Noto Sans CJK SC | `NotoSansCJKsc-Regular.otf.xz`에 보관, 복원 파일은 `NotoSansCJKsc-Regular.otf` | 2.004 | SIL OFL 1.1 조건에 따른 재배포 허용 근거 확인 |
| KoPub Dotum Pro | `KoPub Dotum_Pro Light.otf`, `KoPub Dotum_Pro Medium.otf`, `KoPub Dotum_Pro Bold.otf` | Light·Medium 2.1.1 / Bold 2.1.2 | 적용되는 제작사 원문 조건을 열람하지 못해 재배포·클라우드 탑재 허용 여부 미확정 |

## 2. Paperlogy

실제 글꼴에 표시된 저작권자: **Copyright © 2024 PT& / Copyright © 2024 피티앤**. 글꼴 내부에 SIL Open Font License 1.1이 명시되어 있다. 원저장소 라이선스의 저작권 표시는 **Copyright 2024 The PAPERLOGY Authors**이다. 배포 시 두 고지를 보존한다.

공식 근거:

- [제작자 안내](https://freesentation.blog/paperlogyfont): **LICENSE** 절에서 OFL에 따른 수정·재배포 가능 범위와 단독 판매·라이선스 변경 제한을 설명한다. **INFO → 라이선스**는 OFL을 표시하고, **최신 버전 / 업데이트 내역**은 1.001을 표시한다.
- [원저장소 라이선스 전문](https://github.com/Freesentation/paperlogy/blob/main/OFL%20license.txt): 첫 저작권 고지와 **PERMISSION & CONDITIONS 제1~5항**.
- [제작자 페이지가 연결하는 라이선스 URL](https://www.designptn.com/wp-content/uploads/2024/08/OFL-license.txt): 링크 존재를 확인했으며, 보존한 전문은 위 원저장소에서 내려받았다.

원본을 소프트웨어와 함께 배포할 때 저작권 고지와 OFL 전문을 각 사본에 포함해야 한다(제2항). 글꼴만 단독으로 판매할 수 없고(제1항), 글꼴에는 OFL을 유지해야 한다(제5항). 수정본에는 Reserved Font Name 관련 조건과 저작권자·저자 이름의 홍보 사용 제한이 적용된다(제3·4항). 글꼴로 작성한 문서 자체가 OFL을 따를 의무는 없다(제5항 마지막 문장).

동봉한 전문: [Paperlogy-OFL-1.1.txt](plugins/kiat-policy-publication/licenses/Paperlogy-OFL-1.1.txt). 원저장소 원문을 수정 없이 복사했다.

## 3. Noto Sans CJK SC

실제 글꼴에 표시된 저작권 고지: **© 2014-2021 Adobe (http://www.adobe.com/).** 글꼴 내부에 SIL Open Font License 1.1이 명시되어 있다.

공식 근거:

- [원저장소 Sans/LICENSE](https://github.com/notofonts/noto-cjk/blob/main/Sans/LICENSE)
- [원문 텍스트](https://raw.githubusercontent.com/notofonts/noto-cjk/main/Sans/LICENSE): 첫 문단의 SIL OFL 1.1 선언, **PREAMBLE**, **PERMISSION & CONDITIONS 제1~5항**.

재배포에는 위 Paperlogy와 같은 OFL 조건이 적용된다. 특히 제2항에 따라 실제 글꼴의 Adobe 저작권 고지와 OFL 전문을 함께 보존한다. 해당 라이선스 파일에는 Adobe 저작권 머리말이 없으므로 이 문서의 실제 글꼴 저작권 고지를 함께 유지한다.

기존 `NotoCJK-LICENSE.txt`는 Debian copyright 형식의 묶음 고지이며, `debian/*` 포장 파일의 별도 라이선스 설명도 들어 있다. 이 포장 파일에 대한 설명을 글꼴 자체의 라이선스와 혼동하지 않는다. 기존 고지는 유지했으며, 실제 글꼴의 저작권을 이 문서에 기록하고 원저장소 OFL 전문을 함께 동봉했다.

동봉한 전문: [NotoSansCJK-OFL-1.1.txt](plugins/kiat-policy-publication/licenses/NotoSansCJK-OFL-1.1.txt). 원저장소 원문을 수정 없이 복사했다.

### 배포상 보관 형태와 원본 복원

Noto 파일은 [HWPX 조판 자원](plugins/kiat-policy-publication/skills/kiat-typeset-hwpx/assets/fonts/NotoSansCJKsc-Regular.otf.xz)과 [PDF 렌더링 자원](plugins/kiat-policy-publication/skills/kiat-render-pdf/assets/fonts/NotoSansCJKsc-Regular.otf.xz)에 동일한 XZ 압축본으로 보관한다. 압축은 글꼴 내부 데이터를 바꾸지 않으며, 두 사본 모두 Python 표준 `lzma`로 복원한 뒤 원본과 바이트가 정확히 일치하는 것을 확인했다.

| 확인 항목 | 값 |
|---|---|
| 각 XZ 파일 크기 | **10,723,600바이트** |
| 복원 OTF 크기 | **16,437,340바이트** |
| 원본 OTF SHA-256 | `cba0f7668c053d6bf66816b8823ea14a2d0ca1d6753912ff982123693780ae59` |
| 원본 OTF Git blob SHA-1 | `79d4b7bd6ea6d4d590896f39485087883b4d6fcb` |
| XZ SHA-256 | `5eac130f989255028d7feee9d0cadb5515e93daa7574a6bdca93390921862662` |

실행 시 두 `hwpx2pdf.py`는 XZ를 Python 표준 `lzma`로 임시 캐시에 복원하고 원본 크기·SHA-256을 확인한 뒤 사용한다. 캐시 위치는 `tempfile.gettempdir()` 아래 `kiat-bundled-fonts-v1/<원본 SHA-256>/`이다. `cloud_pipeline.py --check-only`도 같은 복원 검사를 수행한다. 이 단계에는 외부 다운로드·추가 패키지·사용자 PC가 필요하지 않다. 이 고지는 보관 형태와 원본 복원 범위만 설명하며, 위 라이선스·저작권 고지를 변경하지 않는다.

## 4. KoPub Dotum Pro — 미확정 항목

실제 세 글꼴에 표시된 저작권 고지: **Copyright (c) 2018 Korea Publisher Society. All rights reserved. Font designed by FONTRIX Inc.** 세 파일 모두 이름 테이블의 라이선스 본문·URL 항목(name ID 13·14)이 없었다.

제작사 원문 확인 시도:

- [한국출판인회의 서체 안내](https://www.kopus.org/biz-electronic-font2/)
- [한국출판인회의 서체 라이선스 PDF](https://www.kopus.org/wp-content/uploads/2021/04/%EC%84%9C%EC%B2%B4_%EB%9D%BC%EC%9D%B4%EC%84%A0%EC%8A%A4.pdf)

두 URL 모두 이번 확인에서 `403 Forbidden` 페이지로 이동하여 본문을 읽을 수 없었다. 따라서 특정 제한 조항의 존재나 적용 범위를 확정하지 않았다. 제3자 사이트의 설명, 다른 KoPub 제품의 조건, ‘무료 서체’라는 소개만으로 이 **KoPub Dotum Pro 2.1.1·2.1.2** 파일의 GitHub 재배포나 클라우드 서버 탑재를 허용된 것으로 판정하지 않는다.

이번 검토에서는 이 세 파일을 삭제하거나 교체하지 않았다. 비공개 저장소 보관에 관한 모든 권리를 확인했다고 주장하지 않으며, 이 문서나 저장소의 일반 라이선스는 KoPub 글꼴에 오픈소스 권리를 부여하지 않는다. **외부 재배포·클라우드 서버 탑재 권리는 미확인 상태**로 남긴다. 향후 공개 배포·외부 공유 또는 서버 탑재를 진행하기 전에는 실제 적용되는 제작사 라이선스나 권리자의 허락을 확인해야 한다. 이는 글꼴 사용의 불법성 판정이 아니다.

## 5. 기관 양식

기관 양식인 [KIAT_PolicyBrief_template.hwpx](plugins/kiat-policy-publication/skills/kiat-typeset-hwpx/assets/KIAT_PolicyBrief_template.hwpx)가 이 패키지에 포함되어 있다. 이번 저장 범위는 현재 소유자 개인의 비공개 보관이며, 기관 양식의 외부 공개·재배포·서버 설치에 관한 별도 권한을 확인한 것은 아니다. 저장소 접근 권한이나 이 문서를 그러한 권리의 부여로 해석하지 않는다. 공개 배포나 외부 공유로 범위를 바꾸기 전에 해당 권리자의 조건을 확인해야 한다.

## 6. 동봉한 라이선스 원문의 식별값

다음 파일은 공식 원저장소의 raw URL에서 내려받은 원문을 배포 플러그인과 함께 수정 없이 동봉한 것이다. 아래 식별값은 동봉 파일을 대상으로 확인했다. 플러그인 폴더만 설치해도 이 고지와 두 라이선스 전문이 함께 보존되도록 배치했다.

| 파일 | 바이트 | SHA-256 |
|---|---:|---|
| [Paperlogy-OFL-1.1.txt](plugins/kiat-policy-publication/licenses/Paperlogy-OFL-1.1.txt) | 4,380 | `603b2e7ef9effb9037b0b67f0530cacdc05e71a4e569032d7e4d98c2e6763135` |
| [NotoSansCJK-OFL-1.1.txt](plugins/kiat-policy-publication/licenses/NotoSansCJK-OFL-1.1.txt) | 4,301 | `6a73f9541c2de74158c0e7cf6b0a58ef774f5a780bf191f2d7ec9cc53efe2bf2` |

다운로드 URL:

- <https://raw.githubusercontent.com/Freesentation/paperlogy/main/OFL%20license.txt>
- <https://raw.githubusercontent.com/notofonts/noto-cjk/main/Sans/LICENSE>

이 고지는 확인된 외부 라이선스를 보존하고 미확인 권리의 범위를 명시하기 위한 것이다. 저장소 전체 또는 KoPub·기관 양식에 새로운 오픈소스 이용허락을 부여하지 않는다.
