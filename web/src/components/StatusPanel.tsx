type Props = {
  version: string;
  status: string;
  rawData: string;
};

export function StatusPanel({ version, status, rawData }: Props) {
  return (
    <section className="status-panel card">
      <div className="section-heading">
        <h2>Status</h2>
        <span className="version-badge">v{version}</span>
      </div>
      <p className="status-copy">{status}</p>
      <pre className="status-raw">{rawData}</pre>
    </section>
  );
}
