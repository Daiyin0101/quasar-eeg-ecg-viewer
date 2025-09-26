from io import StringIO
from pathlib import Path
import pandas as pd

EEG_CHANNELS = [
    "Fz","Cz","P3","C3","F3","F4","C4","P4","Fp1","Fp2","T3","T4","T5","T6",
    "O1","O2","F7","F8","A1","A2","Pz"
]
ECG_CHANNELS = ["X1:LEOG", "X2:REOG"]  # mV
CM_COL = "CM"
IGNORE_COLS = {"X3:", "Trigger", "Time_Offset", "ADC_Status", "ADC_Sequence", "Event", "Comments"}

EEG_GROUPS = {
    "Frontal": ["F7","F8","F3","F4","Fz","Fp1","Fp2"],
    "Central": ["C3","C4","Cz"],
    "Parietal": ["P3","P4","Pz"],
    "Temporal": ["T3","T4","T5","T6"],
    "Occipital": ["O1","O2"],
    "A (Ears)": ["A1","A2"],
}

def read_quasar_csv(csv_path: str | Path) -> pd.DataFrame:
    p = Path(csv_path)
    with open(p, "r", encoding="utf-8", errors="ignore") as f:
        lines = [line for line in f if not line.lstrip().startswith("#")]
    df = pd.read_csv(StringIO("".join(lines)))
    return df

def keep_relevant_columns(df: pd.DataFrame) -> pd.DataFrame:
    cols = set(df.columns)
    keep = ["Time"] + [c for c in EEG_CHANNELS if c in cols] + \
           [c for c in ECG_CHANNELS if c in cols] + ([CM_COL] if CM_COL in cols else [])
    return df[keep]

def apply_unit_and_norm(df: pd.DataFrame, eeg_sel: list[str], ecg_sel: list[str],
                        ecg_unit: str, norm_mode: str) -> pd.DataFrame:
    out = df.copy()
    # ECG unit conversion mV -> µV if needed
    if ecg_unit.lower() in ("µv", "uv"):
        for ch in ecg_sel:
            if ch in out.columns:
                out[ch] = out[ch] * 1000.0
    # normalization (per-channel)
    if norm_mode.lower() == "z-score":
        for ch in eeg_sel + ecg_sel:
            if ch in out.columns:
                s = out[ch]
                std = s.std()
                if std and std != 0:
                    out[ch] = (s - s.mean()) / std
    elif norm_mode.lower() == "minmax":
        for ch in eeg_sel + ecg_sel:
            if ch in out.columns:
                s = out[ch]
                mn, mx = s.min(), s.max()
                if mx > mn:
                    out[ch] = (s - mn) / (mx - mn)
    return out

def clamp_time(df: pd.DataFrame, tmin: float | None, tmax: float | None) -> pd.DataFrame:
    if tmin is None and tmax is None:
        return df
    out = df
    if tmin is not None:
        out = out[out["Time"] >= tmin]
    if tmax is not None:
        out = out[out["Time"] <= tmax]
    return out
