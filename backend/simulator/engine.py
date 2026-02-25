"""EEG signal generation engine using NumPy."""

import numpy as np
from .conditions import CHANNELS, SAMPLE_RATE, CHUNK_SIZE


def _time(chunk_index: int) -> np.ndarray:
    """Absolute time axis for a chunk (in seconds)."""
    start = chunk_index * CHUNK_SIZE / SAMPLE_RATE
    return np.linspace(start, start + CHUNK_SIZE / SAMPLE_RATE, CHUNK_SIZE, endpoint=False)


def _sine(t: np.ndarray, freq: float, amp: float, phase: float = 0.0) -> np.ndarray:
    return amp * np.sin(2 * np.pi * freq * t + phase)


def _spike_wave(t: np.ndarray, freq: float, amp: float) -> np.ndarray:
    """Periodic spike-wave complex at `freq` Hz.

    Structure per period:
      - Spike: sharp positive transient occupying first 5% of period
      - Wave:  slow negative deflection occupying 5%–40% of period
      - Silent: remainder of period
    """
    period = 1.0 / freq
    phase_in_period = (t % period) / period  # normalised 0..1

    signal = np.zeros(len(t))

    # Spike — half-sine shape
    spike_mask = phase_in_period < 0.05
    signal[spike_mask] = amp * np.sin(np.pi * phase_in_period[spike_mask] / 0.05)

    # Wave — slow negative half-sine
    wave_mask = (phase_in_period >= 0.05) & (phase_in_period < 0.40)
    signal[wave_mask] = -amp * 0.5 * np.sin(
        np.pi * (phase_in_period[wave_mask] - 0.05) / 0.35
    )

    return signal


def generate_chunk(condition: str, chunk_index: int = 0) -> dict:
    """Generate one CHUNK_SIZE-sample chunk for the requested condition."""
    t = _time(chunk_index)
    rng = np.random.default_rng()  # unseeded → different noise every call
    data = {}
    seizure_phase = None  # populated only for the ictal condition

    if condition == "normal":
        for i, ch in enumerate(CHANNELS):
            phase = i * np.pi / 3
            # Strong posterior alpha; weaker frontal; some beta everywhere
            alpha_amp = 30 if ch in ("O1", "O2") else 15 if ch in ("C3", "C4") else 8
            sig = (
                _sine(t, 10.0, alpha_amp, phase)   # alpha 10 Hz
                + _sine(t, 22.0, 3.0, phase * 0.5)  # beta  22 Hz
                + rng.normal(0, 4, CHUNK_SIZE)        # background noise
            )
            data[ch] = sig.tolist()

    elif condition == "focal_epilepsy":
        sw = _spike_wave(t, 1.5, 80.0)  # ~1.5 Hz focal spikes
        for i, ch in enumerate(CHANNELS):
            phase = i * np.pi / 3
            base = _sine(t, 10.0, 10.0, phase) + rng.normal(0, 5, CHUNK_SIZE)
            if ch in ("Fp1", "Fp2"):
                sig = base + sw
            else:
                sig = base + rng.normal(0, 2, CHUNK_SIZE)
            data[ch] = sig.tolist()

    elif condition == "generalized_epilepsy":
        sw = _spike_wave(t, 3.0, 100.0)  # 3 Hz generalised spike-wave
        for ch in CHANNELS:
            sig = sw + rng.normal(0, 5, CHUNK_SIZE)
            data[ch] = sig.tolist()

    elif condition == "encephalopathy":
        for i, ch in enumerate(CHANNELS):
            phase = i * np.pi / 3
            sig = (
                _sine(t, 2.0, 40.0, phase)  # delta
                + _sine(t, 6.0, 20.0, phase)  # theta
                + rng.normal(0, 8, CHUNK_SIZE)
            )
            data[ch] = sig.tolist()

    elif condition == "focal_slowing":
        for i, ch in enumerate(CHANNELS):
            phase = i * np.pi / 3
            if ch in ("Fp1", "C3", "O1"):  # left hemisphere — slow
                sig = (
                    _sine(t, 2.0, 50.0, phase)
                    + _sine(t, 5.0, 20.0, phase)
                    + rng.normal(0, 8, CHUNK_SIZE)
                )
            else:  # right hemisphere — near-normal
                sig = (
                    _sine(t, 10.0, 20.0, phase)
                    + _sine(t, 20.0, 3.0, phase)
                    + rng.normal(0, 5, CHUNK_SIZE)
                )
            data[ch] = sig.tolist()

    elif condition == "sleep":
        # NREM Stage 3 — slow-wave sleep
        # High-amplitude delta + periodic sleep spindles (13 Hz Gaussian bursts every 6 s)
        spindle_period = 6.0          # seconds between spindle centres
        spindle_centre = spindle_period * 0.20   # spindle appears 1.2 s into each cycle
        spindle_sigma  = 0.28         # Gaussian width  (~0.7 s FWHM)

        for i, ch in enumerate(CHANNELS):
            phase = i * np.pi / 3

            # Dominant slow delta (0.5–2 Hz)
            delta = (
                _sine(t, 1.0, 70.0, phase)
                + _sine(t, 0.5, 30.0, phase * 0.6)
            )

            # Sleep spindles — stronger over central channels
            spindle_amp = 40.0 if ch in ("C3", "C4") else 25.0
            t_cycle     = t % spindle_period
            envelope    = np.exp(-0.5 * ((t_cycle - spindle_centre) / spindle_sigma) ** 2)
            spindles    = envelope * _sine(t, 13.0, spindle_amp, phase * 0.4)

            sig = delta + spindles + rng.normal(0, 5, CHUNK_SIZE)
            data[ch] = sig.tolist()

    elif condition == "ketamine":
        # Burst suppression — characteristic of deep ketamine anaesthesia
        # 4-second cycle: 1.5 s burst (37.5%) + 2.5 s suppression (62.5%)
        cycle_period    = 4.0
        burst_fraction  = 0.375   # fraction of cycle that is a burst

        t_cycle   = t % cycle_period
        phase_cyc = t_cycle / cycle_period

        # Smooth cosine taper envelope (0 → 1 → 0 within burst window)
        burst_env = np.where(
            phase_cyc < burst_fraction,
            0.5 * (1.0 - np.cos(2.0 * np.pi * phase_cyc / burst_fraction)),
            0.0,
        )

        for i, ch in enumerate(CHANNELS):
            phs = i * np.pi / 4

            # Burst content: slow delta + fast beta riding on it
            burst_sig = (
                _sine(t, 1.5, 60.0, phs)    # delta envelope of burst
                + _sine(t, 18.0, 22.0, phs)  # fast activity within burst
                + rng.normal(0, 15, CHUNK_SIZE)
            )
            # Suppression: almost flat — just residual biological noise
            suppression = rng.normal(0, 3, CHUNK_SIZE)

            sig = burst_env * burst_sig + (1.0 - burst_env) * suppression
            data[ch] = sig.tolist()

    elif condition == "ictal":
        # Evolving generalised tonic-clonic seizure — 32-second repeating cycle.
        #
        # Phase boundaries (seconds within cycle):
        #   Tonic      0 – 8   : 25 Hz, amplitude ramps 0 → 90 µV
        #   Clonic     8 – 22  : freq sweeps 20 → 3 Hz, spike-wave harmonics added
        #   Slow      22 – 28  : 2.5 Hz, amplitude ramps 90 → 0 µV
        #   Postictal 28 – 32  : near-suppression, slow decay
        #
        # Phase is the analytical integral of instantaneous frequency, ensuring
        # a phase-continuous (no jump) signal across chunk boundaries.
        SEIZURE_CYCLE = 32.0
        t_cyc = t % SEIZURE_CYCLE

        # Time elapsed inside each phase (clamped so formulas stay valid elsewhere)
        tau_c = np.clip(t_cyc - 8,  0.0, 14.0)   # time into clonic phase
        tau_s = np.clip(t_cyc - 22, 0.0,  6.0)   # time into slow phase
        tau_p = np.clip(t_cyc - 28, 0.0,  4.0)   # time into postictal phase

        # Cumulative phase per segment (2π × ∫f dt, analytically derived)
        # Tonic   : f = 25 Hz                  → phase = 2π·25·t_cyc
        # Clonic  : f = 20−17τ/14              → phase = 400π + 2π·(20τ − 17τ²/28)
        # Slow    : f = 2.5 Hz                 → phase = 722π + 2π·2.5·τ
        # Postictal: f = 1 Hz                  → phase = 752π + 2π·1·τ
        ph_tonic     = 2 * np.pi * 25.0 * t_cyc
        ph_clonic    = 400 * np.pi + 2 * np.pi * (20.0 * tau_c - 17.0 * tau_c**2 / 28.0)
        ph_slow      = 722 * np.pi + 2 * np.pi * 2.5 * tau_s
        ph_postictal = 752 * np.pi + 2 * np.pi * 1.0 * tau_p

        ictal_phase = np.where(t_cyc < 8,  ph_tonic,
                      np.where(t_cyc < 22, ph_clonic,
                      np.where(t_cyc < 28, ph_slow, ph_postictal)))

        # Amplitude envelope
        amp_env = np.where(
            t_cyc < 2,   90.0 * t_cyc / 2,                          # ramp up
            np.where(t_cyc < 22, 90.0,                               # sustained
            np.where(t_cyc < 28, 90.0 * (1.0 - (t_cyc - 22) / 6),  # ramp down
            6.0 * np.exp(-(t_cyc - 28)))))                           # postictal decay

        # Odd harmonics during clonic + slow phases → spike-like wave morphology
        in_clonic = (t_cyc >= 8) & (t_cyc < 28)
        harmonics = np.where(
            in_clonic,
            0.30 * np.sin(3 * ictal_phase) - 0.08 * np.sin(5 * ictal_phase),
            0.0,
        )

        for i, ch in enumerate(CHANNELS):
            # Small inter-channel propagation delay (~3 ms) — models spatial spread
            delay = i * 2 * np.pi * 0.003 * 25
            sig = (
                amp_env * (np.sin(ictal_phase + delay) + harmonics)
                + rng.normal(0, 4, CHUNK_SIZE)
            )
            data[ch] = sig.tolist()

        # Determine phase label from the first sample's position in the cycle
        t_start = float(t_cyc[0])
        seizure_phase = (
            "Tonic"       if t_start < 8  else
            "Clonic"      if t_start < 22 else
            "Termination" if t_start < 28 else
            "Postictal"
        )

    else:
        for ch in CHANNELS:
            data[ch] = rng.normal(0, 10, CHUNK_SIZE).tolist()

    result = {
        "channels": CHANNELS,
        "data": [data[ch] for ch in CHANNELS],
        "sample_rate": SAMPLE_RATE,
        "condition": condition,
        "chunk_index": chunk_index,
    }
    if seizure_phase:
        result["seizure_phase"] = seizure_phase
    return result
