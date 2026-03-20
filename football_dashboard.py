"""
⚽ Football Player Analytics Dashboard
Built with Streamlit, Pandas & Plotly
Compatible with FBref CSV exports
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import numpy as np

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Football Analytics Dashboard",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# CUSTOM CSS  (dark pitch-green theme)
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Rajdhani:wght@400;600;700&family=Inter:wght@300;400;500&display=swap');

/* ── Global ── */
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    background-color: #0d1117;
    color: #e6edf3;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #111827 0%, #0d1117 100%);
    border-right: 1px solid #21262d;
}
[data-testid="stSidebar"] .stMarkdown h1,
[data-testid="stSidebar"] .stMarkdown h2,
[data-testid="stSidebar"] .stMarkdown h3 {
    color: #3fb950;
    font-family: 'Rajdhani', sans-serif;
    letter-spacing: 1px;
}

/* ── Main header ── */
.dashboard-title {
    font-family: 'Rajdhani', sans-serif;
    font-size: 2.8rem;
    font-weight: 700;
    color: #3fb950;
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-bottom: 0;
    line-height: 1.1;
}
.dashboard-subtitle {
    font-family: 'Inter', sans-serif;
    font-size: 0.9rem;
    color: #8b949e;
    letter-spacing: 3px;
    text-transform: uppercase;
    margin-top: 4px;
    margin-bottom: 24px;
}

/* ── KPI cards ── */
[data-testid="metric-container"] {
    background: #161b22;
    border: 1px solid #21262d;
    border-radius: 12px;
    padding: 18px 20px !important;
    transition: border-color 0.2s;
}
[data-testid="metric-container"]:hover {
    border-color: #3fb950;
}
[data-testid="metric-container"] label {
    color: #8b949e !important;
    font-size: 0.75rem !important;
    letter-spacing: 1.5px;
    text-transform: uppercase;
}
[data-testid="metric-container"] [data-testid="stMetricValue"] {
    color: #e6edf3 !important;
    font-family: 'Rajdhani', sans-serif;
    font-size: 1.9rem !important;
    font-weight: 700;
}
[data-testid="stMetricDelta"] {
    color: #3fb950 !important;
    font-size: 0.8rem !important;
}

/* ── Section headers ── */
.section-header {
    font-family: 'Rajdhani', sans-serif;
    font-size: 1.4rem;
    font-weight: 700;
    color: #e6edf3;
    letter-spacing: 1px;
    text-transform: uppercase;
    padding-bottom: 8px;
    border-bottom: 2px solid #3fb950;
    margin-bottom: 20px;
    margin-top: 10px;
}

/* ── Plotly chart containers ── */
.stPlotlyChart {
    background: #161b22;
    border: 1px solid #21262d;
    border-radius: 12px;
    padding: 12px;
}

/* ── Divider ── */
hr {
    border-color: #21262d;
}

/* ── Expander ── */
[data-testid="stExpander"] {
    background: #161b22;
    border: 1px solid #21262d;
    border-radius: 10px;
}

/* ── Upload widget ── */
[data-testid="stFileUploader"] {
    border: 1.5px dashed #3fb950;
    border-radius: 10px;
    background: #0d1117;
    padding: 8px;
}

/* ── Selectbox ── */
[data-testid="stSelectbox"] > div > div {
    background: #161b22;
    border-color: #30363d;
    color: #e6edf3;
    border-radius: 8px;
}

/* ── Player badge ── */
.player-badge {
    background: linear-gradient(135deg, #161b22 0%, #1c2128 100%);
    border: 1px solid #3fb950;
    border-radius: 14px;
    padding: 20px 28px;
    margin-bottom: 28px;
    display: flex;
    align-items: center;
    gap: 16px;
}
.player-badge .player-name {
    font-family: 'Rajdhani', sans-serif;
    font-size: 2.2rem;
    font-weight: 700;
    color: #ffffff;
    letter-spacing: 1px;
    line-height: 1.1;
}
.player-badge .player-meta {
    font-size: 0.82rem;
    color: #8b949e;
    letter-spacing: 1px;
    margin-top: 4px;
}
.player-badge .badge-icon {
    font-size: 3rem;
    line-height: 1;
}

/* ── Info box ── */
.info-box {
    background: #1c2128;
    border-left: 4px solid #388bfd;
    border-radius: 6px;
    padding: 16px 20px;
    margin: 20px 0;
    color: #c9d1d9;
    font-size: 0.9rem;
}

/* ── Stat pill (in raw data table) ── */
.stDataFrame {
    border: 1px solid #21262d;
    border-radius: 10px;
    overflow: hidden;
}
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────

PLOTLY_LAYOUT = dict(
    paper_bgcolor="#161b22",
    plot_bgcolor="#161b22",
    font=dict(family="Inter", color="#c9d1d9", size=12),
    margin=dict(l=30, r=30, t=50, b=30),
)

GREEN   = "#3fb950"
BLUE    = "#388bfd"
ORANGE  = "#d29922"
RED     = "#f85149"
MUTED   = "#8b949e"

# Candidate column names for well-known stats (handles FBref naming variants)
COL_ALIASES = {
    "minutes":    ["Min", "Minutes", "Playing Time-Min", "MP"],
    "pass_pct":   ["Cmp%", "Pass%", "Short Cmp%", "Total Cmp%", "Passes-Cmp%", "Cmp%.1"],
    "tackles":    ["Tkl", "Tackles-Tkl", "TklW", "Tackles Won"],
    "interceptions": ["Int", "Interceptions", "Tackles-Int", "Int.1"],
    "goals":      ["Gls", "Goals", "Performance-Gls"],
    "assists":    ["Ast", "Assists", "Performance-Ast"],
    "progressive_passes": ["PrgP", "Prog Passes", "Progressive Passes", "PrgP.1"],
    "progressive_carries": ["PrgC", "Prog Carries", "Progressive Carries"],
    "xg":         ["xG", "Expected Goals", "Expected-xG"],
    "shots":      ["Sh", "Shots", "Standard-Sh"],
    "key_passes": ["KP", "Key Passes"],
    "dribbles":   ["Succ%", "Dribble Succ%", "Dribbles-Succ%", "Att 3rd"],
    "aerials_won": ["Won%", "Aerial Duels Won%", "Aerial Duels-Won%"],
    "blocks":     ["Blocks", "Tackles-Blocks", "Blocks-Blocks"],
    "clearances": ["Clr", "Clearances"],
}


def find_col(df: pd.DataFrame, aliases: list[str]) -> str | None:
    """Return the first column name that matches any alias (case-insensitive)."""
    lower_map = {c.lower(): c for c in df.columns}
    for alias in aliases:
        if alias in df.columns:
            return alias
        if alias.lower() in lower_map:
            return lower_map[alias.lower()]
    return None


def safe_val(series_or_val, fmt="{:.0f}", fallback="N/A"):
    """Safely format a value from a 1-row series or scalar."""
    try:
        v = series_or_val.iloc[0] if hasattr(series_or_val, "iloc") else series_or_val
        if pd.isna(v):
            return fallback
        return fmt.format(float(v))
    except Exception:
        return fallback


def to_float(series_or_val) -> float:
    """Return float or NaN."""
    try:
        v = series_or_val.iloc[0] if hasattr(series_or_val, "iloc") else series_or_val
        return float(v)
    except Exception:
        return np.nan


def percentile_vs_squad(player_val: float, series: pd.Series) -> float:
    """Return player percentile within the dataset (0-100)."""
    try:
        numeric = pd.to_numeric(series, errors="coerce").dropna()
        if len(numeric) == 0:
            return 50.0
        return float((numeric < player_val).sum() / len(numeric) * 100)
    except Exception:
        return 50.0


def load_data(uploaded_file) -> pd.DataFrame:
    """Load and lightly clean FBref CSV."""
    df = pd.read_csv(uploaded_file, header=0)

    # FBref CSVs sometimes have a duplicate header row (row 0 = column names again)
    if df.iloc[0].astype(str).str.strip().tolist() == [str(c) for c in df.columns]:
        df = df.iloc[1:].reset_index(drop=True)

    # Convert numeric-looking columns
    for col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="ignore")

    # Drop completely empty columns
    df = df.dropna(axis=1, how="all")

    return df


def detect_name_column(df: pd.DataFrame) -> str | None:
    for candidate in ["Player", "player", "Name", "name", "Player Name"]:
        if candidate in df.columns:
            return candidate
    # Try first string-like column
    for col in df.columns:
        if df[col].dtype == object:
            return col
    return None


# ─────────────────────────────────────────────
# CHARTS
# ─────────────────────────────────────────────

def build_radar(player_row: pd.Series, df: pd.DataFrame) -> go.Figure:
    """Build a radar chart normalising player stats to 0-100 percentile."""

    radar_categories = {
        "Goals":       COL_ALIASES["goals"],
        "xG":          COL_ALIASES["xg"],
        "Key Passes":  COL_ALIASES["key_passes"],
        "Prog Passes": COL_ALIASES["progressive_passes"],
        "Prog Carries":COL_ALIASES["progressive_carries"],
        "Tackles":     COL_ALIASES["tackles"],
        "Interceptions":COL_ALIASES["interceptions"],
        "Blocks":      COL_ALIASES["blocks"],
        "Clearances":  COL_ALIASES["clearances"],
        "Pass %":      COL_ALIASES["pass_pct"],
    }

    labels, values = [], []
    for label, aliases in radar_categories.items():
        col = find_col(df, aliases)
        if col is None:
            continue
        pval = to_float(player_row[col])
        if np.isnan(pval):
            continue
        pct = percentile_vs_squad(pval, df[col])
        labels.append(label)
        values.append(pct)

    if len(labels) < 3:
        return None

    # close the polygon
    labels_closed = labels + [labels[0]]
    values_closed = values + [values[0]]

    fig = go.Figure()

    # Fill area
    fig.add_trace(go.Scatterpolar(
        r=values_closed,
        theta=labels_closed,
        fill="toself",
        fillcolor=f"rgba(63, 185, 80, 0.18)",
        line=dict(color=GREEN, width=2.5),
        marker=dict(size=7, color=GREEN, symbol="circle"),
        name="Player",
        hovertemplate="<b>%{theta}</b><br>Percentile: %{r:.0f}<extra></extra>",
    ))

    # Reference circle at 50th percentile
    ref_r = [50] * len(labels_closed)
    fig.add_trace(go.Scatterpolar(
        r=ref_r,
        theta=labels_closed,
        mode="lines",
        line=dict(color=MUTED, width=1, dash="dot"),
        name="Squad Avg (50th pct)",
        hoverinfo="skip",
    ))

    fig.update_layout(
        **PLOTLY_LAYOUT,
        polar=dict(
            bgcolor="#0d1117",
            radialaxis=dict(
                visible=True,
                range=[0, 100],
                tickfont=dict(color=MUTED, size=10),
                gridcolor="#21262d",
                linecolor="#21262d",
                tickvals=[25, 50, 75, 100],
            ),
            angularaxis=dict(
                tickfont=dict(color="#e6edf3", size=11, family="Rajdhani"),
                gridcolor="#21262d",
                linecolor="#21262d",
            ),
        ),
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.12,
            xanchor="center",
            x=0.5,
            font=dict(color=MUTED, size=11),
        ),
        title=dict(
            text="Player Profile — Percentile vs Squad",
            font=dict(family="Rajdhani", size=17, color="#e6edf3"),
            x=0.5,
        ),
        height=460,
    )
    return fig


def build_bar_comparison(player_row: pd.Series, df: pd.DataFrame) -> go.Figure:
    """Bar chart: player vs squad average for selected stats."""

    bar_stats = {
        "Prog Passes":  COL_ALIASES["progressive_passes"],
        "Prog Carries": COL_ALIASES["progressive_carries"],
        "Tackles":      COL_ALIASES["tackles"],
        "Interceptions":COL_ALIASES["interceptions"],
        "Key Passes":   COL_ALIASES["key_passes"],
        "Goals":        COL_ALIASES["goals"],
        "Assists":      COL_ALIASES["assists"],
        "Blocks":       COL_ALIASES["blocks"],
        "Clearances":   COL_ALIASES["clearances"],
        "Shots":        COL_ALIASES["shots"],
    }

    stat_names, player_vals, avg_vals = [], [], []

    for label, aliases in bar_stats.items():
        col = find_col(df, aliases)
        if col is None:
            continue
        pval = to_float(player_row[col])
        avg  = pd.to_numeric(df[col], errors="coerce").mean()
        if np.isnan(pval) or np.isnan(avg):
            continue
        stat_names.append(label)
        player_vals.append(round(pval, 2))
        avg_vals.append(round(avg, 2))

    if not stat_names:
        return None

    fig = go.Figure()

    fig.add_trace(go.Bar(
        name="Squad Average",
        x=stat_names,
        y=avg_vals,
        marker=dict(color="#21262d", line=dict(color=MUTED, width=1)),
        hovertemplate="<b>%{x}</b><br>Squad avg: %{y:.2f}<extra></extra>",
    ))

    bar_colors = [
        GREEN if p >= a else RED
        for p, a in zip(player_vals, avg_vals)
    ]

    fig.add_trace(go.Bar(
        name="Player",
        x=stat_names,
        y=player_vals,
        marker=dict(
            color=bar_colors,
            opacity=0.9,
            line=dict(color="rgba(0,0,0,0)", width=0),
        ),
        hovertemplate="<b>%{x}</b><br>Player: %{y:.2f}<extra></extra>",
    ))

    fig.update_layout(
        **PLOTLY_LAYOUT,
        barmode="group",
        bargap=0.25,
        bargroupgap=0.08,
        xaxis=dict(
            gridcolor="#21262d",
            tickfont=dict(color="#e6edf3", size=11),
            tickangle=-25,
        ),
        yaxis=dict(
            gridcolor="#21262d",
            tickfont=dict(color=MUTED, size=11),
            zeroline=False,
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            font=dict(color=MUTED, size=11),
        ),
        title=dict(
            text="Player vs Squad Average",
            font=dict(family="Rajdhani", size=17, color="#e6edf3"),
            x=0.0,
        ),
        height=400,
    )
    return fig


def build_percentile_bar(player_row: pd.Series, df: pd.DataFrame) -> go.Figure:
    """Horizontal percentile lollipop chart for deeper insight."""

    stat_map = {
        "Goals":        COL_ALIASES["goals"],
        "Assists":      COL_ALIASES["assists"],
        "xG":           COL_ALIASES["xg"],
        "Shots":        COL_ALIASES["shots"],
        "Key Passes":   COL_ALIASES["key_passes"],
        "Prog Passes":  COL_ALIASES["progressive_passes"],
        "Prog Carries": COL_ALIASES["progressive_carries"],
        "Pass Cmp %":   COL_ALIASES["pass_pct"],
        "Tackles":      COL_ALIASES["tackles"],
        "Interceptions":COL_ALIASES["interceptions"],
        "Blocks":       COL_ALIASES["blocks"],
        "Clearances":   COL_ALIASES["clearances"],
    }

    labels, pcts = [], []
    for label, aliases in stat_map.items():
        col = find_col(df, aliases)
        if col is None:
            continue
        pval = to_float(player_row[col])
        if np.isnan(pval):
            continue
        pct = percentile_vs_squad(pval, df[col])
        labels.append(label)
        pcts.append(round(pct, 1))

    if not labels:
        return None

    # Sort by percentile
    pairs = sorted(zip(pcts, labels), reverse=True)
    pcts_s  = [p for p, _ in pairs]
    labels_s = [l for _, l in pairs]

    bar_colors = [
        GREEN if p >= 66 else (ORANGE if p >= 33 else RED)
        for p in pcts_s
    ]

    fig = go.Figure()

    # Track lines
    for i, (p, l) in enumerate(zip(pcts_s, labels_s)):
        fig.add_shape(
            type="line",
            x0=0, x1=p, y0=i, y1=i,
            line=dict(color="#21262d", width=6),
        )

    fig.add_trace(go.Scatter(
        x=pcts_s,
        y=labels_s,
        mode="markers+text",
        marker=dict(size=14, color=bar_colors, symbol="circle"),
        text=[f"  {p:.0f}" for p in pcts_s],
        textposition="middle right",
        textfont=dict(color="#e6edf3", size=11, family="Rajdhani"),
        hovertemplate="<b>%{y}</b><br>Percentile: %{x:.0f}<extra></extra>",
        showlegend=False,
    ))

    # Reference line at 50
    fig.add_vline(x=50, line_dash="dot", line_color=MUTED, line_width=1)

    fig.update_layout(
        **PLOTLY_LAYOUT,
        xaxis=dict(
            range=[-2, 115],
            gridcolor="#21262d",
            tickvals=[0, 25, 50, 75, 100],
            ticktext=["0", "25th", "50th", "75th", "100th"],
            tickfont=dict(color=MUTED, size=10),
            title=dict(text="Percentile Rank vs Squad", font=dict(color=MUTED, size=11)),
        ),
        yaxis=dict(
            tickfont=dict(color="#e6edf3", size=11),
            gridcolor="rgba(0,0,0,0)",
        ),
        title=dict(
            text="Percentile Rankings",
            font=dict(family="Rajdhani", size=17, color="#e6edf3"),
            x=0.0,
        ),
        height=max(300, len(labels) * 38),
    )
    return fig


# ─────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────

with st.sidebar:
    st.markdown("## ⚽ Football Analytics")
    st.markdown("---")

    st.markdown("### 📂 Data Source")
    uploaded = st.file_uploader(
        label="Upload FBref CSV",
        type=["csv"],
        help="Export player data from FBref.com as a CSV file and upload it here.",
    )

    st.markdown("---")
    st.markdown("### ℹ️ How to use")
    st.markdown(
        """
1. Export a **player stats CSV** from [FBref.com](https://fbref.com)
2. Upload it above
3. Select a player from the dropdown
4. Explore the dashboard
        """,
        unsafe_allow_html=False,
    )

    st.markdown("---")
    st.markdown(
        '<span style="color:#8b949e;font-size:0.75rem;">Built with Streamlit · Plotly · Pandas</span>',
        unsafe_allow_html=True,
    )


# ─────────────────────────────────────────────
# MAIN — HEADER
# ─────────────────────────────────────────────

st.markdown('<div class="dashboard-title">⚽ Player Analytics</div>', unsafe_allow_html=True)
st.markdown('<div class="dashboard-subtitle">Football Data Intelligence Dashboard</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────────
# MAIN — EMPTY STATE
# ─────────────────────────────────────────────

if uploaded is None:
    st.markdown("""
    <div class="info-box">
        👈 <strong>Get started:</strong> Upload a player stats CSV file from FBref.com using the sidebar.
        The dashboard will automatically detect columns and render all visualizations.
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("### 📊 KPI Cards")
        st.markdown("Auto-detected key metrics displayed at the top.")
    with col2:
        st.markdown("### 🕸️ Radar Chart")
        st.markdown("Player profile shown as percentile rank vs the full squad.")
    with col3:
        st.markdown("### 📈 Bar & Lollipop")
        st.markdown("Head-to-head comparison against squad averages.")

    st.stop()


# ─────────────────────────────────────────────
# LOAD DATA
# ─────────────────────────────────────────────

try:
    df = load_data(uploaded)
except Exception as e:
    st.error(f"❌ Could not parse the CSV file: {e}")
    st.stop()

if df.empty:
    st.warning("The uploaded file appears to be empty.")
    st.stop()

# Detect name column
name_col = detect_name_column(df)
if name_col is None:
    st.error("❌ Could not find a player name column. Make sure your CSV has a 'Player' column.")
    st.stop()

player_names = sorted(df[name_col].dropna().unique().tolist())
if not player_names:
    st.error("❌ No player names found in the dataset.")
    st.stop()

# Player selector in sidebar
with st.sidebar:
    st.markdown("### 👤 Player Selection")
    selected_player = st.selectbox(
        "Choose a player",
        options=player_names,
        index=0,
    )

    st.markdown("---")
    st.markdown(f"**Dataset:** {len(df)} players · {len(df.columns)} columns")


# ─────────────────────────────────────────────
# FILTER PLAYER ROW
# ─────────────────────────────────────────────

player_df  = df[df[name_col] == selected_player]

if player_df.empty:
    st.warning(f"No data found for **{selected_player}**.")
    st.stop()

player_row = player_df.iloc[0]

# Optional info columns
squad_col = find_col(df, ["Squad", "Team", "Club", "squad"])
pos_col   = find_col(df, ["Pos", "Position", "pos"])
age_col   = find_col(df, ["Age", "age"])
nation_col= find_col(df, ["Nation", "Nationality", "nation"])

squad  = str(player_row[squad_col])  if squad_col  and not pd.isna(player_row[squad_col])  else "—"
pos    = str(player_row[pos_col])    if pos_col    and not pd.isna(player_row[pos_col])    else "—"
age    = str(player_row[age_col])    if age_col    and not pd.isna(player_row[age_col])    else "—"
nation = str(player_row[nation_col]) if nation_col and not pd.isna(player_row[nation_col]) else "—"

# ─────────────────────────────────────────────
# PLAYER BADGE
# ─────────────────────────────────────────────

st.markdown(f"""
<div class="player-badge">
    <div class="badge-icon">🏃</div>
    <div>
        <div class="player-name">{selected_player}</div>
        <div class="player-meta">
            🏟️ {squad} &nbsp;·&nbsp; 📌 {pos} &nbsp;·&nbsp; 🗓️ Age {age} &nbsp;·&nbsp; 🌍 {nation}
        </div>
    </div>
</div>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# KPI CARDS
# ─────────────────────────────────────────────

st.markdown('<div class="section-header">Key Performance Indicators</div>', unsafe_allow_html=True)

kpi_defs = [
    ("⏱️ Minutes",       COL_ALIASES["minutes"],        "{:.0f}",  None),
    ("⚽ Goals",          COL_ALIASES["goals"],          "{:.0f}",  None),
    ("🅰️ Assists",        COL_ALIASES["assists"],        "{:.0f}",  None),
    ("🎯 xG",            COL_ALIASES["xg"],             "{:.2f}",  None),
    ("✅ Pass Cmp%",      COL_ALIASES["pass_pct"],       "{:.1f}%", None),
    ("🛡️ Tackles",        COL_ALIASES["tackles"],        "{:.0f}",  None),
    ("✂️ Interceptions",  COL_ALIASES["interceptions"],  "{:.0f}",  None),
    ("🚀 Prog Passes",    COL_ALIASES["progressive_passes"], "{:.0f}", None),
]

found_kpis = []
for label, aliases, fmt, _ in kpi_defs:
    col = find_col(df, aliases)
    if col is None:
        continue
    pval = to_float(player_row[col])
    if np.isnan(pval):
        continue
    avg = pd.to_numeric(df[col], errors="coerce").mean()
    delta = f"vs avg {avg:.1f}" if not np.isnan(avg) else None
    found_kpis.append((label, safe_val(player_row[col], fmt), delta))

if found_kpis:
    cols = st.columns(min(len(found_kpis), 4))
    for i, (label, value, delta) in enumerate(found_kpis[:8]):
        with cols[i % 4]:
            st.metric(label=label, value=value, delta=delta)
else:
    st.info("No standard KPI columns detected. Try a standard FBref CSV export.")

st.markdown("---")


# ─────────────────────────────────────────────
# RADAR + BAR CHARTS
# ─────────────────────────────────────────────

col_left, col_right = st.columns([1, 1], gap="medium")

with col_left:
    st.markdown('<div class="section-header">Player Radar Profile</div>', unsafe_allow_html=True)
    radar_fig = build_radar(player_row, df)
    if radar_fig:
        st.plotly_chart(radar_fig, use_container_width=True)
    else:
        st.info("Not enough numeric columns found to build the radar chart.")

with col_right:
    st.markdown('<div class="section-header">Stats vs Squad Average</div>', unsafe_allow_html=True)
    bar_fig = build_bar_comparison(player_row, df)
    if bar_fig:
        st.plotly_chart(bar_fig, use_container_width=True)
    else:
        st.info("Not enough matching columns found for bar chart comparison.")

st.markdown("---")


# ─────────────────────────────────────────────
# PERCENTILE LOLLIPOP
# ─────────────────────────────────────────────

st.markdown('<div class="section-header">Percentile Rankings vs Full Squad</div>', unsafe_allow_html=True)
pct_fig = build_percentile_bar(player_row, df)
if pct_fig:
    st.plotly_chart(pct_fig, use_container_width=True)
else:
    st.info("Could not compute percentile rankings — check column names.")

st.markdown("---")


# ─────────────────────────────────────────────
# RAW DATA VIEW
# ─────────────────────────────────────────────

with st.expander(f"🗃️ View raw data for {selected_player}", expanded=False):
    st.dataframe(
        player_df.T.rename(columns={player_df.index[0]: "Value"}),
        use_container_width=True,
    )

with st.expander("📋 View full squad dataset", expanded=False):
    st.markdown(f"**{len(df)} players · {len(df.columns)} columns**")
    st.dataframe(df, use_container_width=True)
