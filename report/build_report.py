"""Build report/final_report.pdf from report/final_report.md and report/figures/*.svg.

Isolated report-only dependency: PyMuPDF (`fitz`). Does not modify simulator runtime.
Usage:
  python report/make_figures.py
  python report/build_report.py [--render-dir /path/to/tmp_pngs]
"""

import argparse
import html
import io
import os
import re
import sys
from pathlib import Path
from urllib.parse import quote

import fitz  # PyMuPDF

REPORT_DIR = Path(__file__).resolve().parent
REPO_ROOT = REPORT_DIR.parent
MD_PATH = REPORT_DIR / "final_report.md"
PDF_PATH = REPORT_DIR / "final_report.pdf"
GITHUB_BLOB_BASE = "https://github.com/malfunctionn/SSS-10-Honey-patches/blob/main"


def resolve_link_url(href: str) -> str:
    if href.startswith(("http://", "https://")):
        return href
    # Relative path from report/final_report.md -> repo-relative GitHub blob URL
    target = (REPORT_DIR / href).resolve()
    try:
        rel = target.relative_to(REPO_ROOT).as_posix()
    except ValueError:
        return href
    return f"{GITHUB_BLOB_BASE}/{quote(rel, safe='/')}"


def inline_md(text: str) -> str:
    """Convert inline markdown (code, bold, italic, links) to safe HTML."""
    tokens = []

    def stash(html_frag: str) -> str:
        idx = len(tokens)
        tokens.append(html_frag)
        return f"\x00TOK{idx}\x00"

    # Inline code first so contents are never parsed as md
    def repl_code(m):
        code_txt = html.escape(m.group(1))
        # Allow clean wrap inside long paths/tokens
        code_txt = code_txt.replace("/", "/\u200b").replace("_", "_\u200b").replace("::", "::\u200b")
        return stash(f"<code>{code_txt}</code>")

    s = re.sub(r"`([^`]+)`", repl_code, text)

    # Links [label](href)
    def repl_link(m):
        lbl = inline_md(m.group(1))
        url = resolve_link_url(m.group(2))
        return stash(f'<a href="{html.escape(url, quote=True)}">{lbl}</a>')

    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", repl_link, s)

    # Escape remaining HTML
    s = html.escape(s)

    # Bold **...**
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    # Italic *...*
    s = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", s)

    # Restore tokens
    for idx, frag in enumerate(tokens):
        s = s.replace(f"\x00TOK{idx}\x00", frag)
    return s


def pick_col_widths(headers: list) -> list:
    n = len(headers)
    h0 = headers[0].strip()
    if n == 6 and h0 == "단계":
        return ["11%", "13.5%", "8.5%", "13%", "16%", "38%"]
    if n == 4 and h0 == "모듈":
        return ["18%", "7%", "53%", "22%"]
    if n == 4 and h0 == "원논문 요소":
        return ["20%", "26%", "25%", "29%"]
    if n == 4 and h0 == "영역":
        return ["15%", "25%", "27%", "33%"]
    if n == 4 and h0 == "검증 항목":
        return ["27%", "19%", "19%", "35%"]
    if n == 5 and h0 == "번호":
        return ["10.5%", "21.5%", "19%", "15.5%", "33.5%"]
    if n == 4 and h0 == "ID":
        return ["6%", "31%", "17%", "46%"]
    if n == 6 and h0.startswith("입력 시나리오"):
        return ["22%", "13%", "16%", "16%", "16%", "17%"]
    if n == 5 and h0 == "조건":
        return ["14%", "16%", "28%", "28%", "14%"]
    if n == 8 and h0.startswith("OS"):
        return ["17%", "15%", "11%", "11%", "11%", "14.5%", "12.5%", "8%"]
    if n == 4 and h0 == "구분":
        return ["15%", "28%", "22%", "35%"]
    return [f"{100 // n}%" for _ in range(n)]


def parse_md_to_html(md_text: str) -> str:
    lines = md_text.splitlines()
    out = []
    i = 0
    in_meta = False
    meta_items = []

    def flush_meta():
        nonlocal in_meta, meta_items
        if meta_items:
            rows = "".join(f"<p class='meta-line'>{inline_md(x)}</p>" for x in meta_items)
            out.append(f"<div class='meta-box'>{rows}</div>")
            meta_items = []
        in_meta = False

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            if in_meta and meta_items:
                flush_meta()
            i += 1
            continue

        if stripped == "---":
            if in_meta:
                flush_meta()
            i += 1
            continue

        # H1
        if stripped.startswith("# "):
            out.append("<div class='kicker'>충남대학교 소프트웨어및시스템보안 · 논문 구현 프로젝트 최종보고서</div>")
            out.append(f"<h1>{inline_md(stripped[2:].strip())}</h1>")
            in_meta = True
            i += 1
            continue

        # Metadata bullets immediately under H1
        if in_meta and stripped.startswith("- "):
            meta_items.append(stripped[2:].strip())
            i += 1
            continue
        elif in_meta:
            flush_meta()

        # H2
        if stripped.startswith("## "):
            h2_title = stripped[3:].strip()
            cls_attr = " class='page-start'" if h2_title.startswith(("2. ", "3. ", "4. ", "5. ")) else ""
            out.append(f"<h2{cls_attr}>{inline_md(h2_title)}</h2>")
            i += 1
            continue

        # H3
        if stripped.startswith("### "):
            h3_title = stripped[4:].strip()
            cls_attr = " class='page-start'" if h3_title.startswith(("4.2 ", "4.3 ", "4.4 ")) else ""
            out.append(f"<h3{cls_attr}>{inline_md(h3_title)}</h3>")
            i += 1
            continue

        # Image block ![alt](src) optionally followed by *caption*
        img_m = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", stripped)
        if img_m:
            alt = html.escape(img_m.group(1))
            src = img_m.group(2).strip()
            cap_html = ""
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j < len(lines) and lines[j].strip().startswith("*") and lines[j].strip().endswith("*"):
                cap_txt = lines[j].strip()[1:-1]
                cap_html = f"<p class='fig-cap'>{inline_md(cap_txt)}</p>"
                i = j + 1
            else:
                i += 1
            out.append(
                f"<div class='fig-box'>"
                f"<img src='{html.escape(src)}' alt='{alt}' style='width:100%'/>"
                f"{cap_html}"
                f"</div>"
            )
            continue

        # Table caption paragraph (**표 N...**) optionally paired with following table
        if stripped.startswith("**표 "):
            cap_html = f"<p class='tbl-cap'>{inline_md(stripped)}</p>"
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            if (
                j < len(lines)
                and lines[j].strip().startswith("|")
                and j + 1 < len(lines)
                and re.match(r"^\|[\s:\-|]+\|$", lines[j + 1].strip())
            ):
                hdr_cells = [c.strip() for c in lines[j].strip().strip("|").split("|")]
                align_raw = [c.strip() for c in lines[j + 1].strip().strip("|").split("|")]
                aligns = []
                for a in align_raw:
                    if a.endswith(":") and not a.startswith(":"):
                        aligns.append("right")
                    elif a.startswith(":") and a.endswith(":"):
                        aligns.append("center")
                    else:
                        aligns.append("left")
                widths = pick_col_widths(hdr_cells)
                tbl_cls = "tbl-dense" if len(hdr_cells) >= 6 or hdr_cells[0] == "ID" else "tbl-std"
                t_rows = []
                th_html = "".join(
                    f"<th style='width:{widths[idx]};text-align:{aligns[idx]}"
                    f"{';white-space:nowrap' if len(c) <= 8 else ''}'>{inline_md(c)}</th>"
                    for idx, c in enumerate(hdr_cells)
                )
                t_rows.append(f"<tr>{th_html}</tr>")
                k = j + 2
                row_count = 0
                while k < len(lines) and lines[k].strip().startswith("|"):
                    cells = [c.strip() for c in lines[k].strip().strip("|").split("|")]
                    td_html = "".join(
                        f"<td style='width:{widths[idx] if idx < len(widths) else 'auto'};"
                        f"text-align:{aligns[idx] if idx < len(aligns) else 'left'}'>{inline_md(c)}</td>"
                        for idx, c in enumerate(cells)
                    )
                    t_rows.append(f"<tr>{td_html}</tr>")
                    k += 1
                    row_count += 1
                tbl_html = f"<table class='{tbl_cls}'>" + "".join(t_rows) + "</table>"
                out.append(cap_html + tbl_html)
                i = k
                continue
            out.append(cap_html)
            i += 1
            continue

        # Markdown Table
        if stripped.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s:\-|]+\|$", lines[i + 1].strip()):
            hdr_cells = [c.strip() for c in stripped.strip("|").split("|")]
            align_raw = [c.strip() for c in lines[i + 1].strip().strip("|").split("|")]
            aligns = []
            for a in align_raw:
                if a.endswith(":") and not a.startswith(":"):
                    aligns.append("right")
                elif a.startswith(":") and a.endswith(":"):
                    aligns.append("center")
                else:
                    aligns.append("left")
            widths = pick_col_widths(hdr_cells)
            tbl_cls = "tbl-dense" if len(hdr_cells) >= 6 or hdr_cells[0] == "ID" else "tbl-std"
            t_rows = []
            th_html = "".join(
                f"<th style='width:{widths[idx]};text-align:{aligns[idx]}'>{inline_md(c)}</th>"
                for idx, c in enumerate(hdr_cells)
            )
            t_rows.append(f"<tr>{th_html}</tr>")
            i += 2
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                td_html = "".join(
                    f"<td style='width:{widths[idx] if idx < len(widths) else 'auto'};"
                    f"text-align:{aligns[idx] if idx < len(aligns) else 'left'}'>{inline_md(c)}</td>"
                    for idx, c in enumerate(cells)
                )
                t_rows.append(f"<tr>{td_html}</tr>")
                i += 1
            out.append(f"<table class='{tbl_cls}'>" + "".join(t_rows) + "</table>")
            continue

        # Ordered list
        if re.match(r"^\d+\.\s+", stripped):
            items = []
            while i < len(lines) and re.match(r"^\d+\.\s+", lines[i].strip()):
                item_txt = re.sub(r"^\d+\.\s+", "", lines[i].strip())
                items.append(f"<li>{inline_md(item_txt)}</li>")
                i += 1
            out.append("<ol>" + "".join(items) + "</ol>")
            continue

        # Unordered list
        if stripped.startswith("- "):
            items = []
            while i < len(lines) and lines[i].strip().startswith("- "):
                items.append(f"<li>{inline_md(lines[i].strip()[2:])}</li>")
                i += 1
            out.append("<ul>" + "".join(items) + "</ul>")
            continue

        # Paragraph (join consecutive non-special lines)
        para_lines = [stripped]
        i += 1
        while i < len(lines):
            nxt = lines[i].strip()
            if (
                not nxt
                or nxt == "---"
                or nxt.startswith(("#", "|", "- ", "![", "**표 "))
                or re.match(r"^\d+\.\s+", nxt)
            ):
                break
            para_lines.append(nxt)
            i += 1
        out.append(f"<p>{inline_md(' '.join(para_lines))}</p>")

    return "<html><body>" + "\n".join(out) + "</body></html>"


def find_fonts():
    """Locate Korean regular/bold and monospace fonts for embedding."""
    win_fonts = Path(r"C:\Windows\Fonts")
    if win_fonts.exists() and (win_fonts / "malgun.ttf").exists():
        return win_fonts, "malgun.ttf", "malgunbd.ttf", "consola.ttf"

    # Fallbacks for macOS / Linux
    candidates = [
        (Path("/System/Library/Fonts"), "AppleSDGothicNeo.ttc", "AppleSDGothicNeo.ttc", "Menlo.ttc"),
        (Path("/usr/share/fonts/truetype/nanum"), "NanumGothic.ttf", "NanumGothicBold.ttf", "NanumGothicCoding.ttf"),
        (Path("/usr/share/fonts/opentype/noto"), "NotoSansCJK-Regular.ttc", "NotoSansCJK-Bold.ttc", "NotoSansMonoCJKkr-Regular.otf"),
    ]
    for d, reg, bld, mono in candidates:
        if (d / reg).exists():
            return d, reg, bld if (d / bld).exists() else reg, mono if (d / mono).exists() else reg
    raise RuntimeError("No supported Korean TrueType/OpenType font found on this system.")


def build_pdf(render_dir: str = ""):
    md_text = MD_PATH.read_text(encoding="utf-8")
    body_html = parse_md_to_html(md_text)

    font_dir, font_reg, font_bld, font_mono = find_fonts()
    arch = fitz.Archive(str(font_dir))
    arch.add(str(REPORT_DIR))

    css = f"""
@font-face {{ font-family: "ReportKR"; src: url("{font_reg}"); font-weight: normal; font-style: normal; }}
@font-face {{ font-family: "ReportKR"; src: url("{font_bld}"); font-weight: bold; font-style: normal; }}
@font-face {{ font-family: "ReportMono"; src: url("{font_mono}"); font-weight: normal; font-style: normal; }}

body {{
  font-family: "ReportKR", sans-serif;
  font-size: 8.55pt;
  line-height: 1.43;
  color: #111827;
}}
.kicker {{
  font-size: 8.0pt;
  color: #475569;
  margin-bottom: 1.5pt;
}}
h1 {{
  font-size: 15.6pt;
  font-weight: bold;
  color: #0f172a;
  margin-top: 0;
  margin-bottom: 6pt;
  padding-bottom: 4pt;
  border-bottom: 1.5pt solid #0f172a;
}}
h2 {{
  font-size: 10.8pt;
  font-weight: bold;
  color: #0f172a;
  margin-top: 10pt;
  margin-bottom: 3.5pt;
  padding-bottom: 1.5pt;
  border-bottom: 0.7pt solid #cbd5e1;
  page-break-after: avoid;
}}
h3 {{
  font-size: 9.3pt;
  font-weight: bold;
  color: #1e293b;
  margin-top: 7.5pt;
  margin-bottom: 2.5pt;
  page-break-after: avoid;
}}
.meta-box {{
  border: 0.7pt solid #cbd5e1;
  border-left: 2.5pt solid #1e293b;
  padding: 5pt 8pt;
  margin-bottom: 7pt;
}}
.meta-line {{
  font-size: 7.9pt;
  line-height: 1.35;
  margin-top: 1pt;
  margin-bottom: 1pt;
  color: #1e293b;
}}
p {{
  margin-top: 2pt;
  margin-bottom: 4pt;
}}
ol, ul {{
  margin-top: 2pt;
  margin-bottom: 4.5pt;
  padding-left: 14pt;
}}
li {{
  margin-top: 1pt;
  margin-bottom: 1.8pt;
}}
code {{
  font-family: "ReportMono", monospace;
  font-size: 7.6pt;
  color: #1e3a5f;
}}
a {{
  color: #1d4ed8;
  text-decoration: none;
}}
.page-start {{
  page-break-before: always;
  margin-top: 2pt;
}}
p.tbl-cap {{
  font-size: 7.9pt;
  color: #1e293b;
  margin-top: 6pt;
  margin-bottom: 2pt;
}}
table {{
  width: 100%;
  border-collapse: collapse;
  margin-top: 1.5pt;
  margin-bottom: 5.5pt;
  line-height: 1.28;
}}
table.tbl-std {{
  font-size: 7.45pt;
}}
table.tbl-dense {{
  font-size: 6.9pt;
  line-height: 1.24;
}}
th, td {{
  border: 0.5pt solid #cbd5e1;
  padding: 2.1pt 3.0pt;
  vertical-align: top;
}}
table.tbl-dense th, table.tbl-dense td {{
  padding: 1.7pt 2.8pt;
}}
th {{
  border-top: 1.2pt solid #0f172a;
  border-bottom: 1.0pt solid #334155;
  font-weight: bold;
  color: #0f172a;
}}
.fig-box {{
  margin-top: 4.5pt;
  margin-bottom: 5.5pt;
  page-break-inside: avoid;
}}
p.fig-cap {{
  font-size: 7.5pt;
  line-height: 1.35;
  color: #334155;
  margin-top: 2pt;
  margin-bottom: 1pt;
}}
"""

    mediabox = fitz.paper_rect("a4")
    where = mediabox + (36, 38, -36, -36)

    buf = io.BytesIO()
    writer = fitz.DocumentWriter(buf)
    story = fitz.Story(html=body_html, user_css=css, archive=arch)

    links_to_add = []
    more = 1
    pno = 0
    while more:
        device = writer.begin_page(mediabox)
        more, _ = story.place(where)

        def recorder(elpos):
            href = getattr(elpos, "href", None)
            if href:
                links_to_add.append((pno, fitz.Rect(elpos.rect), href))

        story.element_positions(recorder)
        story.draw(device)
        writer.end_page()
        pno += 1
    writer.close()

    doc = fitz.open(stream=buf.getvalue(), filetype="pdf")
    total_pages = len(doc)

    # Insert clickable hyperlinks
    for page_idx, rect, uri in links_to_add:
        doc[page_idx].insert_link({
            "kind": fitz.LINK_URI,
            "from": rect,
            "uri": uri,
        })

    # Add subtle header (pages 2..N) and page number footer (all pages)
    kr_font_file = str(font_dir / font_reg)
    for idx in range(total_pages):
        page = doc[idx]
        if idx > 0:
            page.insert_text(
                fitz.Point(38, 26),
                "SSS 10조 Honey-patches 최종보고서",
                fontsize=7.5,
                fontname="krhdr",
                fontfile=kr_font_file,
                color=(0.39, 0.45, 0.55),
            )
            page.draw_line(
                fitz.Point(38, 30),
                fitz.Point(mediabox.width - 38, 30),
                color=(0.82, 0.85, 0.89),
                width=0.5,
            )
        footer_text = f"{idx + 1} / {total_pages}"
        page.insert_text(
            fitz.Point(mediabox.width / 2 - 12, mediabox.height - 20),
            footer_text,
            fontsize=7.8,
            fontname="helv",
            color=(0.39, 0.45, 0.55),
        )

    # Set clean, privacy-safe PDF metadata (no local paths or usernames)
    doc.set_metadata({
        "title": "SSS 10조 Honey-patches 최종보고서",
        "author": "SSS Team 10",
        "subject": "From Patches to Honey-Patches (ACM CCS 2014) Simulator Final Report",
        "keywords": "honey-patches, security, simulator, SSS, ACM CCS 2014",
        "creator": "report/build_report.py (PyMuPDF)",
        "producer": "PyMuPDF",
    })

    # Subset embedded fonts so Korean glyphs remain crisp with compact PDF size
    doc.subset_fonts()

    doc.save(str(PDF_PATH), garbage=4, deflate=True)

    # Diagnostics
    fonts = set()
    extracted_chars = 0
    for page in doc:
        for f in page.get_fonts():
            fonts.add(f[3])
        extracted_chars += len(page.get_text())

    if render_dir:
        out_dir = Path(render_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        for old in out_dir.glob("page_*.png"):
            old.unlink()
        for idx, page in enumerate(doc):
            pix = page.get_pixmap(dpi=150)
            pix.save(str(out_dir / f"page_{idx + 1:02d}.png"))

    doc.close()

    print(f"Built: {PDF_PATH.name}")
    print(f"Pages: {total_pages}, Size: {PDF_PATH.stat().st_size} bytes, Links: {len(links_to_add)}")
    print(f"Embedded fonts: {sorted(fonts)}")
    print(f"Extracted text chars: {extracted_chars}")


def main():
    parser = argparse.ArgumentParser(description="Build report/final_report.pdf from Markdown and SVG.")
    parser.add_argument("--render-dir", default="", help="Optional directory outside repo to dump page PNGs.")
    args = parser.parse_args()
    build_pdf(args.render_dir)


if __name__ == "__main__":
    main()
