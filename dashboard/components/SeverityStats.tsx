import { useEffect, useState } from "react";

type Severity = "critical" | "high" | "medium" | "low";

interface Stat {
  label: string;
  value: number;
  color: string;
  badgeClass: string;
}

const SEVERITY_STATS: Record<Severity, Stat> = {
  critical: { label: "Crítica", value: 0, color: "#ef4444", badgeClass: "badge-critical" },
  high: { label: "Alta", value: 0, color: "#f97316", badgeClass: "badge-high" },
  medium: { label: "Média", value: 0, color: "#eab308", badgeClass: "badge-medium" },
  low: { label: "Baixa", value: 0, color: "#22c55e", badgeClass: "badge-low" },
};

export function SeverityStats() {
  const [stats, setStats] = useState<Record<Severity, number>>({
    critical: 0,
    high: 0,
    medium: 0,
    low: 0,
  });

  useEffect(() => {
    async function load() {
      try {
        const res = await fetch("/api/results/stats");
        if (res.ok) {
          const data = await res.json();
          setStats((prev) => ({ ...prev, ...data }));
        }
      } catch {
        // silencioso: dados em branco se API não estiver rodando
      }
    }
    load();
  }, []);

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
      {Object.entries(stats).map(([sev, value]) => {
        const s = SEVERITY_STATS[sev as Severity];
        return (
          <div
            key={sev}
            className="card flex items-center gap-4 p-4"
          >
            <div className={`w-10 h-10 rounded-full flex items-center justify-center ${s.color} text-white shadow-lg`}>
              {value > 0 ? "⚠" : "✓"}
            </div>
            <div>
              <div className="text-sm font-semibold">{s.label}</div>
              <div className={`text-2xl font-bold ${s.color}`}>{value}</div>
            </div>
          </div>
        );
      })}
    </div>
  );
}
