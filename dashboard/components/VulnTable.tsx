import { useEffect, useState } from "react";

interface Vuln {
  id: string;
  name: string;
  severity: string;
  target: string;
  template: string;
  matched_at: string;
  description?: string;
}

export function VulnTable() {
  const [vulns, setVulns] = useState<Vuln[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function load() {
      try {
        const res = await fetch("/api/results");
        if (res.ok) {
          const data = await res.json();
          setVulns(data.vulns || []);
        }
      } catch {
        // silencioso
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  if (loading) return <div className="card p-4 text-muted">Carregando vulnerabilidades...</div>;
  if (vulns.length === 0) {
    return (
      <div className="card p-6 text-center text-muted">
        Nenhuma vulnerabilidade encontrada. Execute um scan: <br />
        <code className="text-sm">./vulnscan/nuclei/scan.sh -t targets.txt -d templates/</code>
      </div>
    );
  }

  return (
    <div className="card overflow-hidden">
      <table className="table">
        <thead>
          <tr>
            <th>Severidade</th>
            <th>Nome</th>
            <th>Alvo</th>
            <th>Template</th>
            <th>Detectado em</th>
          </tr>
        </thead>
        <tbody>
          {vulns.slice(0, 50).map((v) => (
            <tr key={v.id}>
              <td>
                <span className={`badge badge-${v.severity.toLowerCase()}`}>
                  {v.severity}
                </span>
              </td>
              <td className="font-mono text-sm">{v.name}</td>
              <td className="text-sm">{v.target}</td>
              <td className="text-sm text-muted">{v.template}</td>
              <td className="text-xs text-muted">{v.matched_at}</td>
            </tr>
          ))}
        </tbody>
      </table>
      {vulns.length > 50 && (
        <p className="text-xs text-muted mt-2 px-3">
          Exibindo 50 de {vulns.length} resultados.
        </p>
      )}
    </div>
  );
}
