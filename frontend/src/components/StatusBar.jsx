export default function StatusBar({ status, conditionInfo }) {
  const label = {
    connected: 'Connected',
    connecting: 'Connecting…',
    disconnected: 'Disconnected — retrying in 3s',
  }[status] ?? status;

  return (
    <div className={`status-bar status-${status}`}>
      <span className="status-dot" />
      <span className="status-label">{label}</span>
      {conditionInfo && status === 'connected' && (
        <span className="status-condition">
          Active pattern:&nbsp;
          <strong style={{ color: conditionInfo.color }}>{conditionInfo.name}</strong>
        </span>
      )}
    </div>
  );
}
