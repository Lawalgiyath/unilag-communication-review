import docx
import json
import os
import re
import sys
import zipfile
from docx.table import Table
from docx.text.paragraph import Paragraph

sys.stdout.reconfigure(encoding='utf-8')

with open('data/real-articles.json', 'r', encoding='utf-8') as f:
    existing_articles = json.load(f)

# Keep only the first 17 articles if script is re-run
existing_articles = existing_articles[:17]

os.makedirs('public/images/articles', exist_ok=True)


def clean_text(t: str) -> str:
    if not t:
        return ""
    t = t.replace('\u2014', ' - ').replace('\u2013', ' - ')
    t = t.replace('\u2018', "'").replace('\u2019', "'")
    t = t.replace('\u201c', '"').replace('\u201d', '"')
    t = t.replace('\u00a0', ' ').replace('\u202f', ' ')
    t = t.replace('\u2003', ' ').replace('\u2002', ' ')
    t = t.replace('\r', ' ').replace('\n', ' ')
    t = re.sub(r'[ \t]+', ' ', t).strip()
    return t


def slugify(title: str) -> str:
    return re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-')[:80].strip('-')


def format_markdown_table(tbl: Table) -> tuple[str | None, list[str]]:
    lines = []
    if not tbl.rows:
        return None, lines

    grid = []
    for r in tbl.rows:
        row_cells = [clean_text(cell.text).replace('|', '/') for cell in r.cells]
        # Skip completely empty separator rows
        if not any(row_cells):
            continue
        grid.append(row_cells)

    if not grid or not grid[0]:
        return None, lines

    extracted_caption = None
    non_empty_r0 = [c for c in grid[0] if c]
    if len(grid) > 1 and len(grid[0]) > 1 and len(set(grid[0])) == 1 and non_empty_r0:
        extracted_caption = grid[0][0]
        grid = grid[1:]

    if not grid or not grid[0]:
        return extracted_caption, lines

    num_cols = len(grid[0])
    header_line = "| " + " | ".join(grid[0]) + " |"
    sep_line = "| " + " | ".join(["---"] * num_cols) + " |"
    lines.append(header_line)
    lines.append(sep_line)

    for r in grid[1:]:
        if len(r) < num_cols:
            r += [""] * (num_cols - len(r))
        elif len(r) > num_cols:
            r = r[:num_cols]
        lines.append("| " + " | ".join(r) + " |")

    return extracted_caption, lines


LAST_3_META = [
    # Article 18
    {
        "art_num": 18,
        "docx_path": r"c:\Users\hp\Downloads\The Dual Use Dilemma of Digital Democracy-1 (1) (1).docx",
        "title": "Dual-Dilemma of Digital Technologies in Nigeria's Elections: A Socio-Techno Legal (De)Construction Ahead of 2027 Polls",
        "keywords": [
            "Digital democracy",
            "Digital technologies",
            "Dual-Dilemma",
            "Nigerian elections",
            "Media-politics",
            "Political culture",
            "Socio-techno legal"
        ],
        "authors": [
            {
                "name": "Patricia K. Obi",
                "title": None,
                "firstName": "Patricia K.",
                "lastName": "Obi",
                "affiliation": "Baze University, Abuja, Nigeria",
                "email": None,
                "orcid": None,
                "isCorresponding": True
            },
            {
                "name": "Paul A. Obi",
                "title": None,
                "firstName": "Paul A.",
                "lastName": "Obi",
                "affiliation": "Baze University, Abuja, Nigeria",
                "email": None,
                "orcid": None,
                "isCorresponding": False
            }
        ],
        "list_mode": "bullet",
        "figure_captions": {
            1: "Figure 1: Social media reactions to alleged unauthorised access to INEC voters' register ahead of Nigeria's 2027 general elections"
        },
        "extra_headings": []
    },
    # Article 19
    {
        "art_num": 19,
        "docx_path": r"c:\Users\hp\Downloads\Constructing Electoral Reality in Nigeria REVISED DEC 06 2026 (1) (1).docx",
        "title": "Constructing Electoral Reality: Columnists' Framing of Political Actors and Issues in Nigeria's 2023 Presidential Election and Lessons for 2027",
        "keywords": [
            "Columns",
            "Columnists",
            "Framing",
            "Politics",
            "Political communication",
            "Presidential election",
            "Nigeria"
        ],
        "authors": [
            {
                "name": "Olalekan Hassan",
                "title": None,
                "firstName": "Olalekan",
                "lastName": "Hassan",
                "affiliation": "Department of Journalism and Media Studies, Faculty of Communication and Media Studies, Lagos State University, Lagos, Nigeria",
                "email": "olalekan.hassan@lasu.edu.ng",
                "orcid": "0000-0002-4626-2626",
                "isCorresponding": True
            }
        ],
        "list_mode": "number",
        "figure_captions": {},
        "extra_headings": [
            "Framing Techniques Adopted in the Tribune and Daily Trust Newspapers"
        ]
    },
    # Article 20
    {
        "art_num": 20,
        "docx_path": r"c:\Users\hp\Downloads\Revised_ Agada, Chinwike & Olusola (1).docx",
        "title": "A Comparative Analysis of Editorial Stances on Nigeria's 2026 Electoral Act Across Select National Newspapers",
        "keywords": [
            "Electoral Act",
            "Editorials",
            "Framing",
            "Political Communication",
            "Nigerian Newspapers",
            "Media Discourse",
            "Electoral Integrity"
        ],
        "authors": [
            {
                "name": "Paul Agada",
                "title": None,
                "firstName": "Paul",
                "lastName": "Agada",
                "affiliation": "Department of Communication, North Dakota State University",
                "email": None,
                "orcid": None,
                "isCorresponding": True
            },
            {
                "name": "Lucky Chinwike",
                "title": None,
                "firstName": "Lucky",
                "lastName": "Chinwike",
                "affiliation": "Department of Communication, North Carolina State University",
                "email": None,
                "orcid": None,
                "isCorresponding": False
            },
            {
                "name": "Favour Olusola",
                "title": None,
                "firstName": "Favour",
                "lastName": "Olusola",
                "affiliation": "",
                "email": None,
                "orcid": None,
                "isCorresponding": False
            }
        ],
        "list_mode": "number",
        "figure_captions": {},
        "extra_headings": []
    }
]

current_page = existing_articles[-1]["lastPage"] + 1  # 251
new_articles_built = []

for meta in LAST_3_META:
    art_num = meta["art_num"]
    docx_path = meta["docx_path"]
    doc = docx.Document(docx_path)
    body = doc.element.body

    with zipfile.ZipFile(docx_path, 'r') as z:
        media_bytes = {
            os.path.basename(n): z.read(n)
            for n in z.namelist()
            if n.startswith('word/media/')
        }

    abstract_text = ""
    body_elements = []
    ref_list = []

    in_abstract = False
    in_references = False
    past_metadata = False
    fig_counter = 0
    list_counter = 0

    for child in body:
        if child.tag.endswith('p'):
            p = Paragraph(child, doc)
            raw_text = clean_text(p.text)

            # Check for images in this paragraph
            blips = child.xpath('.//a:blip')
            valid_images = []
            if blips:
                for b in blips:
                    rId = b.attrib.get(
                        '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed'
                    )
                    if rId and rId in doc.part.rels:
                        target_ref = doc.part.rels[rId].target_ref
                        orig_fname = os.path.basename(target_ref)
                        img_data = media_bytes.get(orig_fname, b'')
                        if len(img_data) >= 1000:
                            out_fname = f"art{art_num}_{orig_fname}"
                            out_path = os.path.join('public', 'images', 'articles', out_fname)
                            with open(out_path, 'wb') as img_f:
                                img_f.write(img_data)
                            valid_images.append(out_fname)

            if valid_images:
                if raw_text and len(raw_text) > 35:
                    body_elements.append(raw_text)
                for out_fname in valid_images:
                    fig_counter += 1
                    caption = meta["figure_captions"].get(fig_counter, f"Figure {fig_counter}")
                    body_elements.append(f"![{caption}](/images/articles/{out_fname})")
                continue

            if not raw_text:
                continue

            upper = raw_text.upper()

            if not past_metadata and upper == "ABSTRACT":
                in_abstract = True
                continue
            if in_abstract:
                if upper.startswith("KEYWORDS") or upper.startswith("KEY WORDS"):
                    in_abstract = False
                    past_metadata = True
                    continue
                else:
                    abstract_text = (abstract_text + " " + raw_text).strip()
                    continue

            if not past_metadata:
                if any(w in upper for w in ["INTRODUCTION", "BACKGROUND", "1. INTRODUCTION", "OVERVIEW"]):
                    past_metadata = True
                else:
                    continue

            if upper in ["REFERENCES", "REFERENCE", "WORKS CITED", "BIBLIOGRAPHY"]:
                in_references = True
                continue

            if in_references:
                # Skip standalone sub-headers like "Newspapers" inside references
                if upper in ["NEWSPAPERS", "NEWSPAPER COLUMNS", "PRIMARY SOURCES"]:
                    continue
                ref_list.append(raw_text)
                continue

            # Preserve list items (bulleted or numbered)
            has_numPr = bool(child.xpath('.//w:numPr'))
            if has_numPr:
                list_counter += 1
                if meta["list_mode"] == "bullet":
                    body_elements.append(f"- {raw_text}")
                else:
                    body_elements.append(f"{list_counter}. {raw_text}")
                continue
            else:
                list_counter = 0

            # Detect headings
            is_heading = False
            if raw_text in meta["extra_headings"]:
                is_heading = True
            elif p.style.name.startswith("Heading"):
                is_heading = True
            elif len(raw_text) < 105 and (
                raw_text.isupper()
                or (p.runs and all(r.bold for r in p.runs if r.text.strip()))
            ):
                if (
                    not raw_text.startswith("Table")
                    and not raw_text.startswith("Figure")
                    and not raw_text.startswith("Fig.")
                    and not raw_text.startswith("Source:")
                    and not raw_text.startswith("Note")
                ):
                    is_heading = True

            if is_heading:
                clean_heading = raw_text.title() if raw_text.isupper() else raw_text
                body_elements.append(f"## {clean_heading}")
            else:
                body_elements.append(raw_text)

        elif child.tag.endswith('tbl'):
            tbl = Table(child, doc)
            tbl_caption, md_table_lines = format_markdown_table(tbl)
            if tbl_caption:
                if not body_elements or body_elements[-1] != tbl_caption:
                    body_elements.append(tbl_caption)
            for line in md_table_lines:
                body_elements.append(line)

    # Ensure body_elements starts at first heading (## Introduction)
    first_heading_idx = 0
    for idx, el in enumerate(body_elements):
        if el.startswith("## "):
            first_heading_idx = idx
            break
    body_elements = body_elements[first_heading_idx:]

    # Provisional page span (updated right after PDF generation)
    prov_span = 12
    fp = current_page
    lp = fp + prov_span - 1
    current_page = lp + 1

    art_slug = slugify(meta["title"])
    art_obj = {
        "order": art_num - 1,
        "title": meta["title"],
        "slug": art_slug,
        "type": "RESEARCH_ARTICLE",
        "doi": f"10.5281/zenodo.pending_{art_num}",
        "firstPage": fp,
        "lastPage": lp,
        "abstract": abstract_text,
        "keywords": meta["keywords"],
        "authors": meta["authors"],
        "bodyParagraphs": body_elements,
        "references": [{"order": i + 1, "text": r} for i, r in enumerate(ref_list)]
    }
    new_articles_built.append(art_obj)
    print(
        f"Article {art_num}: '{meta['title'][:50]}...' | slug='{art_slug}' | "
        f"abstract={len(abstract_text)} chars | body={len(body_elements)} els | "
        f"refs={len(ref_list)} | imgs={fig_counter}"
    )

all_20_articles = existing_articles + new_articles_built

with open('data/real-articles.json', 'w', encoding='utf-8') as f:
    json.dump(all_20_articles, f, indent=2, ensure_ascii=False)

print(f"\nSuccessfully wrote {len(all_20_articles)} total articles to data/real-articles.json!")
