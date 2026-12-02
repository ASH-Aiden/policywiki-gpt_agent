# 한글 조판 실행
아래 명령은 이 스킬 폴더를 기준으로 실행한다. 경로와 날짜는 해당 회차 값으로 교체한다. 브리프 YAML에는 title과 source_line, 워치에는 그룹 머리말과 두 개의 항목 제목을 둔다. 참고문헌 URL은 원문 주소를 일반 텍스트로 별도 보존한다. 한글 표시 링크에만 넣으면 생성 과정에서 주소를 잃을 수 있다.

```sh
python scripts/build_kiat_hwpx_two_per_page.py --brief brief.md --watch watch.md --template assets/KIAT_PolicyBrief_template.hwpx --date "’26.11.20." --month "2026년 11월" --out raw.hwpx
python scripts/link_references.py raw.hwpx linked.hwpx
python scripts/kiat_typeset.py linked.hwpx final.hwpx --tracking 0 --pdf proof.pdf --renderer scripts/hwpx2pdf.py --font-dir assets/fonts
```

교정 PDF는 시각 검사에 사용한다. 납품용 PDF와 메일이 포함되는지는 요청된 작업 범위에 따른다. 원형의 KoPub 돋움 3종과 Paperlogy 3종을 함께 제공한다. 양식 또는 지정 글꼴이 바뀌면 변경된 원본과 실제 일치 여부를 먼저 확인한다. Python 환경에는 lxml·ReportLab·fontTools·Pillow가 필요하고 PDF 개별 쪽 확인에는 PyMuPDF를 사용할 수 있다.

원문 의미를 유지한 어순 조정과 어절 단위 줄바꿈부터 적용하고 필요할 때만 tracking 값을 -1부터 작은 폭으로 조정한다. 교정본을 실제 열어 요약면 괄호, 워치 제목과 각 항목의 끝, 표지·판권·표·원문 링크까지 확인한다. 예시 날짜나 기존 호수·판권 문구가 새 회차에 의도치 않게 남았는지도 확인한다.

