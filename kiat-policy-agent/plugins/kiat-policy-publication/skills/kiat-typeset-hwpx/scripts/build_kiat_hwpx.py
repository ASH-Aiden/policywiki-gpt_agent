# -*- coding: utf-8 -*-
"""KIAT Policy Brief HWPX 생성기 (2026-11-04, 사용자 지시 "정책브리프랑 동향워치는 이 한글양식에 그대로 넣어서 한글파일 하나로")

사용자가 준 한글 양식(config/KIAT_PolicyBrief_template.hwpx — 2026-12호 원본)의 섹션 XML 을 **문자열 수준**으로
조립한다(ElementTree 재직렬화는 네임스페이스 접두사·속성 순서를 바꿀 수 있어 쓰지 않음).

  section0 표지         : 날짜만 교체 (’26.10.30. → --date)
  section1 정책브리프   : 제목·요약문 상자·본문(01~NN)·붙임(표)·동향워치 표지(목차) 재구성. 그림은 만들지 않는다
  section2 동향워치     : 그룹 라벨(산업·기술동향/정책동향) + 항목(번호 바·본문) + 참고문헌(브리프+워치 합본)
  section3 판권         : 발행월만 교체
  header/masterpage/BinData/settings 는 원본 그대로 → 서식(글꼴·번호 바·표 테두리)이 양식과 동일

입력 md 는 PolicyWiki 개조식 4단(□ / ㅇ / - / *)을 그대로 쓴다. 섹션은 `## 01 제목`, 요약문은 `## 요약문`,
참고문헌은 `## 참고문헌`(∙ 기관 (’26.9.22.). 제목. URL), 표는 마크다운 파이프 표 + 앞줄 `<표 1> 캡션`(또는 `**표 1. 캡션**`)
+ 뒷줄 `출처: …`(또는 `_자료: …_`). 동향워치 md 는 `# 산업·기술동향` / `# 정책동향` 으로 그룹을 나누고
`## 01 제목 (기관, ’26.9.22.)` 로 항목을 시작한다. 번호는 자동 부여(md 의 번호는 무시).
붙임은 `## 붙임 제목` 절(마지막 본문 절 뒤, 쪽나눔) — 양식의 '붙임' 번호 바 + 표마다 번호 표제목 바(1x3 표) + 8.5pt 표.

분량 규칙(2026-11-05 사용자 지시): 정책브리프는 제목·요약문 쪽을 포함해 **최대 6쪽**, 꼭 필요한 표 등은 본문이 아니라
**붙임**으로(붙임은 6쪽 한도 밖). 동향워치 항목은 **A4 절반(12pt 본문 ≤13줄 ≈ 450~600자, 한 쪽에 2건)**, 제목은 번호 바 한 줄(한글 25자 안팎+출처 괄호).
생성기는 글자수·표 높이로 쪽수를 추정해 ⚠ 경고만 한다(실제 쪽수는 한글로 확인 — scripts/hwpx_verify/).

사용:
  python scripts/build_kiat_hwpx.py --brief <정책브리프.md> --watch <동향워치.md> [<동향워치2.md> …]
      --out <출력.hwpx> [--date "’26.11.5."] [--month "2026년 11월"] [--template config/KIAT_PolicyBrief_template.hwpx]
검증: 각 섹션 XML 의 정형성(ET 파싱), paraPr/charPr/style/borderFill 참조가 header 에 존재하는지, 표 행·열 수 일치.
렌더링은 scripts/hwpx_verify/probe.ps1(열림·'손상' 판정)·capture.ps1(쪽 캡처)로 한글 2020 에서 확인한다.
"""
from __future__ import annotations
import sys, re, zipfile, pathlib, argparse, datetime, html, math
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "config" / "KIAT_PolicyBrief_template.hwpx"
HP = "{http://www.hancom.co.kr/hwpml/2011/paragraph}"

# ───────────────────────── 양식 고유 스타일 번호 (header.xml 기준, 2026-12호 템플릿) ─────────────────────────
# (paraPrIDRef, styleIDRef, charPrIDRef 본문, charPrIDRef 굵은 머리말)
BODY = {0: ("44", "1", "9", "127"),     # □  ##네모   KoPub Medium 12
        1: ("55", "2", "60", "82"),     # ㅇ ##동글   Light 12 (머리말 Bold)
        2: ("8", "3", "18", None),      # -  ##하이픈 Light 11 (텍스트에 "- " 포함)
        3: ("14", "4", "0", None)}      # *  ##본문별 Light 10 (텍스트에 "* " 포함)
SUMM = {0: ("23", "14", "6", None),     # 요약문 상자 □ ##요약네모 Medium 11
        1: ("24", "13", "7", None),     # ㅇ ##요약동글 Light 11
        2: ("8", "12", "10", None),     # -  ##요약하이픈 10
        3: ("14", "4", "97", None)}     # *  9pt
CAPTION = ("133", "11", "14")           # <표 1> … ##표제목 (남색 Bold 11)
SOURCE = ("137", "0", "80")             # 출처: …
TNOTE = ("144", "0", "4")               # 표 아래 * 주석
REF = ("59", "22", "17", "125")         # ##참고문헌내용 (URL 글자모양 125)
TOC_GROUP = ("23", "14", "6"); TOC_ITEM = ("24", "13", "7")
TBL_W = 48092                           # 본문 표 너비(양식의 <표 1>·<표 2> 와 동일)
PAGE_H = 68000                          # 본문 영역 높이(HWPUNIT) 추정 — 쪽수 추정용
CHARS_PER_PAGE = 1450                   # 12pt 개조식 본문 실측(2026-11-04: 5,822자 + 표 1.15쪽 = 5.05쪽)
BRIEF_MAX_PAGES = 6                     # 정책브리프 한도(제목·요약문 쪽 포함, 붙임 제외) — 2026-11-05 사용자 지시
WATCH_MAX_LINES = 13                    # 동향워치 항목 = A4 절반: 한 쪽 = 그룹 라벨 + 번호 바 2개 + 12pt 160% 본문 28줄 실측(2026-11-05,
                                        #   790자·16줄 2건은 4줄 넘침) → 항목당 ≤13줄(≈450~600자). 줄 수는 watch_lines(폭 단위)로 추정
TITLE_MAX_UNITS = 29.8                  # 번호 바 제목 한 줄 폭(title_units 단위) — 29.4단위 제목은 20px 여유로 들어갔고 43단위는 '(日' 에서
                                        #   잘림(2026-11-05 실측). 넘치면 줄바꿈 없이 잘리므로 제목은 한글 25자 안팎+출처 괄호로
LSA = ('<hp:linesegarray><hp:lineseg textpos="0" vertpos="0" vertsize="1200" textheight="1200" baseline="1020" '
       'spacing="660" horzpos="0" horzsize="48000" flags="393216"/></hp:linesegarray>')

# ───────────────────────── XML 조각 도구 ─────────────────────────
PTAG = re.compile(r"<hp:p\b[^>]*?(/?)>|</hp:p>")


def split_top(x: str) -> list[tuple[int, int]]:
    """섹션 문자열의 최상위 hp:p 구간 목록(중첩 인식)"""
    out, depth, start = [], 0, None
    for m in PTAG.finditer(x):
        s = m.group(0)
        if s.startswith("</"):
            depth -= 1
            if depth == 0:
                out.append((start, m.end())); start = None
        elif s.endswith("/>"):
            if depth == 0:
                out.append((m.start(), m.end()))
        else:
            if depth == 0:
                start = m.start()
            depth += 1
    return out


def find_elem(s: str, start: int, tag: str) -> int:
    """start(여는 태그 시작)에서 같은 태그의 닫는 태그 끝 위치"""
    pat = re.compile(rf"<{tag}\b[^>]*?(/?)>|</{tag}>")
    depth = 0
    for m in pat.finditer(s, start):
        t = m.group(0)
        if t.startswith("</"):
            depth -= 1
            if depth == 0:
                return m.end()
        elif t.endswith("/>"):
            if depth == 0:
                return m.end()
        else:
            depth += 1
    raise ValueError(f"unclosed <{tag}> at {start}")


def text_of(frag: str) -> str:
    return "".join(re.findall(r"<hp:t>([^<]*)</hp:t>", frag))


def esc(t: str) -> str:
    return html.escape(t, quote=False)


def run(cp: str, text: str) -> str:
    return f'<hp:run charPrIDRef="{cp}"><hp:t>{esc(text)}</hp:t></hp:run>'


def para(pp: str, st: str, runs: str, pb: bool = False) -> str:
    return (f'<hp:p id="2147483648" paraPrIDRef="{pp}" styleIDRef="{st}" pageBreak="{1 if pb else 0}" '
            f'columnBreak="0" merged="0">{runs}{LSA}</hp:p>')


def empty_para(pp: str = "0", st: str = "0", cp: str = "5") -> str:
    return (f'<hp:p id="2147483648" paraPrIDRef="{pp}" styleIDRef="{st}" pageBreak="0" columnBreak="0" '
            f'merged="0"><hp:run charPrIDRef="{cp}"/>{LSA}</hp:p>')


_ID = [1300000000]
_Z = [500]            # 새 개체의 zOrder — 양식의 기존 개체(최대 71)와 겹치지 않게 500부터


def next_z() -> int:
    _Z[0] += 1
    return _Z[0]


def fresh_ids(frag: str) -> str:
    """복제한 개체(container/rect/tbl/pic …)의 id·instid·zOrder 를 새 번호로 — 같은 개체 id 가 두 번 나오지 않게"""
    def fix(m):
        tag = m.group(0)
        def rep(mm):
            _ID[0] += 1
            return f'{mm.group(1)}="{_ID[0]}"'
        tag = re.sub(r'\b(id|instid)="\d+"', rep, tag)
        return re.sub(r'\bzOrder="\d+"', lambda mm: f'zOrder="{next_z()}"', tag)
    return re.sub(r"<hp:(?:container|rect|tbl|pic|line|polygon|ellipse|curve|ole)\b[^>]*>", fix, frag)


def clean(t: str) -> str:
    """md 장식 제거: [[a|b]]→b, [text](url)→text, 양끝 공백"""
    t = re.sub(r"\[\[([^\]|]*\|)?([^\]]*)\]\]", r"\2", t)
    t = re.sub(r"\[([^\]]+)\]\((?:[^)]+)\)", r"\1", t)
    return t.strip()


def runs_for(text: str, cp: str, cp_bold: str | None) -> str:
    """'(머리말) 본문' → 머리말을 굵게, **굵게** 지원. 굵은 글자모양이 없는 수준은 그대로"""
    text = clean(text)
    parts: list[tuple[bool, str]] = []
    if cp_bold:
        m = re.match(r"^(\([^()]{1,40}\))\s*(.*)$", text, flags=re.S)
        if m:
            parts.append((True, m.group(1))); text = " " + m.group(2)
    for seg in re.split(r"(\*\*[^*]+\*\*)", text):
        if not seg:
            continue
        if seg.startswith("**") and seg.endswith("**") and len(seg) > 4:
            parts.append((True, seg[2:-2]))
        else:
            parts.append((False, seg))
    return "".join(run(cp_bold if (b and cp_bold) else cp, s) for b, s in parts)


# ───────────────────────── md 파싱 ─────────────────────────
class Doc:
    def __init__(self):
        self.meta: dict = {}
        self.summary: list = []          # [('line', lvl, text)]
        self.sections: list = []         # [(title, tag, blocks)]
        self.groups: list = []           # 동향워치: [(group, [(title, tag, blocks)])]
        self.appendix: list = []         # 정책브리프 붙임: [(title, blocks)] — 표는 여기로(본문 6쪽 한도 밖)
        self.refs: list = []


LEVEL_RES = [(0, re.compile(r"^\s*□\s*(.*)$")),
             (1, re.compile(r"^\s*[ㅇ○]\s*(.*)$")),
             (2, re.compile(r"^\s*[-–]\s+(.*)$")),
             (3, re.compile(r"^\s*[*※]\s*(.*)$"))]
CAP_RE = re.compile(r"^\**\s*(?:<|&lt;|＜)?\s*표\s*(\d+)\s*(?:>|&gt;|＞|\.)\s*(.*?)\**\s*$")
SRC_RE = re.compile(r"^_?\s*(?:출처|자료)\s*[:：]\s*(.*?)\s*_?$")
REF_RE = re.compile(r"^\s*[∙•·\-]\s*(.*)$")


def split_tag(title: str) -> tuple[str, str | None]:
    """'제목 (기관, ’26.9.22.)' → ('제목', '(기관, ’26.9.22.)') — 끝의 괄호 묶음(중첩 허용)"""
    t = title.rstrip()
    if not t.endswith(")"):
        return t, None
    depth = 0
    for i in range(len(t) - 1, -1, -1):
        if t[i] == ")":
            depth += 1
        elif t[i] == "(":
            depth -= 1
            if depth == 0:
                tag = t[i:]
                if re.search(r"[’'`]\d\d|\d{4}|20\d\d", tag) or "," in tag:
                    return t[:i].rstrip(" —–-"), tag
                return t, None
    return t, None


def parse_md(path: pathlib.Path) -> Doc:
    d = Doc()
    raw = path.read_text(encoding="utf-8")
    if raw.startswith("---"):
        end = raw.find("\n---", 3)
        for ln in raw[3:end].splitlines():
            if ":" in ln:
                k, v = ln.split(":", 1); d.meta[k.strip()] = v.strip().strip('"')
        raw = raw[end + 4:]
    mode = "body"              # body | summary | refs
    cur_group = None; cur = None     # cur = blocks list of current section/entry
    blocks: list = []
    lines = raw.splitlines(); i = 0
    while i < len(lines):
        ln = lines[i].rstrip(); i += 1
        if not ln.strip() or ln.strip() in ("---", "***") or ln.lstrip().startswith(">"):
            continue
        if ln.lstrip().startswith("<!--"):
            continue
        m = re.match(r"^(#{1,6})\s*(.*?)\s*#*$", ln)
        if m:
            level, text = len(m.group(1)), clean(m.group(2))
            if text == "요약문":
                mode = "summary"; cur = d.summary; continue
            if text.startswith("참고문헌"):
                mode = "refs"; cur = None; continue
            if level == 1:
                if re.fullmatch(r"[^\s—–:]{1,12}동향", text):   # 동향워치 그룹 라벨(산업·기술동향 / 정책동향)
                    cur_group = (text, []); d.groups.append(cur_group); mode = "body"; cur = None
                continue                                # 그 밖의 H1(문서 제목)은 무시 — frontmatter title 사용
            mode = "body"
            if cur_group is None and text.startswith("붙임"):        # `## 붙임 제목` — 정책브리프 붙임(표 등)
                atitle = re.sub(r"^붙임\s*\d*\s*[.:：)]?\s*", "", text)
                blocks = []
                d.appendix.append((atitle, blocks)); cur = blocks
                continue
            num = re.match(r"^(\d{1,2})[.)]?\s+(.*)$", text)
            if num:
                text = num.group(2)
            title, tag = split_tag(text)
            blocks = []
            if cur_group is not None:
                cur_group[1].append((title, tag, blocks))
            else:
                d.sections.append((title, tag, blocks))
            cur = blocks
            continue
        if mode == "refs":
            r = REF_RE.match(ln)
            d.refs.append("∙ " + clean(r.group(1) if r else ln))
            continue
        if cur is None:
            continue
        if ln.lstrip().startswith("|"):
            rows = []
            j = i - 1
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                cells = [clean(c) for c in lines[j].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{2,}:?", c.strip()) for c in cells if c.strip()):
                    rows.append(cells)
                j += 1
            i = j
            cur.append(("table", rows)); continue
        c = CAP_RE.match(ln.strip())
        if c and len(ln.strip()) < 120:
            cur.append(("caption", f"<표 {c.group(1)}> {clean(c.group(2))}")); continue
        s = SRC_RE.match(ln.strip())
        if s and len(ln.strip()) < 200:
            cur.append(("source", "출처: " + clean(s.group(1)))); continue
        for lvl, rx in LEVEL_RES:
            mm = rx.match(ln)
            if mm:
                txt = mm.group(1)
                if lvl == 3:
                    marker = "※" if ln.lstrip().startswith("※") else "*"
                    prev = cur[-1][0] if cur else ""
                    if prev in ("table", "source"):
                        cur.append(("tnote", f"{marker} {txt}")); break
                    txt = f"{marker} {txt}"
                cur.append(("line", lvl, txt)); break
        else:
            cur.append(("line", 0, ln.strip()))
    return d


# ───────────────────────── 문단·표 생성 ─────────────────────────
def line_para(lvl: int, text: str, styles: dict) -> str:
    pp, st, cp, cpb = styles[lvl]
    text = clean(text)
    if lvl == 2:
        text = "- " + text
    elif lvl == 3:
        if not text.startswith(("* ", "※ ")):
            text = ("※ " + text[1:].lstrip()) if text.startswith("※") else ("* " + text.lstrip("* "))
    return para(pp, st, runs_for(text, cp, cpb))


def col_widths(n: int, total: int = TBL_W) -> list[int]:
    ratio = {1: [1], 2: [0.30, 0.70], 3: [0.22, 0.39, 0.39], 4: [0.18, 0.26, 0.28, 0.28]}.get(n) or [1 / n] * n
    w = [int(total * r) for r in ratio]
    w[-1] += total - sum(w)
    return w


def cell_paras(text: str, col: int, ncol: int, header: bool, width: int, dense: bool = False) -> str:
    """셀 문단: 머리글(흰 글씨 9/115), 첫 열(가운데 Medium 112), 나머지(짧으면 가운데 62, 길면 ∙ 목록 5/6/59).
    dense(붙임 표)는 양식 붙임 표(17x6)의 8.5pt 글자모양 — 191 머리글 / 192 첫 열 / 193 가운데 / 194 왼쪽(pp=127)"""
    parts = [p.strip() for p in re.split(r"<br\s*/?>|\s/\s", text) if p.strip()] or [""]
    out = []
    for p in parts:
        p = re.sub(r"\*\*", "", p)
        if dense:
            if header:
                out.append(para("126", "0", run("191", p)))
            elif col == 0:
                out.append(para("126", "0", run("192", p)))
            elif len(p) <= 14 and len(parts) == 1 and not p.startswith("∙"):
                out.append(para("126", "0", run("193", p)))
            else:
                out.append(para("127", "0", run("194", p if p.startswith("∙") else "∙ " + p)))
            continue
        if header:
            out.append(para("9", "0", run("115", p)))
        elif col == 0:
            out.append(para("9", "0", run("112", p)))
        else:
            inner_chars = max(8, (width - 1020) // 1000)
            if len(p) <= min(14, inner_chars) and len(parts) == 1 and not p.startswith("∙"):
                out.append(para("7", "0", run("62", p)))
            else:
                out.append(para("131", "6", run("59", p if p.startswith("∙") else "∙ " + p)))   # 왼쪽정렬(양쪽정렬 pp=5 는 글자 벌어짐)
    return "".join(out)


def est_height(text: str, width: int, dense: bool = False) -> int:
    parts = [p for p in re.split(r"<br\s*/?>|\s/\s", text) if p.strip()] or [""]
    cpl = max(8, (width - 1020) // (650 if dense else 1000))   # dense 8.5pt 실측 27자/18,770HU(2026-11-05) — 850 은 줄 수 1.7배 과대
    lines = sum(max(1, -(-len(re.sub(r"\*\*", "", p)) // cpl)) for p in parts)
    return max(1700, lines * 1300 + 350) if dense else max(1850, lines * 1500 + 350)


def make_table(rows: list[list[str]], dense: bool = False) -> str:
    ncol = max(len(r) for r in rows)
    rows = [r + [""] * (ncol - len(r)) for r in rows]
    widths = col_widths(ncol)
    trs = []
    heights = []
    for ri, r in enumerate(rows):
        h = max(est_height(c, widths[ci], dense) for ci, c in enumerate(r)) if ri else (1700 if dense else 1850)
        heights.append(h)
        tcs = []
        last = ri == len(rows) - 1
        for ci, c in enumerate(r):
            if ri == 0:
                bf = "14" if ci == 0 else ("16" if ci == ncol - 1 else "15")
            else:
                base = 17 if ci == 0 else (19 if ci == ncol - 1 else 18)
                bf = str(base + (3 if last else 0))
            tcs.append(f'<hp:tc name="" header="{1 if ri == 0 else 0}" hasMargin="0" protect="0" editable="0" dirty="0" borderFillIDRef="{bf}">'
                       f'<hp:subList id="" textDirection="HORIZONTAL" lineWrap="BREAK" vertAlign="CENTER" linkListIDRef="0" '
                       f'linkListNextIDRef="0" textWidth="0" textHeight="0" hasTextRef="0" hasNumRef="0">'
                       f'{cell_paras(c, ci, ncol, ri == 0, widths[ci], dense)}</hp:subList>'
                       f'<hp:cellAddr colAddr="{ci}" rowAddr="{ri}"/><hp:cellSpan colSpan="1" rowSpan="1"/>'
                       f'<hp:cellSz width="{widths[ci]}" height="{h}"/>'
                       f'<hp:cellMargin left="510" right="510" top="141" bottom="141"/></hp:tc>')
        trs.append("<hp:tr>" + "".join(tcs) + "</hp:tr>")
    _ID[0] += 1
    tbl = (f'<hp:tbl id="{_ID[0]}" zOrder="{next_z()}" numberingType="TABLE" textWrap="TOP_AND_BOTTOM" '
           f'textFlow="BOTH_SIDES" lock="0" dropcapstyle="None" pageBreak="CELL" repeatHeader="1" rowCnt="{len(rows)}" '
           f'colCnt="{ncol}" cellSpacing="0" borderFillIDRef="4" noAdjust="0">'
           f'<hp:sz width="{TBL_W}" widthRelTo="ABSOLUTE" height="{sum(heights)}" heightRelTo="ABSOLUTE" protect="0"/>'
           # 글자처럼 취급(treatAsChar=1) 표는 쪽 경계에서 통째로 다음 쪽으로 넘어가 반 쪽이 비었다(2026-11-04 한글 2020 실측).
           # 양식의 긴 표(17x6)와 같이 자리차지(treatAsChar=0, TOP_AND_BOTTOM) 로 두면 셀 단위로 나뉜다.
           f'<hp:pos treatAsChar="0" affectLSpacing="0" flowWithText="1" allowOverlap="0" holdAnchorAndSO="0" '
           f'vertRelTo="PARA" horzRelTo="PARA" vertAlign="TOP" horzAlign="LEFT" vertOffset="0" horzOffset="0"/>'
           f'<hp:outMargin left="0" right="0" top="0" bottom="0"/><hp:inMargin left="283" right="283" top="425" bottom="425"/>'
           + "".join(trs) + "</hp:tbl>")
    return (f'<hp:p id="2147483648" paraPrIDRef="122" styleIDRef="0" pageBreak="0" columnBreak="0" merged="0">'
            f'<hp:run charPrIDRef="5">{tbl}<hp:t/></hp:run>{LSA}</hp:p>')


def body_paras(blocks: list, styles: dict = BODY, bar: str | None = None) -> list[str]:
    """bar(붙임 표제목 바 원형)가 있으면 붙임 모드: `<표 N> 제목` 캡션은 번호 표제목 바로, 표는 8.5pt 붙임 표로"""
    out = []
    for b in blocks:
        kind = b[0]
        if kind == "line":
            out.append(line_para(b[1], b[2], styles))
        elif kind == "caption":
            m = re.match(r"^<표\s*(\d+)>\s*(.*)$", b[1])
            if bar and m:
                out.append(make_table_bar(bar, m.group(1), m.group(2)))
            else:
                out.append(para(CAPTION[0], CAPTION[1], run(CAPTION[2], b[1])))
        elif kind == "table":
            out.append(make_table(b[1], dense=bool(bar)))
        elif kind == "source":
            out.append(para(SOURCE[0], SOURCE[1], run(SOURCE[2], b[1])))
        elif kind == "tnote":
            out.append(para(TNOTE[0], TNOTE[1], run(TNOTE[2], b[1])))
    return out


def make_heading(proto: str, num: str, title: str, tag: str | None = None, pb: bool | None = None,
                 pp: str | None = None) -> str:
    """번호 바(container 안의 rect 2개: 번호 pp=4/st=16, 제목 pp=1/st=15; 붙임 바는 st=0) 복제"""
    h = proto
    if pp:
        h = re.sub(r'^(<hp:p [^>]*?paraPrIDRef=")\d+(")', lambda m: m.group(1) + pp + m.group(2), h, count=1)
    if pb is not None:
        h = re.sub(r'^(<hp:p [^>]*?pageBreak=")\d(")', lambda m: m.group(1) + ("1" if pb else "0") + m.group(2), h, count=1)
    h, n1 = re.subn(r'(<hp:p [^>]*paraPrIDRef="4" styleIDRef="\d+"[^>]*>).*?</hp:linesegarray>',
                    lambda m: m.group(1) + run("15", num) + LSA, h, count=1, flags=re.S)
    title_runs = run("34", clean(title)) + ((run("34", " ") + run("57", tag)) if tag else "")
    h, n2 = re.subn(r'(<hp:p [^>]*paraPrIDRef="1" styleIDRef="\d+"[^>]*>).*?</hp:linesegarray>',
                    lambda m: m.group(1) + title_runs + LSA, h, count=1, flags=re.S)
    assert n1 == 1 and n2 == 1, "heading prototype shape changed"
    return fresh_ids(h)


def make_table_bar(proto: str, num: str, title: str) -> str:
    """붙임 표제목 바(1x3 표: 남색 번호 상자 | 간격 | 제목) 복제 — 양식 붙임의 '1 | 16개국 … (WMBC, 2026)'.
    제목 끝의 괄호(출처·연도)는 양식처럼 작은 글자(190)로"""
    m = re.match(r"^(.*?)(\s*\([^()]*\))?\s*$", clean(title), flags=re.S)
    main, suffix = m.group(1).strip(), (m.group(2) or "").rstrip()
    h, n1 = re.subn(r'(<hp:p [^>]*paraPrIDRef="124"[^>]*><hp:run charPrIDRef="15">)<hp:t>[^<]*</hp:t>',
                    lambda mm: mm.group(1) + f"<hp:t>{esc(num)}</hp:t>", proto, count=1)
    h, n2 = re.subn(r'(<hp:p [^>]*paraPrIDRef="125"[^>]*>).*?(<hp:linesegarray>)',
                    lambda mm: mm.group(1) + run("189", main) + (run("190", suffix) if suffix else "") + mm.group(2),
                    h, count=1, flags=re.S)
    assert n1 == 1 and n2 == 1, "appendix table-bar prototype shape changed"
    return fresh_ids(h)


def replace_sublist(container: str, anchor: str, inner: str, keep_tail_para_pp: str | None = None) -> str:
    """anchor(예: borderFillIDRef="9") 다음 subList 의 내용을 inner 로 교체. keep_tail_para_pp 가 있으면
    기존 내용 중 그 paraPr 문단(원문 상자)을 찾아 돌려받을 수 있게 (inner 생성 시 사용) — 여기서는 단순 교체"""
    i = container.index(anchor)
    j = container.index("<hp:subList", i)
    k = find_elem(container, j, "hp:subList")
    open_end = container.index(">", j) + 1
    return container[:open_end] + inner + container[k - len("</hp:subList>"):]


def sublist_inner(container: str, anchor: str) -> str:
    i = container.index(anchor)
    j = container.index("<hp:subList", i)
    k = find_elem(container, j, "hp:subList")
    open_end = container.index(">", j) + 1
    return container[open_end:k - len("</hp:subList>")]


# ───────────────────────── 섹션 조립 ─────────────────────────
def build_cover(x: str, date_str: str) -> str:
    x, n = re.subn(r"<hp:t>’\d\d\.\d{1,2}\.\d{1,2}\.</hp:t>", f"<hp:t>{esc(date_str)}</hp:t>", x)
    assert n == 1, f"cover date runs: {n}"
    return x


def build_brief(x: str, brief: Doc, toc_groups: list) -> str:
    spans = split_top(x)
    head, tail = x[:spans[0][0]], x[spans[-1][1]:]
    P = [x[a:b] for a, b in spans]
    P0 = P[0]
    title = brief.meta.get("title") or brief.meta.get("hwpx_title") or "제목 없음"
    P0, n = re.subn(r'(<hp:p [^>]*paraPrIDRef="42" styleIDRef="17"[^>]*><hp:run charPrIDRef="101"><hp:t>)[^<]*(</hp:t>.*?)<hp:linesegarray>.*?</hp:linesegarray>',
                    lambda m: m.group(1) + esc(clean(title)) + m.group(2) + LSA, P0, count=1, flags=re.S)
    assert n == 1, "title paragraph not found"
    # 요약문 상자: 기존 내용에서 '원문:' 상자 문단(pp=130)만 재사용
    inner_old = sublist_inner(P0, 'borderFillIDRef="9"')
    m = re.search(r'<hp:p [^>]*paraPrIDRef="130"', inner_old)
    assert m, "원문 box paragraph not found"
    src_para = inner_old[m.start():find_elem(inner_old, m.start(), "hp:p")]
    src_line = brief.meta.get("source_line") or ""
    if src_line:
        src_para, n = re.subn(r'(<hp:p [^>]*paraPrIDRef="61" styleIDRef="8"[^>]*>).*?</hp:linesegarray>',
                              lambda mm: mm.group(1) + run("16", clean(src_line)) + LSA, src_para, count=1, flags=re.S)
        assert n == 1
    summ = [line_para(b[1], b[2], SUMM) for b in brief.summary if b[0] == "line"]
    P0 = replace_sublist(P0, 'borderFillIDRef="9"', "".join(summ) + fresh_ids(src_para))
    # 번호 바 원형: 01(쪽나눔, pp=118) / 02 이후(pp=119)
    H_first = next(p for p in P if "<hp:container" in p and text_of(p).startswith("01"))
    H_next = next(p for p in P if "<hp:container" in p and text_of(p).startswith("02"))
    # 동향워치 표지(목차) 문단과 그 뒤 꼬리 문단
    ti = next(i for i, p in enumerate(P) if "목차" in text_of(p) and 'rowCnt="2"' in p)
    toc = P[ti]; trailing = P[ti + 1:]
    out = [head, P0]
    for idx, (title_, tag, blocks) in enumerate(brief.sections):
        out.append(make_heading(H_first if idx == 0 else H_next, f"{idx + 1:02d}", title_, None, pb=(idx == 0)))
        out += body_paras(blocks, BODY)
    if brief.appendix:
        # 붙임: 양식의 '붙임' 번호 바(pp=122, 쪽나눔) + 바로 뒤 표제목 바(1x3 표) 원형
        ai_ = next(i for i, p in enumerate(P) if "<hp:container" in p and text_of(p).startswith("붙임"))
        A_PROTO, BAR_PROTO = P[ai_], P[ai_ + 1]
        assert 'rowCnt="1"' in BAR_PROTO and 'colCnt="3"' in BAR_PROTO, "appendix table-bar prototype not found"
        for ai, (atitle, blocks) in enumerate(brief.appendix):
            t = f"{ai + 1}. {atitle}" if len(brief.appendix) > 1 else atitle
            out.append(make_heading(A_PROTO, "붙임", t, None, pb=True))
            out += body_paras(blocks, BODY, bar=BAR_PROTO)
    inner = []
    for gi, (gname, entries) in enumerate(toc_groups):
        if gi:
            inner.append(empty_para("0", "0", "11"))
        inner.append(para(TOC_GROUP[0], TOC_GROUP[1], run(TOC_GROUP[2], gname)))
        for (t, tag, _b) in entries:
            inner.append(para(TOC_ITEM[0], TOC_ITEM[1], run(TOC_ITEM[2], f"{clean(t)} {tag}" if tag else clean(t))))
    inner.append(empty_para("58", "5", "4"))
    out.append(replace_sublist(toc, 'borderFillIDRef="9"', "".join(inner)))
    out += trailing
    out.append(tail)
    return "".join(out)


def ref_para(text: str) -> str:
    m = re.search(r"https?://\S+", text)
    if not m:
        return para(REF[0], REF[1], run(REF[2], text))
    runs = run(REF[2], text[:m.start()]) + run(REF[3], m.group(0))
    rest = text[m.end():].strip()
    if rest:
        runs += run(REF[2], " " + rest)
    return para(REF[0], REF[1], runs)


def build_watch(x: str, groups: list, refs: list) -> str:
    spans = split_top(x)
    head, tail = x[:spans[0][0]], x[spans[-1][1]:]
    P = [x[a:b] for a, b in spans]
    P0 = P[0]
    label_rx = r'(<hp:p [^>]*paraPrIDRef="6" styleIDRef="24"[^>]*><hp:run charPrIDRef="1"><hp:t>)[^<]*(</hp:t>.*?)<hp:linesegarray>.*?</hp:linesegarray>'
    first_name = groups[0][0] if groups else "산업·기술동향"
    P0, n = re.subn(label_rx, lambda m: m.group(1) + esc(first_name) + m.group(2) + LSA, P0, count=1, flags=re.S)
    assert n == 1
    GROUP_PROTO = next(p for p in P[1:] if 'rowCnt="1"' in p and text_of(p).strip() in ("정책동향", "산업·기술동향"))
    H_PROTO = next(p for p in P if "<hp:container" in p)
    REF_HEAD = next(p for p in P if text_of(p).strip() == "참고문헌")
    out = [head, P0]
    for gi, (gname, entries) in enumerate(groups):
        if gi:
            out.append(empty_para("0", "0", "50"))
            g = re.sub(label_rx, lambda m: m.group(1) + esc(gname) + m.group(2) + LSA, GROUP_PROTO, count=1, flags=re.S)
            out.append(fresh_ids(g))
        for ei, (title, tag, blocks) in enumerate(entries):
            out.append(make_heading(H_PROTO, f"{ei + 1:02d}", title, tag, pb=False))
            out += body_paras(blocks, BODY)
    out.append(REF_HEAD)
    out.append(empty_para("0", "0", "86"))
    for r in refs:
        out.append(ref_para(r))
    out += [empty_para(REF[0], REF[1], REF[2])] * 2
    out.append(tail)
    return "".join(out)


def validate(sections: list[str], hdr: str) -> list[str]:
    ids = {k: set(re.findall(rf'<hh:{k} id="(\d+)"', hdr)) for k in ("paraPr", "charPr", "borderFill", "style")}
    report = []
    for n, s in enumerate(sections):
        root = ET.fromstring(s.encode("utf-8"))
        for attr, key in (("paraPrIDRef", "paraPr"), ("charPrIDRef", "charPr"),
                          ("borderFillIDRef", "borderFill"), ("styleIDRef", "style")):
            missing = set(re.findall(rf'{attr}="(\d+)"', s)) - ids[key]
            if missing:
                raise SystemExit(f"section{n}: {attr} not in header: {sorted(missing)}")
        ntbl = 0
        for tbl in root.iter(HP + "tbl"):
            ntbl += 1
            trs = tbl.findall(HP + "tr")
            if len(trs) != int(tbl.get("rowCnt")):
                raise SystemExit(f"section{n}: table rowCnt {tbl.get('rowCnt')} != {len(trs)}")
            merged = any(sp.get("colSpan") != "1" or sp.get("rowSpan") != "1" for sp in tbl.iter(HP + "cellSpan"))
            for tr in trs:
                if not merged and len(tr.findall(HP + "tc")) != int(tbl.get("colCnt")):
                    raise SystemExit(f"section{n}: table colCnt mismatch")
        # 한글은 lineseg textpos 가 문단 글자수를 넘으면 '문서가 손상되었거나 변조' 로 판정하고 열지 않는다
        # (2026-11-04 실측: 양식 문단의 글만 바꾸고 2줄짜리 linesegarray 를 남겼다가 발생). 순수 텍스트 문단만 검사
        for pe in root.iter(HP + "p"):
            kids = [c for r in pe.findall(HP + "run") for c in r]
            if not kids or any(c.tag != HP + "t" or len(c) for c in kids):
                continue
            lsa = pe.find(HP + "linesegarray")
            tps = [int(ls.get("textpos", "0")) for ls in lsa] if lsa is not None else []
            tlen = sum(len(c.text or "") for c in kids)
            if len(tps) > 1 and max(tps) >= tlen:
                raise SystemExit(f"section{n}: lineseg textpos {tps} >= 글자수 {tlen}: "
                                 f"{''.join(c.text or '' for c in kids)[:40]!r} — 양식 문단 글만 바꾸고 LSA 를 남겼는지 확인")
        nparas = len(split_top(s))
        report.append(f"section{n}: {len(s):,} chars, {nparas} top-level paragraphs, {ntbl} tables")
    return report


def volume(blocks: list) -> tuple[int, int]:
    """(글자수, 표 높이 HWPUNIT) — 쪽수 추정용"""
    chars, th = 0, 0
    for b in blocks:
        if b[0] == "line":
            chars += len(clean(b[2]))
        elif b[0] in ("caption", "source", "tnote"):
            chars += 40
        elif b[0] == "table":
            rows = b[1]; ncol = max(len(r) for r in rows); widths = col_widths(ncol)
            th += 2000 + sum(max(est_height(c, widths[ci]) for ci, c in enumerate(r + [""] * (ncol - len(r)))) for r in rows)
    return chars, th


def title_units(s: str) -> float:
    """제목 바 폭 추정(전각 1, 영숫자·반각 기호 0.55, 공백 0.35, ’‘ 0.3) — 2026-11-05 실측: 29.4단위 제목은 20px 여유, 43단위는 잘림"""
    u = 0.0
    for ch in clean(s):
        u += 0.35 if ch == " " else 0.3 if ch in "’‘" else 0.55 if ord(ch) < 0x2000 else 1.0
    return u


def watch_lines(blocks: list) -> int:
    """동향워치 항목의 12pt 본문 줄 수 추정 — 한 줄 ≈ □ 48단위 / ㅇ 46단위(들여쓰기) / 그 아래 50단위(11·10pt), 2026-11-05 실측"""
    n = 0
    for b in blocks:
        if b[0] == "line":
            cap = 48.0 if b[1] == 0 else 46.0 if b[1] == 1 else 50.0
            n += max(1, math.ceil(title_units(b[2]) / cap))
        elif b[0] in ("caption", "source", "tnote"):
            n += 1
        elif b[0] == "table":
            n += 2 * len(b[1])
    return n


def length_report(brief: Doc, groups: list) -> list[str]:
    """분량 규칙(2026-11-05): 정책브리프 ≤6쪽(제목·요약문 쪽 포함, 붙임 제외), 본문에 표 금지(붙임으로),
    동향워치 항목 ≤ A4 절반(12pt ≤13줄 — 한 쪽에 라벨+2건 = 본문 28줄 실측), 제목은 번호 바 한 줄(≤TITLE_MAX_UNITS 단위).
    추정치라 ⚠ 경고만 — 실제 쪽수는 한글로 확인(scripts/hwpx_verify/)"""
    out = []
    chars = th = 0
    for _t, _g, blocks in brief.sections:
        c, t = volume(blocks); chars += c; th += t
    body = chars / CHARS_PER_PAGE + th / PAGE_H + 0.06 * len(brief.sections)
    est = 1 + body
    out.append(f"{'⚠ ' if est > BRIEF_MAX_PAGES else ''}정책브리프 추정 {est:.1f}쪽(제목·요약문 1 + 본문 {body:.1f}, 한도 {BRIEF_MAX_PAGES}) "
               f"— 본문 {chars:,}자, 표 {th / PAGE_H:.2f}쪽, 붙임 {len(brief.appendix)}개")
    if th:
        out.append("⚠ 본문 절에 표가 있다 — 규칙상 표는 `## 붙임` 절로")
    for i, (t, _g, _b) in enumerate(brief.sections, 1):
        if (u := title_units(t)) > TITLE_MAX_UNITS:
            out.append(f"⚠ 정책브리프 {i:02d} 제목 {u:.1f}단위 > {TITLE_MAX_UNITS} — 번호 바 한 줄을 넘쳐 잘린다(한글 25자 안팎으로)")
    for t, _b in brief.appendix:
        if (u := title_units(t)) > TITLE_MAX_UNITS:
            out.append(f"⚠ 붙임 제목 {u:.1f}단위 > {TITLE_MAX_UNITS} — 번호 바 한 줄을 넘쳐 잘린다")
    for _g, entries in groups:
        for title, _tag, blocks in entries:
            c, t = volume(blocks); n = watch_lines(blocks); u = title_units(title)
            bad = [w for w, hit in ((f"{n}줄 > {WATCH_MAX_LINES}줄(한 쪽 2건 불가)", n > WATCH_MAX_LINES), ("표 포함", bool(t)),
                                    (f"제목 {u:.1f}단위 > {TITLE_MAX_UNITS}(바 넘침·잘림)", u > TITLE_MAX_UNITS)) if hit]
            out.append(("⚠ " if bad else "") + f"동향워치 '{clean(title)[:28]}' 약 {n}줄·{c:,}자"
                       + (" — " + ", ".join(bad) if bad else f" (≤{WATCH_MAX_LINES}줄, 제목 {u:.1f}/{TITLE_MAX_UNITS})"))
    return out


def build(template: pathlib.Path, brief_md: pathlib.Path, watch_mds: list[pathlib.Path], out: pathlib.Path,
          date_str: str, month_str: str) -> pathlib.Path:
    z = zipfile.ZipFile(template)
    infos = z.infolist()
    files = {i.filename: z.read(i.filename) for i in infos}
    hdr = files["Contents/header.xml"].decode("utf-8")
    sec = [files[f"Contents/section{i}.xml"].decode("utf-8") for i in range(4)]
    brief = parse_md(brief_md)
    groups: list = []
    refs = list(brief.refs)
    for wm in watch_mds:
        w = parse_md(wm)
        if w.groups:
            groups += w.groups
        elif w.sections:
            groups.append(("산업·기술동향", w.sections))
        refs += w.refs
    if not brief.sections:
        raise SystemExit("정책브리프 md 에 '## 01 …' 절이 없다")
    new = {}
    sec[0] = build_cover(sec[0], date_str)
    sec[1] = build_brief(sec[1], brief, groups)
    sec[2] = build_watch(sec[2], groups, refs)
    sec[3], n = re.subn(r"<hp:t>\d{4}년 \d{1,2}월</hp:t>", f"<hp:t>{esc(month_str)}</hp:t>", sec[3])
    for i in range(4):
        new[f"Contents/section{i}.xml"] = sec[i].encode("utf-8")
    for line in validate(sec, hdr):
        print("  " + line)
    for line in length_report(brief, groups):
        print("  " + line)
    title = clean(brief.meta.get("title", "KIAT Policy Brief"))
    hpf = files["Contents/content.hpf"].decode("utf-8")
    hpf = re.sub(r"<opf:title>.*?</opf:title>", f"<opf:title>{esc(title)}</opf:title>", hpf, count=1, flags=re.S)
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    hpf = re.sub(r'(<opf:meta name="ModifiedDate" content="text">)[^<]*', lambda m: m.group(1) + stamp, hpf, count=1)
    new["Contents/content.hpf"] = hpf.encode("utf-8")
    prv = [title] + [clean(b[2]) for b in brief.summary if b[0] == "line"]
    new["Preview/PrvText.txt"] = ("\n".join(prv)[:2000]).encode("utf-8")
    out.parent.mkdir(parents=True, exist_ok=True)
    now = datetime.datetime.now().timetuple()[:6]
    with zipfile.ZipFile(out, "w") as zo:
        for info in infos:
            zi = zipfile.ZipInfo(info.filename, date_time=now)
            zi.compress_type = info.compress_type
            zo.writestr(zi, new.get(info.filename, files[info.filename]))
    with zipfile.ZipFile(out) as chk:
        assert chk.testzip() is None and chk.infolist()[0].filename == "mimetype"
    print(f"[hwpx] {out} ({out.stat().st_size:,} bytes) — 브리프 {len(brief.sections)}절, 동향워치 "
          f"{sum(len(e) for _, e in groups)}건, 참고문헌 {len(refs)}건")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--brief", required=True)
    ap.add_argument("--watch", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--template", default=str(TEMPLATE))
    today = datetime.date.today()
    ap.add_argument("--date", default=f"’{today:%y}.{today.month}.{today.day}.")
    ap.add_argument("--month", default=f"{today.year}년 {today.month}월")
    a = ap.parse_args(argv)
    build(pathlib.Path(a.template), pathlib.Path(a.brief), [pathlib.Path(w) for w in a.watch],
          pathlib.Path(a.out), a.date, a.month)


if __name__ == "__main__":
    main()
