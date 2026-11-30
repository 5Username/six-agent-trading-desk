export default function Home() {
  return (
    <main style={{ fontFamily: "system-ui", padding: "2rem", maxWidth: 900, margin: "0 auto" }}>
      <h1>Six-Agent Trading Desk</h1>
      <p style={{ color: "#666" }}>
        Monitoring dashboard (simulation / research mode only)
      </p>

      <section style={{ marginTop: "2rem", padding: "1.5rem", border: "1px solid #ddd", borderRadius: 8 }}>
        <h2>Status</h2>
        <ul>
          <li><strong>Mode:</strong> SIMULATION – live execution disabled</li>
          <li><strong>Missing:</strong> account equity, broker credentials, live data feed, operator confirm channel</li>
          <li><strong>Agents:</strong> Scout → Analyst → Skeptic → Risk → Executor → Logger</li>
        </ul>
      </section>

      <section style={{ marginTop: "1.5rem", padding: "1.5rem", border: "1px solid #ddd", borderRadius: 8 }}>
        <h2>How to run the desk</h2>
        <pre style={{ background: "#f4f4f4", padding: "1rem", borderRadius: 4, overflow: "auto" }}>
{`# From project root
python -m simulation.run_sim

# Or set real limits in config/operator_limits.py
# then wire a real data feed + broker (not included)`}
        </pre>
      </section>

      <section style={{ marginTop: "1.5rem", padding: "1.5rem", border: "1px solid #f5c6cb", borderRadius: 8, background: "#f8d7da" }}>
        <h2>Safety</h2>
        <p>
          This dashboard and the Python agents never place real trades.
          Risk may only reduce or block. No agent can approve its own work beyond its role.
          Kill switch activates on daily loss or max drawdown limits.
        </p>
      </section>

      <footer style={{ marginTop: "3rem", color: "#999", fontSize: 14 }}>
        Deploy this folder to Vercel. Point any future log API at the LOGGER output.
      </footer>
    </main>
  );
}
