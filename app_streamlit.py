import io
import pandas as pd
import streamlit as st
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from utils_data import (
    read_quasar_csv, keep_relevant_columns, EEG_CHANNELS, ECG_CHANNELS, CM_COL,
    EEG_GROUPS, apply_unit_and_norm, clamp_time
)

st.set_page_config(page_title="QUASAR EEG+ECG Viewer", layout="wide")
st.title("QUASAR Coding Screener — Scrollable Multichannel Plot (EEG + ECG)")

with st.sidebar:
    st.header("Data & Controls")
    csv_path = st.text_input("CSV path", value="EEG and ECG data_02_raw.csv")
    df = read_quasar_csv(csv_path)
    df = keep_relevant_columns(df)
    tmin_global, tmax_global = float(df["Time"].min()), float(df["Time"].max())

    with st.expander("EEG channel presets"):
        preset = st.selectbox("Preset", ["(None)"] + list(EEG_GROUPS.keys()))
    avail_eeg = [c for c in EEG_CHANNELS if c in df.columns]
    default_eeg = EEG_GROUPS.get(preset, avail_eeg[:8]) if preset != "(None)" else avail_eeg[:8]
    eeg_sel = st.multiselect("EEG channels (µV)", options=avail_eeg, default=[c for c in default_eeg if c in avail_eeg])

    avail_ecg = [c for c in ECG_CHANNELS if c in df.columns]
    ecg_sel = st.multiselect("ECG channels", options=avail_ecg, default=avail_ecg)

    ecg_unit = st.radio("ECG unit", ["mV","µV"], horizontal=True)
    show_cm = st.checkbox("Show CM on secondary axis", value=(CM_COL in df.columns))
    norm_mode = st.radio("Normalization (per-channel)", ["off","z-score","minmax"], index=0, help="Visualization only.")

    st.markdown("**Time window (for export & initial view)**")
    step = (tmax_global - tmin_global)/200.0 if (tmax_global - tmin_global) > 0 else 0.1
    tw = st.slider("Select time range (seconds)", min_value=tmin_global, max_value=tmax_global,
                   value=(tmin_global, tmax_global), step=step)

df_win = clamp_time(df, tw[0], tw[1])
df_use = apply_unit_and_norm(df_win, eeg_sel, ecg_sel, ecg_unit, norm_mode)

fig = make_subplots(
    rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.08,
    specs=[[{}],[{"secondary_y": True}]],
    subplot_titles=(f"EEG (µV{'' if norm_mode=='off' else ' - normalized'})",
                    f"ECG ({ecg_unit}{'' if norm_mode=='off' else ' - normalized'})" + (" + CM" if show_cm else ""))
)

for ch in eeg_sel:
    if ch in df_use.columns:
        fig.add_trace(go.Scatter(x=df_use["Time"], y=df_use[ch], name=ch, mode="lines", line=dict(width=1)),
                      row=1, col=1)

for ch in ecg_sel:
    if ch in df_use.columns:
        fig.add_trace(go.Scatter(x=df_use["Time"], y=df_use[ch], name=ch, mode="lines", line=dict(width=1)),
                      row=2, col=1, secondary_y=False)

if show_cm and CM_COL in df_use.columns:
    fig.add_trace(go.Scatter(x=df_use["Time"], y=df_use[CM_COL], name=CM_COL, mode="lines",
                             line=dict(width=1, dash="dot")),
                  row=2, col=1, secondary_y=True)

fig.update_xaxes(title_text="Time (s)", row=2, col=1, rangeslider=dict(visible=True))
fig.update_yaxes(title_text="EEG", row=1, col=1)
fig.update_yaxes(title_text=f"ECG ({ecg_unit})", row=2, col=1, secondary_y=False)
if show_cm:
    fig.update_yaxes(title_text="CM (arb. units)", row=2, col=1, secondary_y=True)

fig.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
                  height=850, margin=dict(l=60, r=40, t=50, b=50))

st.plotly_chart(fig, use_container_width=True)
st.caption("Tips: Drag to pan, scroll to zoom, double-click to reset. Use the bottom range slider to scroll across time.")

st.subheader("Export")
col1, col2, col3 = st.columns(3)

with col1:
    html_bytes = fig.to_html(include_plotlyjs="cdn").encode("utf-8")
    st.download_button("⬇️ Download HTML", data=html_bytes, file_name="plot.html", mime="text/html")
with col2:
    try:
        png_bytes = fig.to_image(format="png", scale=2)
        st.download_button("⬇️ Download PNG", data=png_bytes, file_name="plot.png", mime="image/png")
    except Exception:
        st.info("PNG export needs `kaleido`. Install it via `pip install kaleido`.")
with col3:
    export_cols = ["Time"] + [c for c in eeg_sel if c in df_use.columns] + [c for c in ecg_sel if c in df_use.columns]
    if show_cm and CM_COL in df_use.columns:
        export_cols.append(CM_COL)
    buf = io.StringIO()
    pd.DataFrame(df_use[export_cols]).to_csv(buf, index=False)
    st.download_button("⬇️ Download filtered CSV", data=buf.getvalue().encode("utf-8"),
                       file_name="filtered_timeseries.csv", mime="text/csv")

st.markdown("---")
st.caption("ECG is recorded in mV in raw data. Unit toggle converts to µV when selected. Normalization is for visualization only.")
