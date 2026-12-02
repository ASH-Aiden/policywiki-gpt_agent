# -*- coding: utf-8 -*-
"""KIAT HWPX 생성기 보강판: 동향워치 2건·페이지당 2건을 강제한다."""
from __future__ import annotations

import re
import build_kiat_hwpx as base


def _page_break(paragraph: str, enabled: bool) -> str:
    return re.sub(
        r'^(<hp:p\b[^>]*?pageBreak=")\d("[^>]*>)',
        lambda m: m.group(1) + ("1" if enabled else "0") + m.group(2),
        paragraph,
        count=1,
    )


def _normalized_groups(groups: list) -> list:
    industry = []
    policy = []
    for name, entries in groups:
        if name in ("산업기술동향", "산업·기술동향"):
            industry.extend(entries)
        elif name == "정책동향":
            policy.extend(entries)
        else:
            raise SystemExit(f"허용되지 않은 동향워치 그룹: {name}")

    if len(industry) + len(policy) != 2:
        raise SystemExit(
            f"동향워치는 총 2건이어야 함: 산업·기술동향 {len(industry)}건 + 정책동향 {len(policy)}건"
        )
    return [(label, entries) for label, entries in
            (("산업·기술동향", industry), ("정책동향", policy)) if entries]


def build_watch_two_per_page(x: str, groups: list, refs: list) -> str:
    groups = _normalized_groups(groups)
    spans = base.split_top(x)
    head, tail = x[:spans[0][0]], x[spans[-1][1]:]
    paragraphs = [x[a:b] for a, b in spans]
    first = paragraphs[0]

    label_rx = (
        r'(<hp:p [^>]*paraPrIDRef="6" styleIDRef="24"[^>]*>'
        r'<hp:run charPrIDRef="1"><hp:t>)[^<]*(</hp:t>.*?)'
        r'<hp:linesegarray>.*?</hp:linesegarray>'
    )
    first, count = re.subn(
        label_rx,
        lambda m: m.group(1) + groups[0][0] + m.group(2) + base.LSA,
        first,
        count=1,
        flags=re.S,
    )
    if count != 1:
        raise SystemExit("동향워치 첫 그룹 라벨을 찾지 못함")

    group_proto = next(
        p for p in paragraphs[1:]
        if 'rowCnt="1"' in p and base.text_of(p).strip() in ("정책동향", "산업·기술동향")
    )
    heading_proto = next(p for p in paragraphs if "<hp:container" in p)
    ref_head = next(p for p in paragraphs if base.text_of(p).strip() == "참고문헌")

    out = [head, first]
    global_index = 0
    for group_index, (group_name, entries) in enumerate(groups):
        if group_index:
            # 산업동향 건수가 짝수면 정책동향은 새 페이지에서 시작한다.
            # 홀수면 같은 페이지의 아래 반쪽에서 정책동향 첫 항목을 시작한다.
            start_new_page = global_index % 2 == 0
            label = re.sub(
                label_rx,
                lambda m: m.group(1) + group_name + m.group(2) + base.LSA,
                group_proto,
                count=1,
                flags=re.S,
            )
            out.append(_page_break(base.fresh_ids(label), start_new_page))

        for local_index, (title, tag, blocks) in enumerate(entries):
            # 첫 항목 이후 매 두 번째 항목 묶음의 시작에서 새 페이지.
            page_break = global_index > 0 and global_index % 2 == 0 and not (group_index and local_index == 0)
            out.append(
                base.make_heading(
                    heading_proto,
                    f"{global_index + 1:02d}",
                    title,
                    tag,
                    pb=page_break,
                )
            )
            out += base.body_paras(blocks, base.BODY)
            global_index += 1

    out.append(ref_head)
    out.append(base.empty_para("0", "0", "86"))
    for ref in refs:
        out.append(base.ref_para(ref))
    out += [base.empty_para(base.REF[0], base.REF[1], base.REF[2])] * 2
    out.append(tail)
    return "".join(out)


def main(argv=None):
    original = base.build_watch
    try:
        base.build_watch = build_watch_two_per_page
        base.main(argv)
    finally:
        base.build_watch = original


if __name__ == "__main__":
    main()
