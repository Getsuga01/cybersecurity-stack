import { NextResponse } from "next/server";
import { promises as fs } from "fs";
import path from "path";

interface NucleiResult {
  "template-id": string;
  info: {
    name: string;
    severity: string;
    description?: string;
  };
  host: string;
  matcher: string;
  timestamp: string;
  extractedResults?: string[];
}

export async function GET() {
  const resultsDir = process.env.RESULTS_DIR || path.join(process.cwd(), "..", "vulnscan", "results");

  try {
    const files = await fs.readdir(resultsDir);
    const jsonFiles = files.filter((f) => f.endsWith(".json"));

    const vulns = [];
    for (const file of jsonFiles) {
      const fullPath = path.join(resultsDir, file);
      const content = await fs.readFile(fullPath, "utf-8");
      // Cada linha do JSON do Nuclei é um objeto JSON separado (NDJSON) ou um array
      const lines = content.trim().split("\n").filter(Boolean);
      for (const line of lines) {
        try {
          const r: NucleiResult = JSON.parse(line);
          vulns.push({
            id: `${r["template-id"]}-${r.host}-${r.timestamp}`,
            name: r.info.name || "Sem nome",
            severity: r.info.severity || "low",
            target: r.host,
            template: r["template-id"],
            matched_at: r.timestamp,
            description: r.info.description,
          });
        } catch {
          // ignora linhas inválidas
        }
      }
    }

    // ordena: críticas primeiro, depois por data desc
    const sevOrder: Record<string, number> = { critical: 0, high: 1, medium: 2, low: 3 };
    vulns.sort((a, b) => {
      const sa = sevOrder[a.severity] ?? 99;
      const sb = sevOrder[b.severity] ?? 99;
      if (sa !== sb) return sa - sb;
      return b.matched_at.localeCompare(a.matched_at);
    });

    return NextResponse.json({ vulns, count: vulns.length });
  } catch {
    // Diretório não existe ainda (sem scans executados)
    return NextResponse.json({ vulns: [], count: 0 });
  }
}
