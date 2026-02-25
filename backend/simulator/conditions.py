CHANNELS = ["Fp1", "Fp2", "C3", "C4", "O1", "O2"]
SAMPLE_RATE = 256  # Hz
CHUNK_SIZE = SAMPLE_RATE  # 1 second per chunk

CONDITIONS = {
    "normal": {
        "name": "Normal EEG",
        "description": (
            "Normal waking EEG with posterior alpha rhythm (8–12 Hz). "
            "Alpha is most prominent over occipital regions (O1, O2). "
            "Low-amplitude beta activity present frontally."
        ),
        "color": "#4CAF50",
    },
    "focal_epilepsy": {
        "name": "Focal Epilepsy",
        "description": (
            "Temporal/frontal lobe epilepsy with periodic spike-and-wave "
            "discharges (~1.5 Hz) maximal over Fp1 and Fp2. "
            "Background activity relatively preserved in other channels."
        ),
        "color": "#F44336",
    },
    "generalized_epilepsy": {
        "name": "Generalized Epilepsy",
        "description": (
            "Classic 3 Hz generalized spike-wave complexes occurring "
            "synchronously across all channels — hallmark of absence epilepsy. "
            "No focal predominance."
        ),
        "color": "#FF9800",
    },
    "encephalopathy": {
        "name": "Encephalopathy",
        "description": (
            "Diffuse cerebral dysfunction with generalized slowing. "
            "Delta (1–4 Hz) and theta (4–8 Hz) replace normal alpha. "
            "Seen in metabolic disturbances, toxicity, or severe systemic illness."
        ),
        "color": "#9C27B0",
    },
    "focal_slowing": {
        "name": "Focal Slowing",
        "description": (
            "Unilateral delta/theta slowing over the left hemisphere "
            "(Fp1, C3, O1), suggesting a structural lesion such as stroke or tumor. "
            "Right hemisphere retains near-normal alpha activity."
        ),
        "color": "#2196F3",
    },
    "sleep": {
        "name": "Slow-Wave Sleep",
        "description": (
            "NREM Stage 3 (deep sleep): high-amplitude delta waves (0.5–2 Hz, >75 µV) "
            "dominate all channels. Periodic sleep spindles (12–14 Hz bursts, ~1 s duration) "
            "emerge every ~6 seconds, most prominent over central regions (C3, C4)."
        ),
        "color": "#00BCD4",
    },
    "ketamine": {
        "name": "Ketamine Anaesthesia",
        "description": (
            "General anaesthesia with ketamine at surgical doses produces burst suppression: "
            "alternating periods of high-amplitude mixed-frequency bursts (~1.5 s) "
            "and near-isoelectric suppression (~2.5 s). "
            "Depth of anaesthesia correlates with suppression ratio."
        ),
        "color": "#E91E63",
    },
    "ictal": {
        "name": "Seizure (Ictal)",
        "description": (
            "Evolving generalised tonic-clonic seizure — the hallmark of ictal activity "
            "is evolution of frequency, amplitude, and morphology over time. "
            "Tonic phase (0–8 s): high-frequency 25 Hz rhythmic discharge with building amplitude. "
            "Clonic phase (8–22 s): frequency decelerates 20 → 3 Hz with spike-wave morphology. "
            "Termination (22–28 s): slowing 2.5 Hz spike-waves with decreasing amplitude. "
            "Postictal (28–32 s): near-suppression before the cycle repeats."
        ),
        "color": "#FF5722",
    },
}
