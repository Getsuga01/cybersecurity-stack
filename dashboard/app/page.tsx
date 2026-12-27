import { SeverityStats } from "@/components/SeverityStats";
import { VulnTable } from "@/components/VulnTable";
import { AlertTable } from "@/components/AlertTable";

export default function Home() {
  return (
    <main className="max-w-6xl mx-auto px-6 py-8">
      <header className="mb-8">
        <h1 className="text-2xl font-bold tracking-tight">Cybersecurity Dashboard</h1>
        <p className="text-muted mt-2">
          Visão unificada de vulnerabilidades (VulnScan / Nuclei) e alertas de integridade (IntegrityGuard / Wazuh)
        </p>
      </header>

      <SeverityStats />

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mt-8">
        <section className="card">
          <h2 className="font-semibold mb-4 flex items-center gap-2">
            <span>🔍</span> Vulnerabilidades (Nuclei)
          </h2>
          <VulnTable />
        </section>
        <section className="card">
          <h2 className="font-semibold mb-4 flex items-center gap-2">
            <span>🛡️</span> Alertas de Integridade (Wazuh)
          </h2>
          <AlertTable />
        </section>
      </div>

      <footer className="mt-8 pt-6 border-t border-color-border text-muted text-sm">
        Cybersecurity Stack — Portfólio. Apenas para uso em alvos autorizados.
      </footer>
    </main>
  );
}
