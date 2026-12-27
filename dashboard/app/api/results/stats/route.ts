import { NextResponse } from "next/server";
import { promises as fs } from "fs";
import path from "path";

export async function GET() {
  const resultsDir = process.env.RESULTS_DIR || path.join(process.cwd(), "..", "vulnscan", "results");

  const stats = { critical: 0, high: 0, medium: 0, low: 0 };

  try {
    const files = await fs.readdir(resultsDir);
    const jsonFiles = files.filter((f) => f.endsWith(".json"));

    for (const file of jsonFiles) {
      const fullPath = path.join(resultsDir, file);
      const content = await fs.readFile(fullPath, "utf-8");
      const lines = content.trim().split("\n").filter(Boolean);
      for (const line of lines) {
        try {
          const r = JSON.parse(line);
          const sev = (r.info?.severity || "low").toLowerCase();
          if (sev in stats) {
            stats[sev as keyof typeof stats] += 1;
          }
        } catch {
          // ignora
        }
      }
    }
  } catch {
    // diretório não existe
  }

  return NextResponse.json(stats);
}
