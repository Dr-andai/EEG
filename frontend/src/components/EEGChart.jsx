import { useRef, useEffect } from 'react';

const SAMPLE_RATE    = 256;
const DISPLAY_SECONDS = 6;
const DISPLAY_SAMPLES = SAMPLE_RATE * DISPLAY_SECONDS;
const CHANNEL_HEIGHT  = 80;   // px per strip
const MAX_AMP         = 80;   // µV full-scale
const SIGNAL_COLOR    = '#00e5a0';
const BG_EVEN         = '#0f0f23';
const BG_ODD          = '#111128';
const GRID_COLOR      = '#222244';

export default function EEGChart({ latestChunk, channels, onLeadClick }) {
  const canvasRef = useRef(null);

  const stateRef = useRef({
    buffers: {},
    cursor: 0,
    lastRafTime: null,
  });

  // Reset buffers when channel list changes
  useEffect(() => {
    const s = stateRef.current;
    s.buffers = {};
    channels.forEach(ch => { s.buffers[ch] = []; });
    s.cursor = 0;
    s.lastRafTime = null;
  }, [channels]);

  // Append incoming chunk to buffers
  useEffect(() => {
    if (!latestChunk) return;
    const s = stateRef.current;
    latestChunk.channels.forEach((ch, i) => {
      if (!s.buffers[ch]) s.buffers[ch] = [];
      s.buffers[ch].push(...latestChunk.data[i]);
      const maxBuf = DISPLAY_SAMPLES * 3;
      if (s.buffers[ch].length > maxBuf) {
        s.buffers[ch] = s.buffers[ch].slice(-maxBuf * 2);
      }
    });
  }, [latestChunk]);

  // RAF animation loop — draws only on the canvas, labels are HTML
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    let rafId;

    const draw = (timestamp) => {
      const s = stateRef.current;

      if (s.lastRafTime !== null) {
        s.cursor += ((timestamp - s.lastRafTime) / 1000) * SAMPLE_RATE;
      }
      s.lastRafTime = timestamp;

      const bufLen = s.buffers[channels[0]]?.length ?? 0;
      s.cursor = Math.min(s.cursor, bufLen);

      const W = canvas.clientWidth || 900;
      const H = channels.length * CHANNEL_HEIGHT;
      if (canvas.width  !== W) canvas.width  = W;
      if (canvas.height !== H) canvas.height = H;

      ctx.fillStyle = BG_EVEN;
      ctx.fillRect(0, 0, W, H);

      const cursorEnd   = Math.floor(s.cursor);
      const cursorStart = Math.max(0, cursorEnd - DISPLAY_SAMPLES);
      const displayLen  = cursorEnd - cursorStart;

      channels.forEach((ch, ci) => {
        const buf      = s.buffers[ch] ?? [];
        const stripTop = ci * CHANNEL_HEIGHT;
        const centerY  = stripTop + CHANNEL_HEIGHT / 2;

        // Strip background
        ctx.fillStyle = ci % 2 === 0 ? BG_EVEN : BG_ODD;
        ctx.fillRect(0, stripTop, W, CHANNEL_HEIGHT);

        // Baseline dashed line
        ctx.strokeStyle = GRID_COLOR;
        ctx.lineWidth = 1;
        ctx.setLineDash([4, 6]);
        ctx.beginPath();
        ctx.moveTo(0, centerY);
        ctx.lineTo(W, centerY);
        ctx.stroke();
        ctx.setLineDash([]);

        // Strip top separator
        ctx.strokeStyle = GRID_COLOR;
        ctx.lineWidth = 1;
        ctx.beginPath();
        ctx.moveTo(0, stripTop);
        ctx.lineTo(W, stripTop);
        ctx.stroke();

        // EEG signal
        if (displayLen > 1 && buf.length >= cursorEnd) {
          const scaleY = (CHANNEL_HEIGHT * 0.40) / MAX_AMP;
          ctx.strokeStyle = SIGNAL_COLOR;
          ctx.lineWidth = 1.5;
          ctx.beginPath();
          for (let i = 0; i < displayLen; i++) {
            const x = (i / DISPLAY_SAMPLES) * W;
            const y = centerY - (buf[cursorStart + i] ?? 0) * scaleY;
            i === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y);
          }
          ctx.stroke();
        }
      });

      rafId = requestAnimationFrame(draw);
    };

    rafId = requestAnimationFrame(draw);
    return () => cancelAnimationFrame(rafId);
  }, [channels]);

  const totalH = channels.length * CHANNEL_HEIGHT;

  return (
    <div className="eeg-chart-row">
      {/* HTML label column — outside the canvas, no overlap */}
      <div className="eeg-label-col" style={{ height: totalH }}>
        {channels.map(ch => (
          <button
            key={ch}
            className="eeg-lead-btn"
            style={{ height: CHANNEL_HEIGHT }}
            onClick={() => onLeadClick?.(ch)}
            title={`Click for ${ch} electrode info`}
          >
            {ch}
          </button>
        ))}
      </div>

      {/* Canvas takes all remaining width */}
      <canvas
        ref={canvasRef}
        style={{ flex: 1, minWidth: 0, height: totalH, display: 'block' }}
      />
    </div>
  );
}
