import { PrismaClient } from "@prisma/client";
import { hashSync } from "bcryptjs";
import { readFile } from "node:fs/promises";
import path from "node:path";
import { REAL_ARTICLES } from "../prisma/seed-data";
import { formatAuthorName } from "../src/lib/author-name";

const db = new PrismaClient();
const PASSWORD = "Password123!";

function slugify(text: string): string {
  return text
    .normalize("NFKD")
    .replace(/[̀-ͯ]/g, "")
    .toLowerCase()
    .replace(/['’]/g, "")
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "")
    .split("-")
    .slice(0, 10)
    .join("-");
}

async function main() {
  console.log(`Syncing all ${REAL_ARTICLES.length} articles to PostgreSQL database...`);

  const issue = await db.issue.findFirst({
    where: { isCurrent: true },
  });
  if (!issue) {
    throw new Error("Current issue not found in PostgreSQL!");
  }

  const admin = await db.user.findUnique({
    where: { email: "admin@unilagcommunicationreview.ng" },
  });
  const editor = await db.user.findUnique({
    where: { email: "uakpan@unilag.edu.ng" },
  });
  if (!admin || !editor) {
    throw new Error("Admin or Editor user not found in PostgreSQL!");
  }

  // Update announcement text to reflect 20 peer-reviewed research articles
  await db.announcement.updateMany({
    where: { slug: "special-issue-vol-9-no-2-published" },
    data: {
      body: `The Faculty of Communication and Media Studies, University of Lagos, is proud to announce the publication of **Volume 9, Number 2 (2026)** — our Special Issue titled **Platforms, Power, and Polls: Perspectives Ahead of Nigeria’s 2027 General Elections**.

Guest Edited by **Dr. Ebenezer Adebisi Olawuyi** (Department of Communication and Language Arts, University of Ibadan), with Editor **Dr. Unwana Samuel Akpan** (Department of Journalism, Broadcasting and Media Studies, University of Lagos) and Editor-in-Chief **Prof. Sunday Oloruntola**, this special issue features 20 peer-reviewed research articles addressing youth digital activism, electoral credibility, real-time result transmission, broadcast journalism, musical satire, and artificial intelligence in Nigerian politics.

All articles are published open access with official Zenodo DOIs and available for immediate reading and PDF download. Browse the [Current Issue](/current) to access the table of contents.`,
    },
  });

  const passwordHash = hashSync(PASSWORD, 11);
  const pdfDir = path.resolve(
    process.cwd(),
    process.env.UPLOADS_DIR ?? "./uploads",
    "published"
  );

  for (let j = 0; j < REAL_ARTICLES.length; j++) {
    const art = REAL_ARTICLES[j];
    const slug = art.slug || slugify(art.title);

    const existing = await db.article.findUnique({
      where: { slug },
    });

    if (existing) {
      await db.article.update({
        where: { id: existing.id },
        data: {
          firstPage: art.firstPage,
          lastPage: art.lastPage,
          orderInIssue: j,
          doi: art.doi,
        },
      });
      console.log(`  [${j + 1}/${REAL_ARTICLES.length}] Updated existing article: pp. ${art.firstPage}-${art.lastPage} | ${art.doi} | ${slug.slice(0, 40)}...`);
      continue;
    }

    // Create corresponding author user if needed
    const corr = art.authors.find((a) => a.corresponding) ?? art.authors[0];
    const corrEmail = corr.email || `${corr.first.toLowerCase().replace(/[^a-z]/g, "")}@example.edu.ng`;
    let corrUser = await db.user.findUnique({ where: { email: corrEmail } });
    if (!corrUser) {
      corrUser = await db.user.create({
        data: {
          email: corrEmail,
          name: `${corr.first} ${corr.last}`,
          passwordHash,
          affiliation: corr.affiliation,
          title: corr.title || undefined,
          orcid: corr.orcid || undefined,
          roles: { create: [{ role: "AUTHOR" }] },
        },
      });
    }

    const pdfFilename = `${slug}.pdf`;
    const pdfBytes = await readFile(path.join(pdfDir, pdfFilename));

    const storedFile = await db.storedFile.create({
      data: {
        filename: pdfFilename,
        originalName: pdfFilename,
        mimeType: "application/pdf",
        sizeBytes: pdfBytes.length,
        kind: "TYPESET_PDF",
        uploadedById: admin.id,
        fileData: Buffer.from(pdfBytes),
      },
    });

    const received = new Date("2026-08-15");
    const accepted = new Date("2026-10-10");
    const published = new Date("2026-10-22");

    // Check if submission number j + 1 is free
    const existingSub = await db.submission.findUnique({ where: { number: j + 1 } });
    const subNumber = existingSub ? j + 100 : j + 1;

    const submission = await db.submission.create({
      data: {
        number: subNumber,
        title: art.title,
        abstract: art.abstract,
        keywordsCsv: art.keywords.join(", "),
        articleType: art.type,
        wordCount: 5500 + j * 150,
        status: "PUBLISHED",
        correspondingAuthorId: corrUser.id,
        guidelinesConfirmed: true,
        feeAcknowledged: true,
        paymentConfirmed: true,
        paymentConfirmedAt: accepted,
        paymentConfirmedById: editor.id,
        submittedAt: received,
        authors: {
          create: art.authors.map((a, idx) => ({
            name: formatAuthorName(a),
            email: a.email || `${a.first.toLowerCase().replace(/[^a-z]/g, "")}@example.edu.ng`,
            affiliation: a.affiliation,
            orcid: a.orcid || null,
            isCorresponding: !!a.corresponding,
            order: idx,
          })),
        },
        events: {
          create: [
            { type: "SUBMITTED", actorId: corrUser.id, createdAt: received },
            { type: "ACCEPTED", actorId: editor.id, createdAt: accepted },
            { type: "PUBLISHED", actorId: admin.id, createdAt: published },
          ],
        },
      },
    });

    const createdArticle = await db.article.create({
      data: {
        slug,
        issueId: issue.id,
        submissionId: submission.id,
        title: art.title,
        abstract: art.abstract,
        articleType: art.type,
        doi: art.doi,
        firstPage: art.firstPage,
        lastPage: art.lastPage,
        receivedDate: received,
        acceptedDate: accepted,
        publishedOnline: published,
        status: "PUBLISHED",
        pdfFileId: storedFile.id,
        viewsCount: 300 + ((j * 137) % 500),
        orderInIssue: j,
        authors: {
          create: art.authors.map((a, idx) => ({
            name: formatAuthorName(a),
            firstName: a.first,
            lastName: a.last,
            email: a.email || null,
            affiliation: a.affiliation,
            orcid: a.orcid || null,
            isCorresponding: !!a.corresponding,
            order: idx,
          })),
        },
        references: {
          create: art.references.map((text, idx) => ({ order: idx, text })),
        },
      },
    });

    for (const kw of art.keywords) {
      const kwSlug = slugify(kw);
      const keyword = await db.keyword.upsert({
        where: { slug: kwSlug },
        create: { slug: kwSlug, label: kw },
        update: {},
      });
      await db.articleKeyword.create({
        data: { articleId: createdArticle.id, keywordId: keyword.id },
      });
    }

    console.log(`  [${j + 1}/${REAL_ARTICLES.length}] Created new article: pp. ${art.firstPage}-${art.lastPage} | ${art.doi} | ${slug.slice(0, 40)}...`);
  }

  console.log("\nVerifying PostgreSQL article ordering:");
  const allDbArticles = await db.article.findMany({
    where: { status: "PUBLISHED" },
    orderBy: [{ firstPage: "asc" }, { orderInIssue: "asc" }],
  });

  for (let i = 0; i < allDbArticles.length; i++) {
    const a = allDbArticles[i];
    console.log(
      `  #${i + 1} (order=${a.orderInIssue}): pp. ${a.firstPage}-${a.lastPage} | ${a.doi} | ${a.title.slice(0, 55)}...`
    );
  }
  console.log(`\nTotal published articles in PostgreSQL: ${allDbArticles.length}`);
}

main()
  .catch((e) => {
    console.error("Error syncing to PostgreSQL:", e);
    process.exit(1);
  })
  .finally(() => db.$disconnect());

