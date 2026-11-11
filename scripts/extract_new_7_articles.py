import docx
import json
import os
import re
import sys
import zipfile
from docx.table import Table
from docx.text.paragraph import Paragraph

sys.stdout.reconfigure(encoding='utf-8')

DOCX_PATH = "Clean Copies of UNILAG Communication Review Journal Articles  (2).docx"
doc = docx.Document(DOCX_PATH)
body = doc.element.body

with open('data/real-articles.json', 'r', encoding='utf-8') as f:
    existing_articles = json.load(f)

# Keep only the first 10 articles if script is re-run
existing_articles = existing_articles[:10]

# Extract media sizes from zip and save images >= 1000 bytes for articles 11..17
with zipfile.ZipFile(DOCX_PATH, 'r') as z:
    media_bytes = {os.path.basename(n): z.read(n) for n in z.namelist() if n.startswith('word/media/')}

os.makedirs('public/images/articles', exist_ok=True)

def clean_text(t: str) -> str:
    if not t:
        return ""
    t = t.replace('\u2014', ' - ').replace('\u2013', ' - ')
    t = t.replace('\u2018', "'").replace('\u2019', "'")
    t = t.replace('\u201c', '"').replace('\u201d', '"')
    t = t.replace('\u00a0', ' ').replace('\u202f', ' ')
    # Fix inline mean blanks from tiny image glyphs in Article 14
    t = re.sub(r'\(\s*=\s*(\d+\.\d+)\)', r'(Mean = \1)', t)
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
        row_cells = [clean_text(cell.text).replace('\n', ' ').replace('|', '/') for cell in r.cells]
        grid.append(row_cells)
    
    if not grid or not grid[0]:
        return None, lines
    
    extracted_caption = None
    # Check if row 0 is a merged title row (all non-empty cells identical)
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

NEW_ARTICLES_META = [
    # Article 11
    {
        "art_num": 11,
        "start_idx": 2045,
        "end_idx": 2232,
        "title": "Political Advertising and the Framing of Electability Ahead of Nigeria's 2027 General Elections",
        "keywords": [
            "Political advertising",
            "Electability",
            "Framing",
            "Agenda-setting",
            "Nigeria",
            "2027 general elections"
        ],
        "authors": [
            {
                "name": "Theresa Linus",
                "title": None,
                "firstName": "Theresa",
                "lastName": "Linus",
                "affiliation": "Department of Mass Communication, Federal Polytechnic Ukana, Akwa Ibom State",
                "email": "tessylinus77@gmail.com",
                "orcid": None,
                "isCorresponding": True
            },
            {
                "name": "Edidiong Akpabio",
                "title": None,
                "firstName": "Edidiong",
                "lastName": "Akpabio",
                "affiliation": "Directorate of Information and Public Relations, Federal University of Technology, Ikot Abasi, Akwa Ibom State",
                "email": "mails4eddyakpabio@gmail.com",
                "orcid": None,
                "isCorresponding": False
            }
        ]
    },
    # Article 12
    {
        "art_num": 12,
        "start_idx": 2232,
        "end_idx": 2456,
        "title": "Digital Opinion Leaders and Political Engagement on Instagram Ahead of Nigeria's 2027 Elections",
        "keywords": [
            "Digital Opinion Leaders",
            "Influencer Politics",
            "Nigeria 2027 Elections",
            "Political Mobilisation",
            "Social Media Engagement"
        ],
        "authors": [
            {
                "name": "Phebean Monijesu Ayantuga-Odule",
                "title": None,
                "firstName": "Phebean Monijesu",
                "lastName": "Ayantuga-Odule",
                "affiliation": "Department of Mass Communication, Abraham Adesanya Polytechnic, Ijebu-Igbo, Ogun State",
                "email": None,
                "orcid": "0009-0004-8614-7579",
                "isCorresponding": False
            },
            {
                "name": "Adesegun Samson Adetola",
                "title": None,
                "firstName": "Adesegun Samson",
                "lastName": "Adetola",
                "affiliation": "Department of Mass Communication, Babcock University, Ilishan-Remo, Ogun State",
                "email": "adetolas@babcock.edu.ng",
                "orcid": "0000-0001-7753-616X",
                "isCorresponding": True
            },
            {
                "name": "Ayodunni Tewogbola Akintayo",
                "title": None,
                "firstName": "Ayodunni Tewogbola",
                "lastName": "Akintayo",
                "affiliation": "Department of Mass Communication, Babcock University, Ilishan-Remo, Ogun State",
                "email": None,
                "orcid": None,
                "isCorresponding": False
            }
        ]
    },
    # Article 13
    {
        "art_num": 13,
        "start_idx": 2456,
        "end_idx": 2745,
        "title": "Artificial Intelligence, Fake News, and Digital Media Manipulation: Emerging Threats to Nigeria's 2027 General Elections",
        "keywords": [
            "Artificial Intelligence",
            "Fake News",
            "Liberal Democracy",
            "Elections",
            "Digital Media Manipulation"
        ],
        "authors": [
            {
                "name": "James Sanmi Adekola",
                "title": None,
                "firstName": "James Sanmi",
                "lastName": "Adekola",
                "affiliation": "Department of Political Science, University of Lagos",
                "email": None,
                "orcid": None,
                "isCorresponding": True
            },
            {
                "name": "Oluwakemi Aweda-Akinuliola",
                "title": None,
                "firstName": "Oluwakemi",
                "lastName": "Aweda-Akinuliola",
                "affiliation": "Department of Journalism, Broadcasting and Media Studies, University of Lagos",
                "email": None,
                "orcid": None,
                "isCorresponding": False
            },
            {
                "name": "Sodiq B. Yussuf",
                "title": None,
                "firstName": "Sodiq B.",
                "lastName": "Yussuf",
                "affiliation": "Department of Political Science, University of Lagos",
                "email": None,
                "orcid": None,
                "isCorresponding": False
            },
            {
                "name": "Ebenezer Ishola",
                "title": None,
                "firstName": "Ebenezer",
                "lastName": "Ishola",
                "affiliation": "Department of Political Science, University of Lagos",
                "email": None,
                "orcid": None,
                "isCorresponding": False
            }
        ]
    },
    # Article 14
    {
        "art_num": 14,
        "start_idx": 2745,
        "end_idx": 2959,
        "title": "Shaping the 2027 Vote: Political Ads, Gender Dynamics, and Voter Apathy in the Nigerian 2023 Presidential Election",
        "keywords": [
            "Political Advertising",
            "Gender",
            "Voter Apathy",
            "Nigerian 2027 General Election",
            "Rational Choice Theory"
        ],
        "authors": [
            {
                "name": "Oluwole Folaranmi Alabi",
                "title": None,
                "firstName": "Oluwole Folaranmi",
                "lastName": "Alabi",
                "affiliation": "Faculty of Communication and Media Studies, Ajayi Crowther University, Oyo, Nigeria",
                "email": "of.alabi@acu.edu.ng",
                "orcid": None,
                "isCorresponding": True
            },
            {
                "name": "Matthew Kolawole Oni",
                "title": None,
                "firstName": "Matthew Kolawole",
                "lastName": "Oni",
                "affiliation": "Faculty of Communication and Media Studies, Ajayi Crowther University, Oyo, Nigeria",
                "email": "mk.oni@acu.edu.ng",
                "orcid": None,
                "isCorresponding": False
            },
            {
                "name": "Adenike Omotayo Okeya-Olayinka",
                "title": None,
                "firstName": "Adenike Omotayo",
                "lastName": "Okeya-Olayinka",
                "affiliation": "Faculty of Communication and Media Studies, Ajayi Crowther University, Oyo, Nigeria",
                "email": "ao.okeya@acu.edu.ng",
                "orcid": None,
                "isCorresponding": False
            }
        ]
    },
    # Article 15
    {
        "art_num": 15,
        "start_idx": 2959,
        "end_idx": 3165,
        "title": "2027 Electioneering Campaign Strategies and Decision-Making Process of Akwa Ibom State Electorates",
        "keywords": [
            "Elections",
            "Electioneering Campaigns",
            "Decision-Making",
            "Political Communication",
            "Political Parties"
        ],
        "authors": [
            {
                "name": "Iniobong Courage Nda",
                "title": None,
                "firstName": "Iniobong Courage",
                "lastName": "Nda",
                "affiliation": "Department of Mass Communication, Faculty of Communication and Media Studies, University of Uyo",
                "email": "iniobongnda@uniuyo.edu.ng",
                "orcid": None,
                "isCorresponding": True
            },
            {
                "name": "Christiana Bassey Udosen",
                "title": None,
                "firstName": "Christiana Bassey",
                "lastName": "Udosen",
                "affiliation": "Department of Strategic and Corporate Communication, Faculty of Communication and Media Studies, University of Uyo",
                "email": "christianajames@uniuyo.edu.ng",
                "orcid": None,
                "isCorresponding": False
            },
            {
                "name": "Patience Stephen Essien",
                "title": None,
                "firstName": "Patience Stephen",
                "lastName": "Essien",
                "affiliation": "Department of Journalism, Faculty of Communication and Media Studies, University of Uyo",
                "email": "patsteve20017@gmail.com",
                "orcid": None,
                "isCorresponding": False
            }
        ]
    },
    # Article 16
    {
        "art_num": 16,
        "start_idx": 3165,
        "end_idx": 3405,
        "title": "Assessing \"City Boy Movement\" of the All-Progressive Congress as Influencer Marketing Strategy Ahead of Nigeria's 2027 General Elections",
        "keywords": [
            "City Boy Movement",
            "2027 Election",
            "Influencer marketing",
            "Political Marketing",
            "Nigeria"
        ],
        "authors": [
            {
                "name": "Khadijah Temitope Yusuf",
                "title": None,
                "firstName": "Khadijah Temitope",
                "lastName": "Yusuf",
                "affiliation": "Department of Public Relations and Advertising, Faculty of Communication and Media Studies, Lagos State University, Lagos, Nigeria",
                "email": "khadijah.yusuf@lasu.edu.ng",
                "orcid": None,
                "isCorresponding": True
            }
        ]
    },
    # Article 17
    {
        "art_num": 17,
        "start_idx": 3405,
        "end_idx": len(body),
        "title": "News Framing of Allegations Linking Nigeria's INEC Chairman to \"Christian Genocide\" Discourse and Pro-Tinubu X Posts Ahead of 2027 General Elections",
        "keywords": [
            "Media framing",
            "INEC",
            "Electoral neutrality",
            "Electoral credibility",
            "Nigeria's 2027 general elections"
        ],
        "authors": [
            {
                "name": "Muhammad Hamisu Sani",
                "title": None,
                "firstName": "Muhammad Hamisu",
                "lastName": "Sani",
                "affiliation": "Baze University, Abuja",
                "email": "muhammad.sani@bazeuniversity.edu.ng",
                "orcid": None,
                "isCorresponding": True
            },
            {
                "name": "Isah Nasidi",
                "title": None,
                "firstName": "Isah",
                "lastName": "Nasidi",
                "affiliation": "Baze University, Abuja",
                "email": "isah.nasidi@bazeuniversity.edu.ng",
                "orcid": None,
                "isCorresponding": False
            }
        ]
    }
]

current_page = 152
new_articles_built = []

for meta in NEW_ARTICLES_META:
    art_num = meta["art_num"]
    s_idx = meta["start_idx"]
    e_idx = meta["end_idx"]
    children_slice = body[s_idx:e_idx]
    
    abstract_text = ""
    body_elements = []
    ref_list = []
    
    in_abstract = False
    in_references = False
    past_metadata = False
    fig_counter = 0
    
    for c_idx, child in enumerate(children_slice):
        if child.tag.endswith('p'):
            p = Paragraph(child, doc)
            raw_text = clean_text(p.text)
            
            # Check for images in this paragraph
            blips = child.xpath('.//a:blip')
            valid_images = []
            if blips:
                for b in blips:
                    rId = b.attrib.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
                    if rId and rId in doc.part.rels:
                        target_ref = doc.part.rels[rId].target_ref
                        orig_fname = os.path.basename(target_ref)
                        img_data = media_bytes.get(orig_fname, b'')
                        # Only include real figures (>= 1000 bytes), skipping tiny inline symbols or 1x1 spacers
                        if len(img_data) >= 1000:
                            out_fname = f"art{art_num}_{orig_fname}"
                            out_path = os.path.join('public', 'images', 'articles', out_fname)
                            with open(out_path, 'wb') as img_f:
                                img_f.write(img_data)
                            valid_images.append(out_fname)
                            
            # If the paragraph has both substantive body text AND an image (like P[2538], P[2555], P[2875])
            if valid_images:
                if raw_text and len(raw_text) > 35 and not raw_text.lower().startswith("figure") and not raw_text.lower().startswith("fig."):
                    body_elements.append(raw_text)
                for out_fname in valid_images:
                    fig_counter += 1
                    caption = ""
                    # Check if next paragraph is a short Figure caption
                    if c_idx + 1 < len(children_slice) and children_slice[c_idx + 1].tag.endswith('p'):
                        next_text = clean_text(Paragraph(children_slice[c_idx + 1], doc).text)
                        if (next_text.startswith("Figure ") or next_text.startswith("Fig.")) and len(next_text) < 150:
                            caption = next_text
                    if not caption:
                        if raw_text and (raw_text.startswith("Figure ") or raw_text.startswith("Fig.")):
                            caption = raw_text
                        else:
                            caption = f"Figure {fig_counter}"
                    body_elements.append(f"![{caption}](/images/articles/{out_fname})")
                continue
                
            if not raw_text:
                continue
                
            upper = raw_text.upper()
            
            # Skip if this paragraph was already consumed as the caption of the previous figure
            if (raw_text.startswith("Figure ") or raw_text.startswith("Fig.")) and body_elements and body_elements[-1].startswith("!["):
                if raw_text in body_elements[-1]:
                    continue
            
            # Detect abstract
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
            
            # Detect references
            if upper in ["REFERENCES", "REFERENCE", "WORKS CITED", "BIBLIOGRAPHY"] or (upper.startswith("REFERENCES") and len(raw_text) < 25):
                in_references = True
                continue
                
            if in_references:
                ref_list.append(raw_text)
                continue
                
            # Detect headings
            is_heading = False
            if p.style.name.startswith("Heading"):
                is_heading = True
            elif len(raw_text) < 100 and (raw_text.isupper() or (p.runs and all(r.bold for r in p.runs if r.text.strip()))):
                if not raw_text.startswith("Table") and not raw_text.startswith("Figure") and not raw_text.startswith("Fig.") and not raw_text.startswith("Source:") and not raw_text.startswith("Note"):
                    is_heading = True
            elif re.match(r'^(Introduction|Statement of the Problem|Objectives of the Study|Objective of the Study|Research Questions|Research Gap|Theoretical Framework|Literature Review|Conceptual Review|Methodology|Method|Methods|Results and Interpretation|Data Presentation|Findings and Discussion|Discussion of Findings|Discussion of the Study|Findings|Discussion|Conclusion|Recommendations|Recommendation|Policy Recommendations|Appendix)\b', raw_text, re.I):
                if len(raw_text) < 90:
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
    
    # Provisional page span (will be updated to exact PDF page count right after PDF generation)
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
    print(f"Article {art_num}: '{meta['title'][:45]}...' | abstract={len(abstract_text)} chars | body={len(body_elements)} els | refs={len(ref_list)} | imgs={fig_counter}")

all_17_articles = existing_articles + new_articles_built

with open('data/real-articles.json', 'w', encoding='utf-8') as f:
    json.dump(all_17_articles, f, indent=2, ensure_ascii=False)

print(f"\nSuccessfully wrote {len(all_17_articles)} total articles to data/real-articles.json!")
