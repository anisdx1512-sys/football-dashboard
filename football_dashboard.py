"""
Football Player Analytics Dashboard
====================================
A Streamlit application for analyzing football player data from FBref CSV exports.

Author: Football Analytics Tool
Requirements: streamlit, pandas, plotly
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import numpy as np

# =============================================================================
# PAGE CONFIGURATION
# =============================================================================
st.set_page_config(
    page_title="Football Player Analytics Dashboard",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =============================================================================
# CUSTOM CSS FOR MODERN UI
# =============================================================================
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1f2937;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.1rem;
        color: #6b7280;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f9fafb;
        border-radius: 10px;
        padding: 1.5rem;
        border-left: 4px solid #3b82f6;
    }
    .section-header {
        font-size: 1.5rem;
        font-weight: 600;
        color: #1f2937;
        margin-top: 2rem;
        margin-bottom: 1rem;
        padding-bottom: 0.5rem;
        border-bottom: 2px solid #e5e7eb;
    }
    .info-box {
        background-color: #eff6ff;
        border: 1px solid #bfdbfe;
        border-radius: 8px;
        padding: 1rem;
        margin-bottom: 1rem;
    }
    .stMetric {
        background-color: #ffffff;
        border: 1px solid #e5e7eb;
        border-radius: 8px;
        padding: 1rem;
    }
    </style>
""", unsafe_allow_html=True)

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def normalize_column_name(col):
    """Normalize column names for consistent access."""
    if pd.isna(col):
        return col
    return str(col).strip().lower().replace(' ', '_').replace('%', 'pct')

def find_column(df, possible_names):
    """Find a column in dataframe using possible name variations."""
    cols_lower = {c.lower().strip(): c for c in df.columns}
    for name in possible_names:
        name_lower = name.lower().strip()
        if name_lower in cols_lower:
            return cols_lower[name_lower]
        # Try with underscores
        name_underscore = name_lower.replace(' ', '_')
        if name_underscore in cols_lower:
            return cols_lower[name_underscore]
    return None

def detect_player_column(df):
    """Automatically detect the player name column."""
    possible_names = ['player', 'name', 'player_name', 'full_name', 'athlete']
    return find_column(df, possible_names)

def detect_minutes_column(df):
    """Automatically detect minutes played column."""
    possible_names = ['minutes', 'min', 'minutes_played', 'mins', 'playing_time']
    return find_column(df, possible_names)

def detect_team_column(df):
    """Automatically detect team/squad column."""
    possible_names = ['squad', 'team', 'club', 'team_name', 'squad_name']
    return find_column(df, possible_names)

def get_stat_value(df, player_name, player_col, stat_columns):
    """Get a stat value with fallback to multiple possible column names."""
    player_data = df[df[player_col] == player_name]
    if player_data.empty:
        return 0
    
    for col in stat_columns:
        found_col = find_column(df, [col])
        if found_col:
            val = player_data[found_col].values[0]
            if pd.notna(val):
                try:
                    return float(val)
                except (ValueError, TypeError):
                    continue
    return 0

def calculate_percentile(df, player_name, player_col, stat_col):
    """Calculate what percentile a player is in for a given stat."""
    if stat_col not in df.columns:
        return 50
    
    values = pd.to_numeric(df[stat_col], errors='coerce').dropna()
    if len(values) == 0:
        return 50
    
    player_data = df[df[player_col] == player_name]
    if player_data.empty:
        return 50
    
    player_value = pd.to_numeric(player_data[stat_col], errors='coerce')
    if player_value.empty or pd.isna(player_value.values[0]):
        return 50
    
    percentile = (values < player_value.values[0]).mean() * 100
    return round(percentile, 1)

# =============================================================================
# RADAR CHART DATA PREPARATION
# =============================================================================

def prepare_radar_data(df, player_name, player_col):
    """Prepare data for radar chart with automatic column detection."""
    
    # Define stat categories with multiple possible column name variations
    stat_categories = {
        'Attacking': {
            'columns': ['goals', 'gls', 'non_penalty_goals', 'np:g', 'np_g', 'xg', 'expected_goals', 'shots', 'sh', 'shot_creating_actions', 'sca'],
            'weight': 1.0
        },
        'Passing': {
            'columns': ['passes_completed', 'passes_pct', 'pass_completion', 'pass_completion_pct', 'progressive_passes', 'prog_passes', 'prog', 'key_passes', 'kp', 'assists', 'ast'],
            'weight': 1.0
        },
        'Possession': {
            'columns': ['progressive_carries', 'prog_carries', 'carries', 'carry', 'progressive_distance', 'prog_distance', 'dribbles_completed', 'dribbles', 'touches', 'touches_att_3rd'],
            'weight': 1.0
        },
        'Defending': {
            'columns': ['tackles', 'tackles_won', 'tkl', 'tklw', 'interceptions', 'int', 'blocks', 'blk', 'clearances', 'clr', 'aerials_won', 'aerial_duels_won'],
            'weight': 1.0
        },
        'Creating': {
            'columns': ['shot_creating_actions', 'sca', 'goal_creating_actions', 'gca', 'xag', 'expected_assisted_goals', 'xa', 'progressive_passes_received', 'prog_passes_rec'],
            'weight': 1.0
        },
        'Discipline': {
            'columns': ['cards_yellow', 'yellow_cards', 'cards_red', 'red_cards', 'fouls', 'fld', 'fouled', 'offsides'],
            'weight': 0.5  # Lower weight as these are negative stats
        }
    }
    
    player_data = df[df[player_col] == player_name]
    if player_data.empty:
        return None, None, None
    
    categories = []
    player_values = []
    league_averages = []
    
    for category, config in stat_categories.items():
        best_col = None
        best_value = None
        
        for col in config['columns']:
            found_col = find_column(df, [col])
            if found_col:
                # Try to get numeric value
                all_values = pd.to_numeric(df[found_col], errors='coerce').dropna()
                if len(all_values) > 0:
                    player_val = pd.to_numeric(player_data[found_col], errors='coerce')
                    if not player_val.empty and pd.notna(player_val.values[0]):
                        # Normalize to per-90 if minutes available
                        mins_col = detect_minutes_column(df)
                        if mins_col:
                            mins = pd.to_numeric(player_data[mins_col], errors='coerce')
                            league_mins = pd.to_numeric(df[mins_col], errors='coerce')
                            if not mins.empty and pd.notna(mins.values[0]) and mins.values[0] > 0:
                                if not league_mins.empty:
                                    player_per90 = (player_val.values[0] / mins.values[0]) * 90
                                    league_per90 = (all_values.mean() / league_mins.mean()) * 90
                                    best_col = found_col
                                    best_value = (player_per90, league_per90)
                                    break
                        
                        # Fallback to raw values
                        best_col = found_col
                        best_value = (player_val.values[0], all_values.mean())
                        break
        
        if best_col and best_value:
            categories.append(category)
            # Normalize to 0-100 scale based on league average
            league_avg = best_value[1] if best_value[1] != 0 else 1
            normalized = (best_value[0] / league_avg) * 50
            # Cap at 100, minimum 0
            normalized = max(0, min(100, normalized))
            player_values.append(normalized)
            league_averages.append(50)  # League average is baseline 50
    
    return categories, player_values, league_averages

# =============================================================================
# SIDEBAR - FILE UPLOAD & PLAYER SELECTION
# =============================================================================

st.sidebar.markdown("## ⚙️ Dashboard Controls")
st.sidebar.markdown("---")

# File upload
uploaded_file = st.sidebar.file_uploader(
    "📁 Upload Player Data (CSV)",
    type=['csv'],
    help="Upload a CSV file exported from FBref or similar football data source"
)

# Initialize session state
if 'df' not in st.session_state:
    st.session_state.df = None
if 'selected_player' not in st.session_state:
    st.session_state.selected_player = None

# Load data when file is uploaded
if uploaded_file is not None:
    try:
        df = pd.read_csv(uploaded_file)
        st.session_state.df = df
        st.sidebar.success(f"✅ Loaded {len(df)} players")
        
        # Detect player column
        player_col = detect_player_column(df)
        
        if player_col:
            # Get player list and sort
            players = sorted(df[player_col].dropna().unique().tolist())
            
            # Player selection dropdown
            st.sidebar.markdown("---")
            st.sidebar.markdown("### 👤 Player Selection")
            
            selected_player = st.sidebar.selectbox(
                "Select a Player:",
                options=players,
                index=0 if players else None,
                help="Choose a player to analyze"
            )
            st.session_state.selected_player = selected_player
            
            # Show dataset info
            st.sidebar.markdown("---")
            st.sidebar.markdown("### 📊 Dataset Info")
            st.sidebar.info(f"""
            **Players:** {len(df)}
            **Columns:** {len(df.columns)}
            **Player Column:** {player_col}
            """)
            
        else:
            st.sidebar.error("❌ Could not detect player name column")
            
    except Exception as e:
        st.sidebar.error(f"❌ Error loading file: {str(e)}")
else:
    st.sidebar.info("👆 Upload a CSV file to begin analysis")

# =============================================================================
# MAIN CONTENT AREA
# =============================================================================

st.markdown('<div class="main-header">⚽ Football Player Analytics Dashboard</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Interactive analysis of player performance data from FBref</div>', unsafe_allow_html=True)

# Show initial instructions if no file uploaded
if st.session_state.df is None:
    st.markdown("""
    <div class="info-box">
        <h4>👋 Welcome to the Football Analytics Dashboard!</h4>
        <p>This dashboard allows you to analyze football player data from CSV exports (like those from FBref).</p>
        <p><strong>To get started:</strong></p>
        <ol>
            <li>Upload a CSV file using the sidebar on the left</li>
            <li>Select a player from the dropdown menu</li>
            <li>Explore their statistics, radar chart, and comparisons</li>
        </ol>
    </div>
    """, unsafe_allow_html=True)
    
    # Sample data preview
    st.markdown("### 📋 Expected Data Format")
    st.markdown("""
    Your CSV should contain columns like:
    - **Player** (or Name): Player names
    - **Minutes**: Minutes played
    - **Goals**, **Assists**: Basic attacking stats
    - **Passes Completed**, **Pass Completion %**: Passing stats
    - **Tackles**, **Interceptions**: Defensive stats
    - **Progressive Passes**, **Progressive Carries**: Possession stats
    
    The dashboard will automatically detect column names.
    """)
    
    # Show example image/description
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("📤 Upload", "CSV File", "FBref export")
    with col2:
        st.metric("👤 Select", "Player", "From dropdown")
    with col3:
        st.metric("📊 Analyze", "Metrics", "Visualizations")

else:
    df = st.session_state.df
    player_col = detect_player_column(df)
    selected_player = st.session_state.selected_player
    
    if player_col and selected_player:
        player_data = df[df[player_col] == selected_player]
        
        if not player_data.empty:
            # Get basic info
            mins_col = detect_minutes_column(df)
            team_col = detect_team_column(df)
            
            minutes = int(get_stat_value(df, selected_player, player_col, ['minutes', 'min', 'mins'])) if mins_col else 0
            team = player_data[team_col].values[0] if team_col and team_col in player_data.columns else "Unknown"
            
            # Header with player info
            st.markdown(f"""
            <div style="background: linear-gradient(90deg, #3b82f6 0%, #1d4ed8 100%); 
                        padding: 2rem; border-radius: 12px; color: white; margin-bottom: 2rem;">
                <h2 style="margin: 0; color: white;">{selected_player}</h2>
                <p style="margin: 0.5rem 0 0 0; opacity: 0.9; font-size: 1.1rem;">
                    {team} • {minutes:,} Minutes Played
                </p>
            </div>
            """, unsafe_allow_html=True)
            
            # =================================================================
            # KEY METRICS (KPIs)
            # =================================================================
            st.markdown('<div class="section-header">📈 Key Performance Metrics</div>', unsafe_allow_html=True)
            
            # Define metrics with multiple column name options
            metrics_config = [
                {
                    'label': 'Goals',
                    'columns': ['goals', 'gls', 'non_penalty_goals', 'np:g', 'np_g'],
                    'suffix': '',
                    'delta_cols': ['expected_goals', 'xg']
                },
                {
                    'label': 'Assists',
                    'columns': ['assists', 'ast'],
                    'suffix': '',
                    'delta_cols': ['expected_assisted_goals', 'xag', 'xa']
                },
                {
                    'label': 'Pass Completion %',
                    'columns': ['pass_completion_pct', 'passes_pct', 'pass_completion', 'pass_pct'],
                    'suffix': '%',
                    'delta_cols': []
                },
                {
                    'label': 'Progressive Passes',
                    'columns': ['progressive_passes', 'prog_passes', 'prog'],
                    'suffix': '',
                    'delta_cols': []
                },
                {
                    'label': 'Tackles',
                    'columns': ['tackles', 'tackles_won', 'tkl', 'tklw'],
                    'suffix': '',
                    'delta_cols': []
                },
                {
                    'label': 'Interceptions',
                    'columns': ['interceptions', 'int'],
                    'suffix': '',
                    'delta_cols': []
                }
            ]
            
            # Display metrics in columns
            cols = st.columns(len(metrics_config))
            
            for idx, metric in enumerate(metrics_config):
                with cols[idx]:
                    value = get_stat_value(df, selected_player, player_col, metric['columns'])
                    
                    # Calculate delta vs league average
                    delta = None
                    delta_color = "off"
                    
                    found_col = None
                    for col in metric['columns']:
                        found_col = find_column(df, [col])
                        if found_col:
                            break
                    
                    if found_col:
                        all_values = pd.to_numeric(df[found_col], errors='coerce').dropna()
                        if len(all_values) > 0:
                            league_avg = all_values.mean()
                            if league_avg != 0:
                                pct_diff = ((value - league_avg) / league_avg) * 100
                                delta = f"{pct_diff:+.1f}% vs avg"
                                delta_color = "normal" if pct_diff >= 0 else "inverse"
                    
                    display_value = f"{value:.1f}{metric['suffix']}" if value != int(value) else f"{int(value)}{metric['suffix']}"
                    
                    st.metric(
                        label=metric['label'],
                        value=display_value,
                        delta=delta,
                        delta_color=delta_color
                    )
            
            # =================================================================
            # VISUALIZATIONS
            # =================================================================
            st.markdown('<div class="section-header">📊 Visualizations</div>', unsafe_allow_html=True)
            
            viz_col1, viz_col2 = st.columns(2)
            
            # ---------------------------------------------------------------
            # RADAR CHART
            # ---------------------------------------------------------------
            with viz_col1:
                st.markdown("##### 🕸️ Player Profile (Radar Chart)")
                
                categories, player_values, league_avg = prepare_radar_data(df, selected_player, player_col)
                
                if categories and player_values:
                    fig_radar = go.Figure()
                    
                    # Add player data
                    fig_radar.add_trace(go.Scatterpolar(
                        r=player_values + [player_values[0]],  # Close the polygon
                        theta=categories + [categories[0]],
                        fill='toself',
                        fillcolor='rgba(59, 130, 246, 0.3)',
                        line=dict(color='#3b82f6', width=2),
                        name=selected_player
                    ))
                    
                    # Add league average reference
                    fig_radar.add_trace(go.Scatterpolar(
                        r=league_avg + [league_avg[0]],
                        theta=categories + [categories[0]],
                        fill='toself',
                        fillcolor='rgba(156, 163, 175, 0.2)',
                        line=dict(color='#9ca3af', width=2, dash='dash'),
                        name='League Average'
                    ))
                    
                    fig_radar.update_layout(
                        polar=dict(
                            radialaxis=dict(
                                visible=True,
                                range=[0, 100],
                                showline=False,
                                tickfont=dict(size=10)
                            ),
                            angularaxis=dict(
                                tickfont=dict(size=11, color='#374151')
                            )
                                          
