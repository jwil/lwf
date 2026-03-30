type Props = {
  message: string | null;
  onClose: () => void;
};

export function ErrorModal({ message, onClose }: Props) {
  if (!message) {
    return null;
  }

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal-card" onClick={(event) => event.stopPropagation()}>
        <div className="section-heading">
          <h2>Error Details</h2>
          <button type="button" className="secondary" onClick={onClose}>
            Close
          </button>
        </div>
        <pre className="status-raw">{message}</pre>
      </div>
    </div>
  );
}
