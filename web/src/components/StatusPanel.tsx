type Props = {
  status: string;
  rawData: string;
};

export function StatusPanel({ status, rawData }: Props) {
  return (
    <section className="status-panel card">
      <div className="section-heading">
        <h2>Debug</h2>
      </div>
      <p className="status-copy">{status}</p>
      <pre className="status-raw">{rawData}</pre>
    </section>
  );
}
