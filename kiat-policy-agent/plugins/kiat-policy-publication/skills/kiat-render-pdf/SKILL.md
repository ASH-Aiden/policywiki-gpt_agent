---
name: kiat-render-pdf
description: 확정된 KIAT HWPX를 직접 PDF로 변환하고 글꼴·한글·면 배치를 대조할 때 사용
---

# PDF 변환

1. 마지막 조판본 HWPX와 해당 회차를 입력으로 받는다. 입력 파일의 SHA-256을 기록한다. 제공된 [직접 변환기](scripts/hwpx2pdf.py)와 양식의 KoPub·Paperlogy 및 원문 중국어 보완용 Noto CJK 글꼴로 PDF를 만든다. 폰트가 이미 내장된 운영 환경 또는 함께 제공하는 assets/fonts 경로를 사용한다.

2. python scripts/hwpx2pdf.py FINAL.hwpx -o rendered.pdf --font-dir assets/fonts --no-system-fonts --no-pip --strict-fonts --report render.json --png preview 를 실행한다. 변환에는 ReportLab·fontTools·Pillow, 쪽 미리보기에는 PyMuPDF 등을 사용한다. 그다음 `python scripts/pdf_references.py FINAL.hwpx rendered.pdf FINAL.pdf`로 참고문헌 원문 링크를 복원하고 저장 후 대조한다. 실제 경로로 바꿔 실행한다. 생성된 PDF를 원고나 HTML로 별도 재작성하지 않는다.

3. 종료 코드·대체 글꼴·경고·쪽수를 확인한다. 한글 추출, 표지·판권, 요약 한 쪽·워치 두 건 한 쪽, 표 잘림·빈 쪽·참고문헌 링크를 실제 PDF에서 점검한다. 링크가 인쇄용 텍스트로만 남은 경우 정확한 원문과 해당 텍스트 위치를 대조해 클릭 영역을 복구하고 다시 연다. HWPX가 바뀌면 PDF를 새로 만든다.

4. 출력 PDF 및 입력·출력 해시와 실제 변환 결과를 출고 검수에 넘긴다. 형식이 깨졌으면 발생 쪽과 증상을 남기고 교정 후 다시 변환한다.

이 변환 경로는 클라우드 파일 실행환경에서 동작하며 사용자 PC·한글 앱·Codex 연결이 필요하지 않다. 실행 전에 실제 스킬 루트·동봉 글꼴·Python 의존성을 확인한다. 환경에 실행 도구가 없거나 특정 의존성이 없으면 그 기능만 미완료로 정확히 기록하고 원문 조사·원고·선정목록은 이어간다. 단순히 HWPX 전용 편집기가 없다는 이유로 직접 변환기를 시험하지 않고 중단하지 않는다. 지정 글꼴을 사용한 전체 PDF 면을 이미지로 검사하고 PDF만의 수정은 링크 보존 외에는 하지 않는다.
