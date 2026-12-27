import { NextResponse } from "next/server";

interface Alert {
  id: string;
  rule: string;
  severity: string;
  agent: string;
  file?: string;
  occurred_at: string;
  description?: string;
}

// Endpoint que lê alertas do Wazuh Manager. Como o Wazuh expõe uma API REST,
// esta rota consome WAZUH_API_URL quando disponível; caso contrário, retorna
// uma lista vazia (dashboard ainda útil sem Wazuh rodando).
export async function GET() {
  const wazuhApiUrl = process.env.WAZUH_API_URL;

  if (!wazuhApiUrl) {
    return NextResponse.json({ alerts: [], count: 0 });
  }

  try {
    const res = await fetch(`${wazuhApiUrl}/alerts`, {
      headers: {
        Authorization: `Basic ${Buffer.from("admin:admin").toString("base64")}`,
      },
      // next.js server-side fetch não suporta signal/cancel facilmente; timeout via AbortController
      signal: AbortSignal.timeout(5000),
    });
    if (!res.ok) {
      return NextResponse.json({ alerts: [], count: 0 });
    }
    const data = await res.json();
    const alerts: Alert[] = (data.data || []).map((a: any) => ({
      id: a.id || "",
      rule: a.rule?.groups?.join(", ") || a.rule?.description || "Regra Wazuh",
      severity: (a.rule?.level ?? 0) >= 12 ? "critical" : a.rule?.level >= 10 ? "high" : a.rule?.level >= 7 ? "medium" : "low",
      agent: a.agent?.name || "desconhecido",
      file: a.file || a.location || "",
      occurred_at: a.timestamp || new Date().toISOString(),
      description: a.full_log || a.description,
    }));
    return NextResponse.json({ alerts, count: alerts.length });
  } catch {
    return NextResponse.json({ alerts: [], count: 0 });
  }
}
