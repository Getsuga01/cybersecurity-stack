import { useEffect, useState } from "react";

interface Alert {
  id: string;
  rule: string;
  severity: string;
  agent: string;
  file?: string;
  occurred_at: string;
  description?: string;
}

export function AlertTable() {
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function load() {
      try {
        const res = await fetch("/api/alerts");
        if (res.ok) {
          const data = await res.json();
          setAlerts(data.alerts || []);
        }
      } catch {
        // silencioso
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  if (loading) return <div className="card p-4 text-muted">Carregando alertas...</div>;
  if (alerts.length === 0) {
    return (
      <div className="card p-6 text-center text-muted">
        Nenhum alerta de integridade no momento. Configure o agente Wazuh e aguarde eventos do Syscheck.
      </div>
    );
  }

  return (
    <div className="card overflow-hidden">
      <table className="table">
        <thead>
          <tr>
            <th>Severidade</th>
            <th>Regra</th>
            <th>Agente</th>
            <th>Arquivo</th>
            <th>Ocorrido em</th>
          </tr>
        </thead>
        <tbody>
          {alerts.slice(0, 50).map((a) => (
            <tr key={a.id}>
              <td>
                <span className={`badge badge-${a.severity.toLowerCase()}`}>
                  {a.severity}
                </span>
              </td>
              <td className="font-mono text-sm">{a.rule}</td>
              <td className="text-sm">{a.agent}</td>
              <td className="text-sm">{a.file || "-"}</td>
              <td className="text-xs text-muted">{a.occurred_at}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
