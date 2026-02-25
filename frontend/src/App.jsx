import { useState, useEffect } from 'react';
import { useWebSocket } from './hooks/useWebSocket';
import EEGChart from './components/EEGChart';
import ConditionButtons from './components/ConditionButtons';
import StatusBar from './components/StatusBar';

const CHANNELS = ['Fp1', 'Fp2', 'C3', 'C4', 'O1', 'O2'];

const PHASE_COLORS = {
  Tonic:       '#FF9800',
  Clonic:      '#F44336',
  Termination: '#FFC107',
  Postictal:   '#78909C',
};

const LEAD_INFO = {
  Fp1: {
    name: 'Fp1 — Left Frontopolar',
    region: 'Left prefrontal cortex',
    description:
      'Records from the left frontopolar region. Highly sensitive to eye-blink and ' +
      'vertical eye-movement artifacts (EOG). Useful for detecting frontal lobe seizure ' +
      'onset and monitoring frontal delta slowing in encephalopathy.',
  },
  Fp2: {
    name: 'Fp2 — Right Frontopolar',
    region: 'Right prefrontal cortex',
    description:
      'Mirror electrode of Fp1 over the right hemisphere. Asymmetry between Fp1 and Fp2 ' +
      'can lateralise frontal pathology. Asymmetric blink artifact distinguishes lateral ' +
      'eye movements from true frontal slowing.',
  },
  C3: {
    name: 'C3 — Left Central',
    region: 'Left primary sensorimotor cortex (hand/arm area)',
    description:
      'Overlies the left primary motor and somatosensory cortex. Key electrode for focal ' +
      'motor seizure detection. During NREM sleep, sleep spindles and K-complexes are ' +
      'maximal over central electrodes.',
  },
  C4: {
    name: 'C4 — Right Central',
    region: 'Right primary sensorimotor cortex (hand/arm area)',
    description:
      'Mirror of C3 over the right hemisphere. C3–C4 amplitude asymmetry in sleep ' +
      'spindles or ictal discharges helps lateralise pathology to one hemisphere.',
  },
  O1: {
    name: 'O1 — Left Occipital',
    region: 'Left primary visual cortex',
    description:
      'Primary site of the posterior alpha rhythm (8–12 Hz), most prominent with eyes ' +
      'closed in relaxed wakefulness. Attenuation or loss of alpha here suggests left ' +
      'occipital or posterior cortex dysfunction.',
  },
  O2: {
    name: 'O2 — Right Occipital',
    region: 'Right primary visual cortex',
    description:
      'Mirror of O1 over the right visual cortex. Persistent alpha asymmetry between ' +
      'O1 and O2 can indicate unilateral occipital pathology. Together with O1 it forms ' +
      'the basis of posterior dominant rhythm assessment.',
  },
};

export default function App() {
  const [conditions, setConditions] = useState({});
  const [activeCondition, setActiveCondition] = useState('normal');
  const [isPaused, setIsPaused] = useState(false);
  const [selectedLead, setSelectedLead] = useState(null);
  const [displayChunk, setDisplayChunk] = useState(null);

  const { status, latestChunk, sendCondition } = useWebSocket();

  useEffect(() => {
    fetch('http://localhost:8000/conditions')
      .then(r => r.json())
      .then(setConditions)
      .catch(() => {});
  }, []);

  useEffect(() => {
    if (!isPaused && latestChunk) setDisplayChunk(latestChunk);
  }, [latestChunk, isPaused]);

  const handleConditionSelect = (key) => {
    setActiveCondition(key);
    sendCondition(key);
  };

  // Toggle: clicking the same lead closes the panel
  const handleLeadClick = (ch) => {
    setSelectedLead(prev => prev === ch ? null : ch);
  };

  const conditionInfo = conditions[activeCondition];
  const leadInfo = selectedLead ? LEAD_INFO[selectedLead] : null;

  return (
    <div className="app">
      <header className="app-header">
        <div className="header-title">
          <h1>EEG Simulator</h1>
          <p className="subtitle">Educational EEG Pattern Recognition Tool</p>
        </div>
      </header>

      <StatusBar status={status} conditionInfo={conditionInfo} />

      <main className="main-content">
        <section className="controls-row">
          <ConditionButtons
            conditions={conditions}
            activeCondition={activeCondition}
            onSelect={handleConditionSelect}
            disabled={status !== 'connected'}
          />
          <button
            className={`pause-btn ${isPaused ? 'paused' : ''}`}
            onClick={() => setIsPaused(p => !p)}
          >
            {isPaused ? '▶ Resume' : '⏸ Pause'}
          </button>
        </section>

        <div className="chart-wrapper">
          {/* Time axis — spacer aligns tick marks with the canvas area */}
          <div className="time-axis">
            <div className="time-axis-spacer" />
            <div className="time-marks">
              {Array.from({ length: 7 }, (_, i) => (
                <span key={i} style={{ left: `${(i / 6) * 100}%` }}>
                  {i === 0 ? '' : `-${6 - i}s`}
                </span>
              ))}
              <span style={{ left: '100%' }}>now</span>
            </div>
          </div>

          {activeCondition === 'ictal' && displayChunk?.seizure_phase && (
            <div
              className="seizure-phase-badge"
              style={{ '--phase-color': PHASE_COLORS[displayChunk.seizure_phase] }}
            >
              <span className="seizure-phase-dot" />
              {displayChunk.seizure_phase}
            </div>
          )}

          <EEGChart
            latestChunk={displayChunk}
            channels={CHANNELS}
            onLeadClick={handleLeadClick}
          />
        </div>

        {/* Lead info panel */}
        {leadInfo && (
          <div className="lead-info-panel">
            <div className="lead-info-header">
              <span className="lead-info-name">{leadInfo.name}</span>
              <button className="lead-info-close" onClick={() => setSelectedLead(null)}>
                ×
              </button>
            </div>
            <div className="lead-info-region">{leadInfo.region}</div>
            <p className="lead-info-desc">{leadInfo.description}</p>
          </div>
        )}

        {conditionInfo && (
          <div className="condition-info" style={{ borderLeftColor: conditionInfo.color }}>
            <h3 style={{ color: conditionInfo.color }}>{conditionInfo.name}</h3>
            <p>{conditionInfo.description}</p>
          </div>
        )}

        <footer className="app-footer">
          <strong>Educational tool only — not for clinical diagnosis.</strong>
          &nbsp;Simulated waveforms illustrate characteristic EEG patterns.
        </footer>
      </main>
    </div>
  );
}
