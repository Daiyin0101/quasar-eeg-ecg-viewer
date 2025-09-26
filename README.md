# QUASAR Coding Screener — Scrollable Multichannel Plot (EEG + ECG)

Two ways to review:

### 1) Streamlit app (recommended)
    pip install -r requirements.txt
    streamlit run app_streamlit.py

**Sidebar controls:** EEG multiselect (+ presets), ECG unit toggle (**mV ↔ µV**), CM secondary axis toggle, per-channel normalization (`off | z-score | minmax`), time-window slider.  
**Interactivity:** pan/zoom, double-click to reset, **bottom range slider**, legend toggle.  
**Export:** interactive HTML, PNG (via `kaleido`), filtered CSV.

### 2) Standalone HTML
Open `plot.html` directly in a browser (no server needed). Pan/zoom + range slider work out of the box.

---

## Dataset handling
- Ignore lines starting with `#`; first non-comment row = headers.
- **EEG (µV):** Fz, Cz, P3, C3, F3, F4, C4, P4, Fp1, Fp2, T3, T4, T5, T6, O1, O2, F7, F8, A1, A2, Pz  
- **ECG (mV):** `X1:LEOG`, `X2:REOG`  
- **CM:** large-amplitude reference (not ECG). Plotted on the **secondary y-axis** (dashed) in the ECG subplot.  
- Ignored in parsing/plotting: `X3:`, `Trigger`, `Time_Offset`, `ADC_Status`, `ADC_Sequence`, `Event`, `Comments`.

---

## Design choices (EEG vs ECG scaling)
- Two stacked subplots (shared time):
  - **Top:** EEG in **µV**
  - **Bottom:** ECG in **mV** (toggle to µV) + **CM** on secondary y-axis (dashed)
- This keeps EEG readable next to higher-amplitude ECG/CM and makes clear CM is a reference, not ECG.
- Optional **per-channel normalization** (`z-score` / `minmax`) is for visualization only.

---

## Features
- Channel selection (+ EEG presets)  
- ECG unit conversion (**mV ↔ µV**)  
- CM secondary-axis toggle  
- Per-channel normalization  
- Time-window control  
- Exports: **HTML / PNG / filtered CSV**

---

## Screenshots
![Overview](assets/overview.png)

![Zoomed window](assets/zoom-in.png)

![Unit toggle (mV ↔ µV)](assets/unit-toggle.png)

---

## How to reproduce `plot.html` (optional)
    python plot_app.py --csv "EEG and ECG data_02_raw.csv" --out plot.html --ecg-unit mV

---

## AI Assistance
AI was used to accelerate scaffolding (CSV parsing boilerplate, Plotly/Streamlit setup) and to draft this README.  
All channel lists, unit/axis decisions, scaling, and exports were reviewed and finalized by the author to meet the screener goals.

---

## Future Work
- Visualization-only filters (band-pass / notch)  
- Bookmarks / annotations on time ranges  
- More presets (hemispheres / combinations)  
- Persist UI state; viewport snapshot export  
- Optional downsampling for very long recordings