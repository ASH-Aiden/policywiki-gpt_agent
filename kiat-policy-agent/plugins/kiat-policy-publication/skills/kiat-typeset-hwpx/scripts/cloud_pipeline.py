#!/usr/bin/env python3
"""Run bundled KIAT HWPX/PDF tools in cloud without package installation.

This validates the document-processing path. It does not verify policy facts or
replace page-by-page visual review. Existing output directories are rejected.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys
import unicodedata
import zipfile
import xml.etree.ElementTree as ET


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def norm(text):
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", text).replace("\u00ad", ""))


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def preflight(typeset_root, render_root, template):
    missing = [m for m in ("lxml", "reportlab", "fontTools", "PIL", "fitz")
               if importlib.util.find_spec(m) is None]
    files = [typeset_root / "scripts" / n for n in (
        "build_kiat_hwpx.py", "build_kiat_hwpx_two_per_page.py",
        "link_references.py", "kiat_typeset.py")]
    files += [render_root / "scripts" / n for n in ("hwpx2pdf.py", "pdf_references.py")]
    missing_files = [str(p) for p in files + [template] if not p.is_file()]
    font_dir = render_root / "assets/fonts"
    font_files = sorted(p for p in font_dir.glob("*")
                        if p.suffix.lower() in (".ttf", ".otf", ".ttc"))
    font_resource_errors = []
    compressed_fonts = {}
    renderer_path = render_root / "scripts/hwpx2pdf.py"
    if renderer_path.is_file():
        try:
            renderer = load_module("kiat_preflight_renderer", renderer_path)
            for archive_name, info in renderer.COMPRESSED_FONT_ASSETS.items():
                archive = font_dir / archive_name
                original = font_dir / info["font_name"]
                if archive.is_file():
                    restored = Path(renderer.restore_bundled_font(archive))
                    font_files = [p for p in font_files if p.name != info["font_name"]]
                    font_files.append(restored)
                    compressed_fonts[archive_name] = {
                        "archive_bytes": archive.stat().st_size,
                        "archive_sha256": digest(archive),
                        "restored_bytes": restored.stat().st_size,
                        "restored_sha256": digest(restored),
                        "cache_path": str(restored),
                    }
                elif not original.is_file():
                    missing_files.append(f"{archive} (or unpacked {original.name})")
        except Exception as exc:
            font_resource_errors.append(f"{type(exc).__name__}: {exc}")
    result = {
        "missing_modules": missing, "missing_files": missing_files,
        "font_file_count": len(font_files),
        "scripts": {p.name: digest(p) for p in files if p.is_file()},
        "fonts": {p.name: digest(p) for p in font_files},
        "compressed_fonts": compressed_fonts,
        "font_resource_errors": font_resource_errors,
        "execution_policy": "USE_EXISTING_DEPENDENCIES_NO_INSTALLATION",
        "package_installation_attempted": False,
    }
    if not missing_files:
        with zipfile.ZipFile(template) as z:
            result["template_crc_error"] = z.testzip()
            result["template_mimetype"] = z.read("mimetype").decode()
            for name in z.namelist():
                if name.endswith(".xml"):
                    ET.fromstring(z.read(name))
        result["template_sha256"] = digest(template)
        result["xml_well_formed"] = True
        result["schema_validation_performed"] = False
    result["ready"] = not (missing or missing_files or font_resource_errors) and bool(font_files) and not result.get("template_crc_error")
    return result


def structure_checks(hwpx):
    with zipfile.ZipFile(hwpx) as z:
        header = ET.fromstring(z.read("Contents/header.xml"))
        props = {p.get("id"): p for p in header.findall(".//{*}charPr")}
        breaks = header.findall(".//{*}breakSetting")
        invalid_breaks = [dict(p.attrib) for p in breaks if
                          p.get("breakLatinWord") != "KEEP_WORD" or
                          p.get("breakNonLatinWord") != "BREAK_WORD"]
        section = ET.fromstring(z.read("Contents/section1.xml"))
        summary = next((t for t in section.iterfind(".//{*}tbl") if
                        any(x.text == "요약문" for x in t.iterfind(".//{*}t"))), None)
        if summary is None:
            raise ValueError("Summary table not found")
        groups = chars = 0
        unbolded = []
        for p in summary.iterfind(".//{*}p"):
            depth = 0
            for run in p.findall("{*}run"):
                prop = props[run.get("charPrIDRef", "0")]
                bold = prop.find("{*}bold") is not None
                for t in run.findall("{*}t"):
                    for c in "".join(t.itertext()):
                        if c in "(（":
                            depth += 1
                            groups += 1
                        if depth:
                            chars += 1
                            if not bold:
                                unbolded.append(c)
                        if c in ")）":
                            depth -= 1
                            if depth < 0:
                                raise ValueError("Unbalanced summary parentheses")
            if depth:
                raise ValueError("Unbalanced summary parentheses")
        watch = ET.fromstring(z.read("Contents/section2.xml"))
        watch_numbers = []
        for paragraph in watch.findall("{*}p"):
            if paragraph.find(".//{*}container") is not None:
                content = "".join(t.text or "" for t in paragraph.iterfind(".//{*}t"))
                match = re.match(r"\s*(\d{2})", content)
                if match:
                    watch_numbers.append(match.group(1))
        return {"watch_heading_numbers": watch_numbers,
                "paragraph_style_count": len(breaks),
                "wordbreak_style_errors": invalid_breaks,
                "summary_parentheses_groups": groups,
                "summary_parentheses_characters": chars,
                "summary_parentheses_unbolded_characters": unbolded}


def expected_text(doc, base, styler):
    blocks = list(doc.summary)
    blocks += [b for _, _, values in doc.sections for b in values]
    blocks += [b for _, entries in doc.groups for _, _, values in entries for b in values]
    blocks += [b for _, values in doc.appendix for b in values]
    values = []
    for block in blocks:
        if block[0] == "line":
            values.append(block[2])
        elif block[0] == "table":
            values.extend(cell for row in block[1] for cell in row)
        elif block[0] in ("caption", "source", "tnote"):
            values.append(block[1])
    return [styler.date_style(base.clean(text).replace("**", ""))
            for text in values if text.strip()]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    skill_root = Path(__file__).resolve().parent.parent
    cli.add_argument("--typeset-root", type=Path, default=skill_root,
                     help="Defaults to the skill containing this script")
    cli.add_argument("--render-root", type=Path,
                     help="Defaults to the same self-contained skill")
    cli.add_argument("--template", type=Path)
    cli.add_argument("--brief", type=Path)
    cli.add_argument("--watch", type=Path)
    cli.add_argument("--date")
    cli.add_argument("--month")
    cli.add_argument("--work-dir", type=Path)
    cli.add_argument("--check-only", action="store_true")
    a = cli.parse_args()
    ts = a.typeset_root.resolve()
    rr = (a.render_root or ts).resolve()
    template = (a.template or ts / "assets/KIAT_PolicyBrief_template.hwpx").resolve()
    report = {"preflight": preflight(ts, rr, template), "steps": []}
    if a.check_only:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0 if report["preflight"]["ready"] else 1
    if not all((a.brief, a.watch, a.date, a.month, a.work_dir)):
        cli.error("Generation requires --brief --watch --date --month --work-dir")
    if not report["preflight"]["ready"]:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 1
    work = a.work_dir.resolve()
    work.mkdir(parents=True, exist_ok=False)
    final_report = work / "pipeline_report.json"

    def run(label, script, *args):
        r = subprocess.run([sys.executable, str(script), *map(str, args)],
                           capture_output=True, text=True, timeout=60)
        report["steps"].append({"name": label, "returncode": r.returncode,
                                "stdout": r.stdout, "stderr": r.stderr})
        final_report.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        if r.returncode:
            raise RuntimeError(f"{label} failed, code {r.returncode}; inspect {final_report}")
        return r

    try:
        raw, linked, final = [work / n for n in ("raw.hwpx", "linked.hwpx", "final.hwpx")]
        run("build", ts / "scripts/build_kiat_hwpx_two_per_page.py", "--brief", a.brief.resolve(),
            "--watch", a.watch.resolve(), "--template", template, "--date", a.date,
            "--month", a.month, "--out", raw)
        run("link_hwpx", ts / "scripts/link_references.py", raw, linked)
        styled = run("typeset", ts / "scripts/kiat_typeset.py", linked, final, "--tracking", "0",
                     "--pdf", work / "proof.pdf", "--renderer", rr / "scripts/hwpx2pdf.py",
                     "--font-dir", rr / "assets/fonts")
        report["typeset"] = json.loads(styled.stdout)
        render_report = work / "render_report.json"
        run("render", rr / "scripts/hwpx2pdf.py", final, "-o", work / "rendered.pdf",
            "--font-dir", rr / "assets/fonts", "--no-system-fonts", "--no-pip", "--strict-fonts",
            "--report", render_report, "--png", work / "preview")
        run("link_pdf", rr / "scripts/pdf_references.py", final,
            work / "rendered.pdf", work / "final.pdf")
        rendered = json.loads(render_report.read_text())
        report["render"] = rendered
        report["structure"] = structure_checks(final)

        sys.path.insert(0, str(ts / "scripts"))
        base = load_module("kiat_check_build", ts / "scripts/build_kiat_hwpx.py")
        styler = load_module("kiat_check_style", ts / "scripts/kiat_typeset.py")
        docs = [base.parse_md(p.resolve()) for p in (a.brief, a.watch)]
        expected = [s for d in docs for s in expected_text(d, base, styler)]
        import fitz
        with fitz.open(work / "final.pdf") as pdf:
            texts = [page.get_text() for page in pdf]
            alltext = norm("\n".join(texts))
            missing = [s for s in expected if norm(s) not in alltext]
            headings = [title for _, entries in docs[1].groups for title, _, _ in entries]
            watch_pages = [[i+1 for i, t in enumerate(texts) if "목차" not in t
                            and norm(title) in norm(t)] for title in headings]
            watch_expected = expected_text(docs[1], base, styler)
            watch_block_pages = [[i+1 for i, t in enumerate(texts) if norm(block) in norm(t)]
                                 for block in watch_expected]
            summary_pages = [i+1 for i, t in enumerate(texts)
                             if any(line.strip() == "요약문" for line in t.splitlines())]
            links = sorted({link["uri"] for page in pdf for link in page.get_links() if link.get("uri")})
            # Low text count alone is not a blank page: the template has a back cover image.
            low_text_pages = [{"page": i+1, "text_chars": len(t.strip()),
                               "images": len(pdf[i].get_images())}
                              for i, t in enumerate(texts) if len(t.strip()) < 10]
        png_count = len(list((work / "preview").glob("*.png")))
        structure = report["structure"]
        passed = not (missing or rendered["warnings"] or rendered["font_fallbacks"]
                      or structure["wordbreak_style_errors"]
                      or structure["summary_parentheses_unbolded_characters"])
        passed = passed and structure["watch_heading_numbers"] == ["01", "02"]
        passed = passed and png_count == rendered["pages"]
        passed = passed and len(watch_pages) == 2 and len(watch_pages[0]) == 1 and watch_pages[0] == watch_pages[1]
        passed = passed and bool(watch_pages) and all(p == watch_pages[0] for p in watch_block_pages)
        passed = passed and len(summary_pages) == 1 and report["typeset"]["split_words"] == 0
        report["checks"] = {"checked_body_blocks": len(expected), "missing_body_blocks": missing,
                            "watch_body_pages": watch_pages, "watch_paragraph_pages": watch_block_pages,
                            "summary_pages": summary_pages,
                            "pdf_urls": links, "png_count": png_count,
                            "low_text_pages_for_visual_review": low_text_pages,
                            "machine_checks_passed": passed,
                            "visual_review_required": True,
                            "source_fact_verification_performed": False}
        report["outputs"] = {p.name: {"bytes": p.stat().st_size, "sha256": digest(p)}
                             for p in (final, work / "final.pdf")}
        report["status"] = "MACHINE_CHECKS_PASSED_VISUAL_REVIEW_REQUIRED" if passed else "VALIDATION_FAILED"
    except Exception as e:
        report["status"] = "FAILED"
        report["error"] = f"{type(e).__name__}: {e}"
    final_report.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"status": report["status"], "report": str(final_report)}, ensure_ascii=False))
    return 0 if report["status"] == "MACHINE_CHECKS_PASSED_VISUAL_REVIEW_REQUIRED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
