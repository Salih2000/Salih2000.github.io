#!/usr/bin/env python3
"""Build ATS-friendly CV PDFs from the site's JSON Resume files.

One source per language (assets/json/resume_<lang>.json) gives two files per language:

    assets/pdf/<lang>/resume.pdf         the full CV
    assets/pdf/<lang>/resume-short.pdf   the one-page CV

"ATS-friendly" here means one column, real text (no images, icons or tables), standard
section headings, one date format and a tagged PDF, so that applicant tracking systems can
read the file in order.

Client projects were all done in the current job, so in both CVs they sit under that job
rather than in a section of their own; only the projects named in meta.personalProjects get a
section ("Personal Projects"), and only in the full CV.

The one-page CV uses meta.short in the JSON file (its own summary and the list of projects
to show) and the "short" sentence of each of those projects.

Requires:  pip install playwright pypdf  &&  playwright install chromium

Usage:
    python bin/build_cv_pdf.py                                   # both languages, both variants
    python bin/build_cv_pdf.py --lang tr-tur --variant short
    python bin/build_cv_pdf.py --phone "+90 5xx xxx xxxx" --out-dir ../cv-private
        # a private copy with a phone number; the public files never carry one. Group the digits
        # 3-3-4 after the country code: simple resume parsers miss "+90 5xx xxx xx xx", and
        # store wrong digits when the number has no spaces at all.
"""

from __future__ import annotations

import argparse
import html
import io
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

LABELS = {
    "en-us": {
        "html_lang": "en",
        "cv": "CV",
        "summary": "Summary",
        "skills": "Skills",
        "experience": "Experience",
        "projects": "Projects",
        "personal_projects": "Personal Projects",
        "education": "Education",
        "certificates": "Certifications",
        "languages": "Languages",
        "present": "Present",
        "technologies": "Technologies",
        "country": "Türkiye",
    },
    "tr-tur": {
        "html_lang": "tr",
        "cv": "Özgeçmiş",
        "summary": "Özet",
        "skills": "Yetkinlikler",
        "experience": "Deneyim",
        "projects": "Projeler",
        "personal_projects": "Kişisel Projeler",
        "education": "Eğitim",
        "certificates": "Sertifikalar",
        "languages": "Diller",
        "present": "Devam ediyor",
        "technologies": "Teknolojiler",
        "country": "Türkiye",
    },
}

CSS = """
@page { size: A4; margin: %(margin)s; }
* { box-sizing: border-box; }
html { font-size: %(base)spt; }
body { font-family: Arial, Helvetica, sans-serif; line-height: %(leading)s; color: #111; margin: 0; }
h1 { font-size: 1.95rem; line-height: 1.15; margin: 0 0 0.15rem; }
.headline { font-size: 1.12rem; font-weight: bold; margin: 0 0 0.25rem; }
.contact { font-size: 0.94rem; margin: 0; }
h2 { font-size: 1.12rem; margin: %(h2_top)srem 0 0.35rem; padding-bottom: 0.15rem; border-bottom: 0.8pt solid #444; }
/* English section headings in capitals: English resume parsers find a section by a bold, all-capitals line of its
   own. Not in Turkish: there the capitals bring dotted İ (DENEYİM, EĞİTİM), which many programs lower-case wrongly
   (to i plus a combining dot), so the heading would no longer match. */
html[lang="en"] h2 { text-transform: uppercase; letter-spacing: 0.02em; }
h3 { font-size: 1.02rem; margin: 0.6rem 0 0.05rem; }
/* Page breaks: a heading stays with what follows it, and a bullet or paragraph is never split. */
h2, h3, .meta { break-after: avoid; page-break-after: avoid; }
li, p { break-inside: avoid; page-break-inside: avoid; }
p { margin: 0 0 0.3rem; }
.meta { margin: 0 0 0.2rem; }
/* The bullet is a real character, not a drawn list marker: parsers read only text, and use the bullets to tell
   a title line from its description. The bullet hangs, so wrapped lines line up with the text. */
ul { margin: 0.15rem 0 0.35rem; padding-left: 0.45rem; list-style: none; }
li { margin: 0 0 0.12rem; padding-left: 0.9rem; text-indent: -0.9rem; }
.dot { display: inline-block; width: 0.9rem; text-indent: 0; }
/* Full CV: a client project is a bullet of the current job, with its own bullets indented under it. The project
   may run on to the next page (otherwise a long one leaves a gap at the foot of the page), but its title line
   stays with its first bullet. */
li ul { margin: 0.08rem 0 0.2rem; padding-left: 0.9rem; }
li.project { margin-top: 0.35rem; break-inside: auto; page-break-inside: auto; }
/* A project of four bullets or fewer is not split: its last bullets would sit alone at the top of a page. */
li.project.keep { break-inside: avoid; page-break-inside: avoid; }
.project-title { break-after: avoid; page-break-after: avoid; }
a { color: inherit; text-decoration: none; }
/* A hyphenated word ("mobile-friendly") never breaks at its hyphen; see keep_hyphens(). */
.nobr { white-space: nowrap; }
"""

# "base" is the starting type size in points. When the result has more pages than "max_pages",
# the type shrinks in steps of 0.2 pt down to "min_base".
VARIANTS = {
    "long": {"file": "resume.pdf", "base": 10.2, "min_base": 9.2, "max_pages": 3, "leading": 1.36, "margin": "14mm 15mm", "h2_top": 0.95},
    "short": {"file": "resume-short.pdf", "base": 9.4, "min_base": 8.0, "max_pages": 1, "leading": 1.3, "margin": "11mm 13mm", "h2_top": 0.7},
}


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def month(date: str | None) -> str:
    """'2026-08-01' -> '08/2026'."""
    if not date:
        return ""
    parts = date.split("-")
    return f"{parts[1]}/{parts[0]}" if len(parts) >= 2 else parts[0]


def period(entry: dict, labels: dict) -> str:
    start = month(entry.get("startDate"))
    if not start:
        return ""
    end = month(entry.get("endDate")) or labels["present"]
    return f"{start} – {end}"


def item(content_html: str) -> str:
    return f'<li><span class="dot">•</span>{content_html}</li>'


HYPHEN_CORE = re.compile(r"(\w)-(\w)")


def keep_hyphens(text_html: str) -> str:
    """Keeps a hyphenated word ("mobile-friendly") from breaking at its hyphen: when a line ends in "-", some text
    extractors join the two halves ("mobilefriendly") or put U+FFFE in between. Only the letter-hyphen-letter core
    goes in the nowrap span: a span that starts or ends next to a space makes OpenResume glue the neighbouring words
    ("afull-timeoffer")."""
    return HYPHEN_CORE.sub(r'<span class="nobr">\1-\2</span>', text_html)


def bullets(items: list[str]) -> str:
    if not items:
        return ""
    return "<ul>" + "".join(item(keep_hyphens(esc(x))) for x in items) + "</ul>"


def client_projects(projects: list[dict], labels: dict) -> str:
    """Bullets for the current job in the full CV: one per client project (client, title and dates in bold), with
    the project's summary, highlights and technologies as bullets under it. Every line is a bullet, so parsers keep
    all of it in the job's description instead of starting a new job at the project title. The dates are inside the
    bold: when the bold ends just before " (dates)", OpenResume drops the space ("transformation(08/2026")."""
    out = []
    for project in projects:
        dates = period(project, labels)
        title = f"<b>{esc(project['name'])}" + (f" ({esc(dates)})" if dates else "") + "</b>"
        lines = ([project["summary"]] if project.get("summary") else []) + (project.get("highlights") or [])
        if project.get("keywords"):
            lines.append(f"{labels['technologies']}: {', '.join(project['keywords'])}")
        classes = "project keep" if len(lines) <= 4 else "project"
        out.append(f'<li class="{classes}"><div class="project-title"><span class="dot">•</span>{title}</div>{bullets(lines)}</li>')
    return "".join(out)


def bare(url: str) -> str:
    return re.sub(r"^https?://(www\.)?", "", url).rstrip("/")


def header(cv: dict, labels: dict, phone: str | None) -> str:
    basics = cv["basics"]
    contact: list[str] = []
    location = basics.get("location") or {}
    if location.get("city"):
        contact.append(f"{location['city']}, {labels['country']}")
    if phone:
        contact.append(phone)
    if basics.get("email"):
        contact.append(f'<a href="mailto:{esc(basics["email"])}">{esc(basics["email"])}</a>')
    if basics.get("url"):
        contact.append(f'<a href="{esc(basics["url"])}">{esc(bare(basics["url"]))}</a>')
    for profile in basics.get("profiles") or []:
        if profile.get("url"):
            contact.append(f'<a href="{esc(profile["url"])}">{esc(bare(profile["url"]))}</a>')
    return (
        f"<h1>{esc(basics['name'])}</h1>"
        f'<p class="headline">{esc(basics.get("label", ""))}</p>'
        f'<p class="contact">{" | ".join(contact)}</p>'
    )


def skills_block(cv: dict, labels: dict) -> str:
    rows = "".join(f"<p><b>{esc(group['name'])}:</b> {esc(', '.join(group.get('keywords') or []))}</p>" for group in cv.get("skills") or [])
    return f"<h2>{esc(labels['skills'])}</h2>{rows}"


def work_entry(job: dict, labels: dict, bullets_html: str) -> str:
    # Title, company and dates on lines of their own: resume parsers split fields by line, and a company and a date
    # range on one line ("Company | 04/2024 - Present") are read as one company name with no dates. Dates at the
    # right end of the title line are no better: pdfminer, and the tools built on it, read them after the whole left
    # column, under the next heading.
    place = ", ".join(x for x in (job.get("name"), job.get("location")) if x)
    dates = period(job, labels)
    out = [f'<div class="entry"><h3>{esc(job.get("position", ""))}</h3>']
    if place:
        out.append(f'<p class="meta">{esc(place)}</p>')
    if dates:
        out.append(f'<p class="meta">{esc(dates)}</p>')
    out.append(bullets_html)
    out.append("</div>")
    return "".join(out)


def tail_sections(cv: dict, labels: dict, compact: bool) -> str:
    out: list[str] = []
    education = cv.get("education") or []
    if education:
        out.append(f"<h2>{esc(labels['education'])}</h2>")
        for school in education:
            degree = ", ".join(x for x in (school.get("studyType"), school.get("area")) if x)
            extra = "; ".join(school.get("courses") or [])
            # The school on its own line, then the dates: parsers look for the school on a line of its own.
            dates = " | ".join(x for x in (period(school, labels), extra) if x)
            out.append(
                f'<div class="entry"><h3>{esc(degree)}</h3><p class="meta">{esc(school.get("institution", ""))}</p>'
                f'<p class="meta">{esc(dates)}</p></div>'
            )
    certificates = cv.get("certificates") or []
    if certificates:
        out.append(f"<h2>{esc(labels['certificates'])}</h2>")
        names = [f"{c.get('name', '')} ({c.get('issuer', '')})" if c.get("issuer") else c.get("name", "") for c in certificates]
        out.append(f"<p>{esc('; '.join(names))}</p>" if compact else bullets(names))
    languages = cv.get("languages") or []
    if languages:
        out.append(f"<h2>{esc(labels['languages'])}</h2>")
        out.append("<p>" + esc("; ".join(f"{x.get('language', '')}: {x.get('fluency', '')}" for x in languages)) + "</p>")
    return "".join(out)


def body_long(cv: dict, labels: dict, phone: str | None) -> str:
    out = [header(cv, labels, phone)]
    out.append(f"<h2>{esc(labels['summary'])}</h2><p>{esc(cv['basics'].get('summary', ''))}</p>")
    out.append(skills_block(cv, labels))
    personal = set((cv.get("meta") or {}).get("personalProjects") or [])
    projects = cv.get("projects") or []
    client = [project for project in projects if project["name"] not in personal]
    own = [project for project in projects if project["name"] in personal]
    out.append(f"<h2>{esc(labels['experience'])}</h2>")
    for index, job in enumerate(cv.get("work") or []):
        # The summary is the first bullet: parsers take the description to start at the first bullet.
        lines = ([job["summary"]] if job.get("summary") else []) + (job.get("highlights") or [])
        if index == 0 and client:
            # The first job is the current one, where all the client projects were done.
            out.append(work_entry(job, labels, "<ul>" + "".join(item(esc(x)) for x in lines) + client_projects(client, labels) + "</ul>"))
        else:
            out.append(work_entry(job, labels, bullets(lines)))
    if own:
        out.append(f"<h2>{esc(labels['personal_projects'])}</h2>")
    for project in own:
        block = [f'<div class="entry"><h3>{esc(project["name"])}</h3>']
        dates = period(project, labels)
        if dates:
            block.append(f'<p class="meta">{esc(dates)}</p>')
        lines = ([project["summary"]] if project.get("summary") else []) + (project.get("highlights") or [])
        if project.get("keywords"):
            # A bullet, not a plain line: some parsers take a plain "Technologies:" line for a Skills heading.
            lines.append(f"{labels['technologies']}: {', '.join(project['keywords'])}")
        block.append(bullets(lines))
        block.append("</div>")
        out.append("".join(block))
    out.append(tail_sections(cv, labels, compact=False))
    return "".join(out)


def body_short(cv: dict, labels: dict, phone: str | None) -> str:
    short = (cv.get("meta") or {}).get("short") or {}
    by_name = {project["name"]: project for project in cv.get("projects") or []}
    chosen = [by_name[name] for name in short.get("projects") or [] if name in by_name]
    out = [header(cv, labels, phone)]
    out.append(f"<h2>{esc(labels['summary'])}</h2><p>{esc(short.get('summary') or cv['basics'].get('summary', ''))}</p>")
    out.append(skills_block(cv, labels))
    out.append(f"<h2>{esc(labels['experience'])}</h2>")
    for index, job in enumerate(cv.get("work") or []):
        if index == 0:
            # The first job is the current one, where all the selected client projects were done: each is a bullet,
            # client and dates first. As a section of their own they left the job with no description in parsers,
            # and readers could not tell the clients were served from this job.
            # The client, project and dates are bold so a reader finds the clients at a glance; the colon is inside
            # the bold, which parsers read cleanly (a bold run ending next to a space can glue words).
            items = []
            for project in chosen:
                dates = period(project, labels)
                title = f"{project['name']} ({dates})" if dates else project["name"]
                text = project.get("short") or project.get("summary", "")
                items.append(item(f"<b>{keep_hyphens(esc(title))}:</b> {keep_hyphens(esc(text))}"))
            out.append(work_entry(job, labels, "<ul>" + "".join(items) + "</ul>"))
        else:
            out.append(work_entry(job, labels, bullets([job["summary"]] if job.get("summary") else [])))
    out.append(tail_sections(cv, labels, compact=True))
    return "".join(out)


def document(cv: dict, labels: dict, variant: str, phone: str | None, base: float) -> str:
    style = VARIANTS[variant]
    css = CSS % {"margin": style["margin"], "base": base, "leading": style["leading"], "h2_top": style["h2_top"]}
    body = body_long(cv, labels, phone) if variant == "long" else body_short(cv, labels, phone)
    title = f"{cv['basics']['name']} - {cv['basics'].get('label', '')} - {labels['cv']}"
    return (
        f'<!doctype html><html lang="{labels["html_lang"]}"><head><meta charset="utf-8">'
        f"<title>{esc(title)}</title><style>{css}</style></head><body>{body}</body></html>"
    )


def page_count(pdf: bytes) -> int:
    try:
        from pypdf import PdfReader

        return len(PdfReader(io.BytesIO(pdf)).pages)
    except ImportError:
        return len(re.findall(rb"/Type\s*/Page[^s]", pdf))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--lang", choices=[*LABELS, "all"], default="all")
    parser.add_argument("--variant", choices=[*VARIANTS, "all"], default="all")
    parser.add_argument("--json-dir", type=Path, default=REPO / "assets" / "json")
    parser.add_argument("--out-dir", type=Path, default=REPO / "assets" / "pdf")
    parser.add_argument("--phone", default=None, help="phone number for a private copy; never use it for the public files")
    args = parser.parse_args()

    from playwright.sync_api import sync_playwright

    languages = list(LABELS) if args.lang == "all" else [args.lang]
    variants = list(VARIANTS) if args.variant == "all" else [args.variant]
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page()
        for lang in languages:
            cv = json.loads((args.json_dir / f"resume_{lang}.json").read_text(encoding="utf-8"))
            for variant in variants:
                style = VARIANTS[variant]
                base = style["base"]
                while True:
                    page.set_content(document(cv, LABELS[lang], variant, args.phone, base), wait_until="load")
                    pdf = page.pdf(format="A4", prefer_css_page_size=True, print_background=False, tagged=True, outline=False)
                    pages = page_count(pdf)
                    # Keep each variant within its page budget: shrink the type a little until it fits.
                    if pages <= style["max_pages"] or base <= style["min_base"]:
                        break
                    base = round(base - 0.2, 1)
                target = args.out_dir / lang / VARIANTS[variant]["file"]
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(pdf)
                print(f"{target.relative_to(args.out_dir.parent) if args.out_dir.parent in target.parents else target}: {pages} page(s), {base} pt, {len(pdf) // 1024} KB")
        browser.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
