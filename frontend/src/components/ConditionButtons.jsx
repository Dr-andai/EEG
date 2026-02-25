export default function ConditionButtons({ conditions, activeCondition, onSelect, disabled }) {
  return (
    <div className="condition-buttons">
      {Object.entries(conditions).map(([key, info]) => (
        <button
          key={key}
          disabled={disabled}
          className={`condition-btn ${activeCondition === key ? 'active' : ''}`}
          style={{ '--ccolor': info.color }}
          onClick={() => onSelect(key)}
          title={info.description}
        >
          <span className="ccolor-dot" />
          {info.name}
        </button>
      ))}
    </div>
  );
}
