import json

with open('data/real-articles.json', 'r', encoding='utf-8') as f:
    articles = json.load(f)

ts_code = []
ts_code.append('/**')
ts_code.append(' * Real articles for UNILAG Communication Review')
ts_code.append(" * Special Issue: Platforms, Power, and Polls: Perspectives Ahead of Nigeria's 2027 General Elections")
ts_code.append(' * Volume 9, Number 2 (2026)')
ts_code.append(' * Extracted from faculty-approved clean manuscripts with full tables and figures.')
ts_code.append(' */\n')

ts_code.append('export interface SeedAuthor {')
ts_code.append('  first: string;')
ts_code.append('  last: string;')
ts_code.append('  title?: string | null;')
ts_code.append('  email?: string | null;')
ts_code.append('  affiliation: string;')
ts_code.append('  orcid?: string | null;')
ts_code.append('  corresponding?: boolean;')
ts_code.append('}\n')

ts_code.append('export interface SeedArticle {')
ts_code.append('  title: string;')
ts_code.append('  slug: string;')
ts_code.append('  type: "RESEARCH_ARTICLE" | "REVIEW_ARTICLE" | "COMMENTARY" | "BOOK_REVIEW";')
ts_code.append('  authors: SeedAuthor[];')
ts_code.append('  abstract: string;')
ts_code.append('  keywords: string[];')
ts_code.append('  doi: string;')
ts_code.append('  firstPage: number;')
ts_code.append('  lastPage: number;')
ts_code.append('  bodyParagraphs: string[];')
ts_code.append('  references: string[];')
ts_code.append('}\n')

ts_code.append('export const SPECIAL_ISSUE_TITLE = "Platforms, Power, and Polls: Perspectives Ahead of Nigeria\'s 2027 General Elections";')
ts_code.append('export const SPECIAL_ISSUE_VOLUME = 9;')
ts_code.append('export const SPECIAL_ISSUE_NUMBER = 2;')
ts_code.append('export const SPECIAL_ISSUE_YEAR = 2026;\n')

ts_code.append('export const REAL_ARTICLES: SeedArticle[] = [')

for a in articles:
    ts_code.append('  {')
    ts_code.append(f'    "title": {json.dumps(a["title"], ensure_ascii=False)},')
    ts_code.append(f'    "slug": {json.dumps(a["slug"], ensure_ascii=False)},')
    ts_code.append(f'    "type": {json.dumps(a["type"], ensure_ascii=False)},')
    ts_code.append(f'    "doi": {json.dumps(a["doi"], ensure_ascii=False)},')
    ts_code.append(f'    "firstPage": {a["firstPage"]},')
    ts_code.append(f'    "lastPage": {a["lastPage"]},')
    ts_code.append(f'    "abstract": {json.dumps(a["abstract"], ensure_ascii=False)},')
    
    ts_code.append('    "authors": [')
    for au in a['authors']:
        au_dict = {
            "first": au["firstName"],
            "last": au["lastName"],
            "title": au.get("title") or None,
            "affiliation": au["affiliation"],
            "email": au.get("email"),
            "orcid": au.get("orcid"),
            "corresponding": au.get("isCorresponding", False)
        }
        ts_code.append(f'      {json.dumps(au_dict, ensure_ascii=False)},')
    ts_code.append('    ],')
    
    ts_code.append(f'    "keywords": {json.dumps(a["keywords"], ensure_ascii=False)},')
    ts_code.append(f'    "bodyParagraphs": {json.dumps(a["bodyParagraphs"], ensure_ascii=False)},')
    
    ref_strings = [r["text"] if isinstance(r, dict) else str(r) for r in a.get("references", [])]
    ts_code.append(f'    "references": {json.dumps(ref_strings, ensure_ascii=False)}')
    ts_code.append('  },')

ts_code.append('];\n')
ts_code.append('export const SEED_ARTICLES: SeedArticle[][] = [REAL_ARTICLES];\n')
ts_code.append('export function buildBodyParagraphs(art: SeedArticle): string[] {')
ts_code.append('  return art.bodyParagraphs || [];')
ts_code.append('}\n')

with open('prisma/seed-data.ts', 'w', encoding='utf-8') as f:
    f.write('\n'.join(ts_code))

print(f"Synced {len(articles)} articles to prisma/seed-data.ts!")
