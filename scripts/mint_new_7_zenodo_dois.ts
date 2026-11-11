import {
  depositAndMintZenodoDoi,
  getZenodoConfig,
  testZenodoConnection,
} from "../src/lib/zenodo";
import { formatAuthorName } from "../src/lib/author-name";
import { readFile, writeFile } from "node:fs/promises";
import path from "node:path";
import { existsSync } from "node:fs";

async function main() {
  console.log("==========================================================");
  console.log("  UNILAG Communication Review — Minting Zenodo DOIs for Articles 11–17");
  console.log("==========================================================\n");

  const config = await getZenodoConfig();
  if (!config.accessToken) {
    console.error("❌ ERROR: No Zenodo Access Token found.");
    process.exit(1);
  }

  console.log(`Connecting to Zenodo (${config.isSandbox ? "Sandbox" : "Production"})...`);
  const test = await testZenodoConnection(config);
  if (!test.ok) {
    console.error(`❌ Connection failed: ${test.message}\n`);
    process.exit(1);
  }
  console.log(`✅ ${test.message}\n`);

  const jsonPath = path.resolve(process.cwd(), "data/real-articles.json");
  const rawJson = await readFile(jsonPath, "utf-8");
  const articles = JSON.parse(rawJson);

  const updatedDoisPath = path.resolve(process.cwd(), "data/zenodo_updated_dois.json");
  let updatedDoisList: any[] = [];
  if (existsSync(updatedDoisPath)) {
    updatedDoisList = JSON.parse(await readFile(updatedDoisPath, "utf-8"));
  }

  let mintedCount = 0;

  for (let i = 0; i < articles.length; i++) {
    const art = articles[i];
    // Only mint for articles whose DOI is still pending (Articles 11–17)
    if (!art.doi || !art.doi.startsWith("10.5281/zenodo.pending_")) {
      console.log(`[${i + 1}/${articles.length}] Skipping (already has official DOI ${art.doi}): "${art.title.slice(0, 50)}..."`);
      continue;
    }

    console.log(`\n[${i + 1}/${articles.length}] Minting DOI for: "${art.title}" (pp. ${art.firstPage}-${art.lastPage})`);
    const pdfFilename = `${art.slug}.pdf`;
    const pdfPath = path.resolve(
      process.cwd(),
      process.env.UPLOADS_DIR ?? "./uploads",
      "published",
      pdfFilename
    );

    if (!existsSync(pdfPath)) {
      console.error(`  ❌ ERROR: PDF not found at ${pdfPath}`);
      process.exit(1);
    }

    const pdfBuffer = await readFile(pdfPath);

    const res = await depositAndMintZenodoDoi({
      slug: art.slug,
      title: art.title,
      abstract: art.abstract,
      authors: art.authors.map((a: any) => ({
        name: a.name || `${a.firstName || a.first || ""} ${a.lastName || a.last || ""}`.trim(),
        affiliation: a.affiliation,
        orcid: a.orcid || null,
      })),
      keywords: art.keywords,
      volumeNumber: 9,
      issueNumber: 2,
      volumeYear: 2026,
      firstPage: art.firstPage,
      lastPage: art.lastPage,
      pdfBuffer,
      pdfFilename,
      publishImmediately: true,
    });

    if (res.success && res.doi) {
      console.log(`  ✅ SUCCESS! Minted Official DOI: ${res.doi}`);
      console.log(`     Resolving URL: ${res.doiUrl}`);
      console.log(`     Zenodo Record: ${res.recordUrl}`);

      art.doi = res.doi;
      mintedCount++;

      // Save immediately after each mint so no progress is lost
      await writeFile(jsonPath, JSON.stringify(articles, null, 2), "utf-8");

      const recId = res.recordId || res.doi.split(".").pop();
      updatedDoisList.push({
        index: i + 1,
        new_id: String(recId),
        new_doi: res.doi,
        slug: art.slug,
      });
      await writeFile(updatedDoisPath, JSON.stringify(updatedDoisList, null, 2), "utf-8");
    } else {
      console.error(`  ❌ Failed to mint DOI for Article ${i + 1}: ${res.error}`);
      process.exit(1);
    }

    // Gentle rate limit delay between Zenodo API calls
    await new Promise((r) => setTimeout(r, 1200));
  }

  console.log(`\n==========================================================`);
  console.log(`Successfully minted ${mintedCount} new official Zenodo DOIs!`);
  console.log(`==========================================================\n`);
}

main().catch((err) => {
  console.error("Fatal error:", err);
  process.exit(1);
});
