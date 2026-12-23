import { mkdir, writeFile } from "node:fs/promises";
import path from "node:path";
import { makeSeedPdf } from "./make-seed-pdfs";
import {
  REAL_ARTICLES,
  SPECIAL_ISSUE_VOLUME,
  SPECIAL_ISSUE_NUMBER,
  SPECIAL_ISSUE_YEAR,
} from "../prisma/seed-data";
import { formatAuthorName } from "../src/lib/author-name";

const JOURNAL_TITLE = "UNILAG Communication Review";
const ISSN = "1597-0299";

async function main() {
  const pdfDir = path.resolve(
    process.cwd(),
    process.env.UPLOADS_DIR ?? "./uploads",
    "published"
  );
  await mkdir(pdfDir, { recursive: true });

  for (let j = 17; j < REAL_ARTICLES.length; j++) {
    const art = REAL_ARTICLES[j];
    const slug = art.slug;
    console.log(`Generating final PDF for Article ${j + 1} (pp. ${art.firstPage}-${art.lastPage}): ${art.title.slice(0, 50)}...`);
    const pdfBytes = await makeSeedPdf({
      title: art.title,
      authors: art.authors.map((a) => ({
        name: formatAuthorName(a),
        affiliation: a.affiliation,
        orcid: a.orcid,
        email: a.email,
      })),
      journalTitle: JOURNAL_TITLE,
      issn: ISSN,
      volume: SPECIAL_ISSUE_VOLUME,
      issue: SPECIAL_ISSUE_NUMBER,
      year: SPECIAL_ISSUE_YEAR,
      firstPage: art.firstPage,
      lastPage: art.lastPage,
      doi: art.doi,
      abstract: art.abstract,
      keywords: art.keywords,
      bodyParagraphs: art.bodyParagraphs,
      references: art.references,
    });
    const pdfPath = path.join(pdfDir, `${slug}.pdf`);
    await writeFile(pdfPath, pdfBytes);
    console.log(`  -> Saved ${pdfPath} (${(pdfBytes.length / 1024).toFixed(1)} KB)`);
  }
}

main().catch((err) => {
  console.error("PDF generation error:", err);
  process.exit(1);
});
