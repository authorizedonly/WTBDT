#!/usr/bin/env python3
"""End-to-end build, test and PDF render-QA pipeline."""

from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import pymupdf
from PIL import Image, ImageDraw, ImageOps, ImageStat

from src.data_exporter import export_all_datasets_and_tables
from src.report_builder import build_all_reports
from src.visualization import generate_all_charts


ROOT = Path(__file__).resolve().parent


def _body_spans(page) -> list[dict]:
    """Return content spans, excluding repeated page furniture by position and prefix."""
    body = []
    h = page.rect.height
    furniture_prefixes = (
        "QUANTITATIVE MARKET RESEARCH", "FORENSIC INVESTIGATION", "EXECUTIVE SUMMARY",
        "Educational research only", "PAGE ",
    )
    for block in page.get_text("dict").get("blocks", []):
        if block.get("type") != 0:
            continue
        for line in block.get("lines", []):
            for span in line.get("spans", []):
                text = span.get("text", "")
                x0, y0, x1, y1 = span.get("bbox", (0, 0, 0, 0))
                if not text.strip():
                    continue
                if y1 < 42 or y0 > h - 37 or text.startswith(furniture_prefixes):
                    continue
                body.append(span)
    return body


def _page_geometry_issues(page) -> list[str]:
    """Detect out-of-page, out-of-margin, furniture-collision and image-placement defects."""
    issues: list[str] = []
    rect = page.rect
    for span in _body_spans(page):
        x0, y0, x1, y1 = span.get("bbox", (0, 0, 0, 0))
        text = span.get("text", "")
        if x0 < -1.0 or y0 < -1.0 or x1 > rect.width + 1.0 or y1 > rect.height + 1.0:
            issues.append(f"text_outside_page:{text[:45]!r}:{(x0, y0, x1, y1)}")
        if x0 < 30 or x1 > rect.width - 30:
            issues.append(f"text_inside_outer_30pt_guard:{text[:45]!r}")
        if y0 < 42 or y1 > rect.height - 37:
            issues.append(f"text_furniture_collision:{text[:45]!r}")
    for image in page.get_images(full=True):
        for box in page.get_image_rects(image[0]):
            if box.x0 < 29 or box.x1 > rect.width - 29 or box.y0 < 40 or box.y1 > rect.height - 34:
                issues.append(f"image_near_or_outside_safe_area:{tuple(round(v, 1) for v in box)}")
    body_chars = sum(len(s.get("text", "")) for s in _body_spans(page))
    if page.number > 0 and body_chars < 20 and not page.get_images(full=True):
        issues.append("blank_body_without_visual_content")
    if page.number > 0 and body_chars < 160 and len(_body_spans(page)) <= 3 and not page.get_images(full=True):
        issues.append(f"orphan_or_near_empty_body:{body_chars}_chars")
    return issues


def render_pdf_qa(
    report_paths: dict[str, Path],
    qa_root: Path = ROOT / "outputs" / "qa_pages",
    dpi: int = 110,
) -> dict:
    """Render every PDF page, save per-page PNGs and run automated QA checks."""
    qa_root.mkdir(parents=True, exist_ok=True)
    results: dict[str, dict] = {}
    all_issues: list[dict] = []

    for key in ("full_pdf", "exec_pdf"):
        pdf_path = report_paths[key]
        label = "full" if key == "full_pdf" else "executive"
        out_dir = qa_root / label
        if out_dir.exists():
            shutil.rmtree(out_dir)
        out_dir.mkdir(parents=True)
        doc = pymupdf.open(pdf_path)
        pages = []
        page_images = []
        for i, page in enumerate(doc):
            pix = page.get_pixmap(matrix=pymupdf.Matrix(dpi / 72, dpi / 72), alpha=False)
            filename = out_dir / f"page_{i + 1:03d}.png"
            pix.save(filename)
            with Image.open(filename) as im:
                gray = im.convert("L")
                stat = ImageStat.Stat(gray)
                pixel_std = float(stat.stddev[0])
                # Thumbnail for contact-sheet review.
                thumb = im.convert("RGB")
                thumb.thumbnail((420, 300))
                page_images.append((i + 1, thumb.copy()))
                # Blank = no extracted text, no meaningful image variance, no embedded raster image.
                if pixel_std < 1.0:
                    all_issues.append({"pdf": key, "page": i + 1, "issue": "blank_or_constant_page"})
            issues = _page_geometry_issues(page)
            for issue in issues:
                all_issues.append({"pdf": key, "page": i + 1, "issue": issue})
            text = page.get_text("text")
            pages.append({
                "page": i + 1,
                "width_pt": round(page.rect.width, 2),
                "height_pt": round(page.rect.height, 2),
                "orientation": "landscape" if page.rect.width > page.rect.height else "portrait",
                "words": len(page.get_text("words")),
                "chars": len(text),
                "embedded_images": len(page.get_images(full=True)),
                "body_chars_excluding_furniture": sum(len(x.get("text", "")) for x in _body_spans(page)),
                "pixel_stddev": round(pixel_std, 3),
                "geometry_issues": issues,
                "render": str(filename.relative_to(ROOT)),
            })
        # Contact sheets preserve a compact visual index in addition to every full-page render.
        sheets = []
        for batch_idx in range(0, len(page_images), 12):
            batch = page_images[batch_idx:batch_idx + 12]
            cell_w, cell_h = 440, 330
            sheet = Image.new("RGB", (cell_w * 3, cell_h * 4), "#D9DEE5")
            draw = ImageDraw.Draw(sheet)
            for j, (page_num, thumb) in enumerate(batch):
                x = (j % 3) * cell_w + 10
                y = (j // 3) * cell_h + 20
                sheet.paste(thumb, (x, y))
                draw.text((x, y - 15), f"{label} / page {page_num}", fill="#0F1D33")
            sheet_name = out_dir / f"contact_sheet_{batch_idx // 12 + 1:02d}.png"
            sheet.save(sheet_name, optimize=True)
            sheets.append(str(sheet_name.relative_to(ROOT)))
        results[key] = {
            "pdf": str(pdf_path.relative_to(ROOT)),
            "pages": len(doc),
            "portrait_pages": sum(p["orientation"] == "portrait" for p in pages),
            "landscape_pages": sum(p["orientation"] == "landscape" for p in pages),
            "rendered_pngs": len(pages),
            "contact_sheets": sheets,
            "page_details": pages,
        }
        doc.close()

    report = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "dpi": dpi,
        "results": results,
        "issues": all_issues,
        "status": "PASS" if not all_issues else "REVIEW",
        "checks": [
            "Every PDF page rendered to PNG",
            "Blank/constant-pixel page detection",
            "Text-span geometry checked against visible page rectangle",
            "Portrait/landscape page inventory",
            "Contact sheets generated for compact visual review",
        ],
    }
    (qa_root / "qa_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    lines = [
        "# PDF Render Quality Assurance", "",
        f"Status: **{report['status']}**  ",
        f"Generated: {report['generated_at_utc']}  ",
        f"Render resolution: {dpi} DPI", "",
        "| PDF | Pages | Rendered PNGs | Portrait | Landscape | Issues |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for key, res in results.items():
        issue_count = sum(1 for x in all_issues if x["pdf"] == key)
        lines.append(f"| {res['pdf']} | {res['pages']} | {res['rendered_pngs']} | {res['portrait_pages']} | {res['landscape_pages']} | {issue_count} |")
    lines += ["", "## Checks", ""] + [f"- {x}" for x in report["checks"]]
    if all_issues:
        lines += ["", "## Issues", ""] + [f"- {x['pdf']} page {x['page']}: {x['issue']}" for x in all_issues]
    lines += ["", "Every page is stored as an individual PNG under `full/` or `executive/`; contact sheets provide a compact index.", ""]
    (qa_root / "qa_summary.md").write_text("\n".join(lines), encoding="utf-8")
    return report


def _inventory() -> list[dict]:
    paths = []
    for directory in ("data", "outputs/charts", "outputs/tables", "outputs/reports"):
        paths.extend(p for p in (ROOT / directory).glob("*") if p.is_file())
    return [{"path": str(p.relative_to(ROOT)), "bytes": p.stat().st_size} for p in sorted(paths)]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Build and validate the Bitcoin crash forensic investigation")
    parser.add_argument("--skip-tests", action="store_true", help="Skip pytest")
    parser.add_argument("--skip-qa", action="store_true", help="Skip PDF rendering and geometric QA")
    parser.add_argument("--reports-only", action="store_true", help="Use existing charts and datasets")
    args = parser.parse_args(argv)

    regenerate = not args.reports_only
    if regenerate:
        print("[1/5] Generating 12 institutional charts ...", flush=True)
        generate_all_charts(ROOT / "outputs" / "charts")
        print("[2/5] Exporting datasets and analytical tables ...", flush=True)
        export_all_datasets_and_tables(ROOT / "data", ROOT / "outputs" / "tables")
    else:
        print("[1-2/5] Reusing existing charts and datasets ...", flush=True)

    print("[3/5] Building full and executive Markdown/PDF reports ...", flush=True)
    paths = build_all_reports(
        reports_dir=ROOT / "outputs" / "reports",
        charts_dir=ROOT / "outputs" / "charts",
        regenerate_charts=False,
        regenerate_data=False,
    )
    for key, path in paths.items():
        print(f"      {key}: {path.name} ({path.stat().st_size:,} bytes)", flush=True)

    if not args.skip_tests:
        print("[4/5] Running pytest ...", flush=True)
        subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=ROOT, check=True)
    else:
        print("[4/5] pytest skipped", flush=True)

    qa = None
    if not args.skip_qa:
        print("[5/5] Rendering every PDF page and checking layout ...", flush=True)
        qa = render_pdf_qa(paths, ROOT / "outputs" / "qa_pages")
        print(f"      QA status: {qa['status']} ({sum(x['pages'] for x in qa['results'].values())} pages; {len(qa['issues'])} issues)", flush=True)
    else:
        print("[5/5] Render QA skipped", flush=True)

    manifest = {
        "project": "Bitcoin Market Crash Forensic Investigation",
        "author": "Quantitative Market Research",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "cutoff_utc": "2026-12-05T04:00:00+00:00",
        "reports": {k: str(v.relative_to(ROOT)) for k, v in paths.items()},
        "qa_status": qa["status"] if qa else "SKIPPED",
        "inventory": _inventory(),
    }
    manifest_path = ROOT / "outputs" / "reports" / "build_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Build manifest: {manifest_path}", flush=True)
    return 1 if qa and qa["issues"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
