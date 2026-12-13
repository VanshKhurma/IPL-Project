import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import numpy as np
import base64
from PIL import Image
import io
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from matplotlib.patches import Polygon
import warnings
warnings.filterwarnings('ignore')

from IPLPlayerAnalysis import IPLPlayerAnalysis

st.set_page_config(
    page_title="IPL Player Analysis Dashboard",
    page_icon="🏏",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #ff6b4a;
        text-align: center;
        margin-bottom: 1rem;
        font-weight: bold;
    }
    .sub-header {
        font-size: 1.8rem;
        color: #2c3e50;
        margin-bottom: 1rem;
        font-weight: bold;
    }
    .card {
        padding: 1.5rem;
        border-radius: 0.5rem;
        background-color: #f8f9fa;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        margin-bottom: 1rem;
    }
    .stat-label {
        font-weight: bold;
        color: #495057;
    }
    .stat-value {
        font-size: 1.2rem;
        color: #1e88e5;
        font-weight: bold;
    }
    .highlight {
        background-color: #ffe0b2;
        padding: 0.2rem 0.5rem;
        border-radius: 0.3rem;
    }
    .sidebar-header {
        font-size: 1.5rem;
        font-weight: bold;
        color: #2c3e50;
        margin-bottom: 1rem;
    }
    .footer {
        text-align: center;
        margin-top: 2rem;
        padding-top: 1rem;
        border-top: 1px solid #e0e0e0;
        color: #757575;
        font-size: 0.9rem;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
    }
    .stTabs [data-baseweb="tab"] {
        padding: 10px 20px;
        background-color: #f1f3f6;
        border-radius: 5px 5px 0 0;
    }
    .stTabs [aria-selected="true"] {
        background-color: #4e8df5;
        color: white;
    }
</style>
""", unsafe_allow_html=True)

def create_header():
    col1, col2, col3 = st.columns([1, 3, 1])
    with col2:
        st.markdown('<div class="main-header">🏏 IPL Player Analysis Dashboard</div>', unsafe_allow_html=True)
        st.markdown('<p style="text-align: center;">Analyze and compare IPL cricket players performance across seasons</p>', unsafe_allow_html=True)
    st.markdown("<hr>", unsafe_allow_html=True)

def player_analysis_section(ipl_analysis):
    st.markdown('<div class="sub-header">Player Analysis</div>', unsafe_allow_html=True)
    
    all_players = sorted(ipl_analysis.df['Player_Name'].unique())
    
    selected_player = st.selectbox("Select a player to analyze:", all_players)
    
    if st.button("Analyze Player"):
        with st.spinner(f"Analyzing {selected_player}'s performance data..."):
            player_stats = ipl_analysis.get_player_stats(selected_player)
            
            if player_stats is not None:
                tab1, tab2, tab3 = st.tabs(["📊 Stats", "📈 Visualizations", "📝 Career Summary"])
                
                with tab1:
                    display_player_stats(player_stats, selected_player)
                
                with tab2:
                    st.pyplot(create_player_visualization(player_stats, selected_player), use_container_width=True)
                
                with tab3:
                    display_career_summary(player_stats, selected_player)
            else:
                st.error(f"Player '{selected_player}' not found in the dataset.")

def display_player_stats(player_stats, player_name):
    st.markdown(f'<div class="sub-header">{player_name} Statistics</div>', unsafe_allow_html=True)
    
    seasons = player_stats['Year'].nunique()
    total_runs = player_stats['Runs_Scored'].sum()
    total_matches_batted = player_stats['Matches_Batted'].sum()
    total_wickets = player_stats['Wickets_Taken'].sum()
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<p class="stat-label">Seasons</p>', unsafe_allow_html=True)
        st.markdown(f'<p class="stat-value">{seasons}</p>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<p class="stat-label">Total Runs</p>', unsafe_allow_html=True)
        st.markdown(f'<p class="stat-value">{total_runs}</p>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col3:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<p class="stat-label">Matches Batted</p>', unsafe_allow_html=True)
        st.markdown(f'<p class="stat-value">{total_matches_batted}</p>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col4:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<p class="stat-label">Wickets Taken</p>', unsafe_allow_html=True)
        st.markdown(f'<p class="stat-value">{total_wickets}</p>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown("### Season-wise Performance")
    season_stats = player_stats.sort_values('Year', ascending=False)[
        ['Year', 'Runs_Scored', 'Batting_Average', 'Batting_Strike_Rate', 
         'Wickets_Taken', 'Economy_Rate']]
    
    season_stats = season_stats.rename(columns={
        'Year': 'Season',
        'Runs_Scored': 'Runs',
        'Batting_Average': 'Avg',
        'Batting_Strike_Rate': 'SR',
        'Wickets_Taken': 'Wickets',
        'Economy_Rate': 'Econ'
    })
    
    for col in ['Avg', 'SR', 'Econ']:
        if col in season_stats.columns:
            season_stats[col] = season_stats[col].round(2)
    
    st.dataframe(
        season_stats,
        hide_index=True,
        use_container_width=True
    )


def get_radar_data(player_stats):
    """Calculate radar chart metrics for a player"""
    career = player_stats.copy()
    
    metrics = {
        'Batting': min(career['Runs_Scored'].sum() / 5000, 1),  
        'Strike Rate': min(career['Batting_Strike_Rate'].mean() / 200, 1),  
        'Bowling': min(career['Wickets_Taken'].sum() / 100, 1),  
        'Economy': 1 - min(career['Economy_Rate'].mean() / 12, 1),  
        'Fielding': min((career['Catches_Taken'].sum() + career['Stumpings'].sum()) / 100, 1),  
        'Consistency': min(career['Batting_Average'].mean() / 50, 1)  
    }
    
    metrics = {k: 0 if pd.isna(v) else v for k, v in metrics.items()}
    
    categories = list(metrics.keys())
    values = list(metrics.values())
    
    return {
        'categories': categories,
        'values': values
    }
def create_player_visualization(player_stats, player_name):
    """Create comprehensive player visualization using matplotlib and seaborn"""
    
    player_stats = player_stats.copy()
    player_stats['Year'] = pd.to_numeric(player_stats['Year'], errors='coerce')
    player_stats = player_stats.sort_values('Year')
    
    fig = plt.figure(figsize=(18, 12))
    
    colors = {
        'runs': '#4169E1',     
        'wickets': '#2E8B57',  
        'strike_rate': '#DC143C', 
        'fours': '#6495ED',     
        'sixes': '#FF7F50'     
    }
    
    ax1 = plt.subplot(2, 3, 1)
    years_str = player_stats['Year'].astype(str)
    runs = player_stats['Runs_Scored']
    
    bars1 = ax1.bar(years_str, runs, color=colors['runs'], alpha=0.8)
    ax1.set_title('Runs by Season', fontsize=14, fontweight='bold')
    ax1.set_xlabel('Season')
    ax1.set_ylabel('Runs Scored')
    ax1.tick_params(axis='x', rotation=45)
    
    for bar in bars1:
        height = bar.get_height()
        if height > 0:
            ax1.text(bar.get_x() + bar.get_width()/2., height + max(runs)*0.01,
                    f'{int(height)}', ha='center', va='bottom', fontsize=10)
    
    ax2 = plt.subplot(2, 3, 2)
    wickets = player_stats['Wickets_Taken']
    
    if wickets.sum() > 0:
        bars2 = ax2.bar(years_str, wickets, color=colors['wickets'], alpha=0.8)
        ax2.set_title('Wickets by Season', fontsize=14, fontweight='bold')
        ax2.set_xlabel('Season')
        ax2.set_ylabel('Wickets Taken')
        ax2.tick_params(axis='x', rotation=45)
        
        for bar in bars2:
            height = bar.get_height()
            if height > 0:
                ax2.text(bar.get_x() + bar.get_width()/2., height + max(wickets)*0.01,
                        f'{int(height)}', ha='center', va='bottom', fontsize=10)
    else:
        ax2.text(0.5, 0.5, 'No bowling data available', 
                transform=ax2.transAxes, ha='center', va='center', 
                fontsize=12, style='italic')
        ax2.set_title('Wickets by Season', fontsize=14, fontweight='bold')
        ax2.set_xlim(0, 1)
        ax2.set_ylim(0, 1)
    
    ax3 = plt.subplot(2, 3, 3)
    strike_rates = player_stats['Batting_Strike_Rate']
    
    ax3.plot(years_str, strike_rates, marker='o', linewidth=2, markersize=8, 
             color=colors['strike_rate'], markerfacecolor=colors['strike_rate'], 
             markeredgecolor='white', markeredgewidth=2)
    ax3.set_title('Batting Strike Rate Trend', fontsize=14, fontweight='bold')
    ax3.set_xlabel('Season')
    ax3.set_ylabel('Strike Rate')
    ax3.tick_params(axis='x', rotation=45)
    ax3.grid(True, alpha=0.3)
    
    ax4 = plt.subplot(2, 3, 4)
    
    if wickets.sum() > 0:
        player_stats_clean = player_stats.dropna(subset=['Runs_Scored', 'Wickets_Taken'])
        if not player_stats_clean.empty:
            scatter = ax4.scatter(player_stats_clean['Runs_Scored'], 
                                 player_stats_clean['Wickets_Taken'],
                                 c=player_stats_clean['Year'], 
                                 cmap='viridis', s=100, alpha=0.8, edgecolors='white')
            
            for i, year in enumerate(player_stats_clean['Year']):
                ax4.annotate(f'{int(year)}', 
                           (player_stats_clean['Runs_Scored'].iloc[i], 
                            player_stats_clean['Wickets_Taken'].iloc[i]),
                           textcoords="offset points", xytext=(0,10), ha='center', fontsize=9)
            
            plt.colorbar(scatter, ax=ax4, label='Year')
            ax4.set_title('Batting vs Bowling Performance', fontsize=14, fontweight='bold')
            ax4.set_xlabel('Runs Scored')
            ax4.set_ylabel('Wickets Taken')
        else:
            ax4.text(0.5, 0.5, 'No complete data available', 
                    transform=ax4.transAxes, ha='center', va='center', 
                    fontsize=12, style='italic')
            ax4.set_xlim(0, 1)
            ax4.set_ylim(0, 1)
    else:
        ax4.text(0.5, 0.5, 'No bowling data available', 
                transform=ax4.transAxes, ha='center', va='center', 
                fontsize=12, style='italic')
        ax4.set_title('Batting vs Bowling Performance', fontsize=14, fontweight='bold')
        ax4.set_xlim(0, 1)
        ax4.set_ylim(0, 1)
    
    ax5 = plt.subplot(2, 3, 5)
    boundaries = player_stats.groupby('Year')[['Fours', 'Sixes']].sum().reset_index()
    
    if boundaries['Fours'].sum() > 0 or boundaries['Sixes'].sum() > 0:
        x_pos = np.arange(len(boundaries))
        width = 0.35
        
        bars_fours = ax5.bar(x_pos - width/2, boundaries['Fours'], width, 
                            label='Fours', color=colors['fours'], alpha=0.8)
        bars_sixes = ax5.bar(x_pos + width/2, boundaries['Sixes'], width, 
                            label='Sixes', color=colors['sixes'], alpha=0.8)
        
        ax5.set_title('Boundaries Analysis', fontsize=14, fontweight='bold')
        ax5.set_xlabel('Season')
        ax5.set_ylabel('Count')
        ax5.set_xticks(x_pos)
        ax5.set_xticklabels(boundaries['Year'].astype(str), rotation=45)
        ax5.legend()
        
        for bars in [bars_fours, bars_sixes]:
            for bar in bars:
                height = bar.get_height()
                if height > 0:
                    ax5.text(bar.get_x() + bar.get_width()/2., height + 0.5,
                            f'{int(height)}', ha='center', va='bottom', fontsize=9)
    else:
        ax5.text(0.5, 0.5, 'No boundaries data available', 
                transform=ax5.transAxes, ha='center', va='center', 
                fontsize=12, style='italic')
        ax5.set_title('Boundaries Analysis', fontsize=14, fontweight='bold')
        ax5.set_xlim(0, 1)
        ax5.set_ylim(0, 1)
    
    ax6 = plt.subplot(2, 3, 6, projection='polar')
    radar_data = get_radar_data(player_stats)
    
    categories = radar_data['categories']
    values = radar_data['values']
    N = len(categories)
    
    angles = [n / float(N) * 2 * np.pi for n in range(N)]
    angles += angles[:1]  
    values += values[:1]  
    ax6.plot(angles, values, 'o-', linewidth=2, label=player_name, color='#1E90FF')
    ax6.fill(angles, values, alpha=0.25, color='#1E90FF')
    
    ax6.set_xticks(angles[:-1])
    ax6.set_xticklabels(categories)
    ax6.set_ylim(0, 1)
    
    ax6.set_yticks([0.2, 0.4, 0.6, 0.8, 1.0])
    ax6.set_yticklabels(['20%', '40%', '60%', '80%', '100%'], fontsize=8)
    ax6.grid(True)
    
    ax6.set_title('Performance Radar', fontsize=14, fontweight='bold', pad=20)
    
    overall_rating = sum(radar_data['values']) / len(radar_data['values']) * 100
    ax6.text(0, 0, f'{overall_rating:.1f}%', ha='center', va='center', 
             fontsize=12, fontweight='bold', 
             bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.8))
    
    fig.suptitle(f'Performance Analysis: {player_name}', fontsize=20, fontweight='bold', y=0.98)
    
    plt.tight_layout()
    plt.subplots_adjust(top=0.88, hspace=0.4, wspace=0.3)
    
    return fig

def display_career_summary(player_stats, player_name):
    st.markdown(f'<div class="sub-header">{player_name} Career Summary</div>', unsafe_allow_html=True)
    
    seasons = player_stats['Year'].nunique()
    total_runs = player_stats['Runs_Scored'].sum()
    total_matches_batted = player_stats['Matches_Batted'].sum()
    total_not_outs = player_stats['Not_Outs'].sum()
    total_balls_faced = player_stats['Balls_Faced'].sum()
    highest_score = player_stats['Highest_Score'].max()
    
    total_dismissals = total_matches_batted - total_not_outs
    career_avg = total_runs / total_dismissals if total_dismissals > 0 else total_runs
    
    career_sr = (total_runs / total_balls_faced * 100) if total_balls_faced > 0 else 0
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### Batting Career")
        st.markdown('<div class="card">', unsafe_allow_html=True)
        
        metrics = [
            ("Total Seasons", f"{seasons}"),
            ("Total Matches Batted", f"{total_matches_batted}"),
            ("Total Runs", f"{total_runs}"),
            ("Highest Score", f"{highest_score}"),
            ("Career Batting Average", f"{career_avg:.2f}"),
            ("Career Strike Rate", f"{career_sr:.2f}"),
            ("Centuries", f"{player_stats['Centuries'].sum()}"),
            ("Half Centuries", f"{player_stats['Half_Centuries'].sum()}"),
            ("Fours", f"{player_stats['Fours'].sum()}"),
            ("Sixes", f"{player_stats['Sixes'].sum()}")
        ]
        
        for label, value in metrics:
            st.markdown(f"**{label}:** {value}")
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        total_wickets = player_stats['Wickets_Taken'].sum()
        total_matches_bowled = player_stats['Matches_Bowled'].sum()
        
        if total_matches_bowled > 0:
            st.markdown("### Bowling Career")
            st.markdown('<div class="card">', unsafe_allow_html=True)
            
            total_runs_conceded = player_stats['Runs_Conceded'].sum()
            total_balls_bowled = player_stats['Balls_Bowled'].sum()
            total_overs = total_balls_bowled / 6
            
            bowling_avg = total_runs_conceded / total_wickets if total_wickets > 0 else float('inf')
            economy = total_runs_conceded / total_overs if total_overs > 0 else 0
            bowling_sr = total_balls_bowled / total_wickets if total_wickets > 0 else float('inf')
            
            metrics = [
                ("Total Matches Bowled", f"{total_matches_bowled}"),
                ("Total Wickets", f"{total_wickets}"),
                ("Career Bowling Average", f"{bowling_avg:.2f}"),
                ("Career Economy Rate", f"{economy:.2f}"),
                ("Career Bowling Strike Rate", f"{bowling_sr:.2f}"),
                ("4-Wicket Hauls", f"{player_stats['Four_Wicket_Hauls'].sum()}"),
                ("5-Wicket Hauls", f"{player_stats['Five_Wicket_Hauls'].sum()}")
            ]
            
            for label, value in metrics:
                st.markdown(f"**{label}:** {value}")
            
            st.markdown('</div>', unsafe_allow_html=True)
        
        total_catches = player_stats['Catches_Taken'].sum()
        total_stumpings = player_stats['Stumpings'].sum()
        
        if total_catches > 0 or total_stumpings > 0:
            st.markdown("### Fielding Career")
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown(f"**Total Catches:** {total_catches}")
            st.markdown(f"**Total Stumpings:** {total_stumpings}")
            st.markdown('</div>', unsafe_allow_html=True)

def player_comparison_section(ipl_analysis):
    st.markdown('<div class="sub-header">Player Comparison</div>', unsafe_allow_html=True)
    
    all_players = sorted(ipl_analysis.df['Player_Name'].unique())
    
    st.markdown("Select 2-5 players to compare:")
    
    col1, col2 = st.columns(2)
    
    with col1:
        player1 = st.selectbox("Player 1:", all_players, index=0, key="player1")
        player2 = st.selectbox("Player 2:", all_players, index=min(1, len(all_players)-1), key="player2")
    
    with col2:
        player3 = st.selectbox("Player 3 (Optional):", ["None"] + all_players, index=0, key="player3")
        player4 = st.selectbox("Player 4 (Optional):", ["None"] + all_players, index=0, key="player4")
    
    player5 = st.selectbox("Player 5 (Optional):", ["None"] + all_players, index=0, key="player5")
    
    selected_players = [player1, player2]
    if player3 != "None":
        selected_players.append(player3)
    if player4 != "None":
        selected_players.append(player4)
    if player5 != "None":
        selected_players.append(player5)
    
    if st.button("Compare Players"):
        with st.spinner("Comparing players..."):
            all_exist = True
            for player in selected_players:
                if not ipl_analysis.player_exists(player):
                    st.error(f"Player '{player}' not found in the dataset.")
                    all_exist = False
            
            if all_exist:
                comparison_data = []
                
                for player in selected_players:
                    player_stats = ipl_analysis.get_player_stats(player)
                    
                    player_metrics = {
                        'Player_Name': player,
                        'Seasons': player_stats['Year'].nunique(),
                        'Total_Matches_Batted': player_stats['Matches_Batted'].sum(),
                        'Total_Runs': player_stats['Runs_Scored'].sum(),
                        'Batting_Average': player_stats['Batting_Average'].mean(),
                        'Batting_Strike_Rate': player_stats['Batting_Strike_Rate'].mean(),
                        'Highest_Score': player_stats['Highest_Score'].max(),
                        'Centuries': player_stats['Centuries'].sum(),
                        'Half_Centuries': player_stats['Half_Centuries'].sum(),
                        'Fours': player_stats['Fours'].sum(),
                        'Sixes': player_stats['Sixes'].sum(),
                        'Matches_Bowled': player_stats['Matches_Bowled'].sum(),
                        'Wickets': player_stats['Wickets_Taken'].sum(),
                        'Bowling_Average': player_stats['Bowling_Average'].mean(),
                        'Economy_Rate': player_stats['Economy_Rate'].mean(),
                        'Bowling_Strike_Rate': player_stats['Bowling_Strike_Rate'].mean(),
                        'Catches': player_stats['Catches_Taken'].sum(),
                        'Stumpings': player_stats['Stumpings'].sum()
                    }
                    
                    comparison_data.append(player_metrics)
                
                comparison_df = pd.DataFrame(comparison_data)
                
                tab1, tab2 = st.tabs(["📊 Stats Comparison", "📈 Visual Comparison"])
                
                with tab1:
                    display_comparison_table(comparison_df)
                
                with tab2:
                    metrics = ['Total_Runs', 'Batting_Average', 'Batting_Strike_Rate', 
                              'Wickets', 'Bowling_Average', 'Economy_Rate']
                    st.pyplot(create_comparison_visualization(comparison_df, metrics), use_container_width=True)

def display_comparison_table(comparison_df):
    st.markdown("### Player Stats Comparison")
    
    display_df = comparison_df.copy()
    
    numeric_cols = ['Batting_Average', 'Batting_Strike_Rate', 
                    'Bowling_Average', 'Economy_Rate', 'Bowling_Strike_Rate']
    
    for col in numeric_cols:
        if col in display_df.columns:
            display_df[col] = display_df[col].round(2)
    
    display_df = display_df.rename(columns={
        'Player_Name': 'Player',
        'Total_Matches_Batted': 'Matches Batted',
        'Total_Runs': 'Runs',
        'Batting_Average': 'Batting Avg',
        'Batting_Strike_Rate': 'Strike Rate',
        'Highest_Score': 'Highest',
        'Centuries': '100s',
        'Half_Centuries': '50s',
        'Matches_Bowled': 'Matches Bowled',
        'Wickets': 'Wickets',
        'Bowling_Average': 'Bowling Avg',
        'Economy_Rate': 'Economy',
        'Bowling_Strike_Rate': 'Bowling SR',
        'Catches': 'Catches',
        'Stumpings': 'Stumpings'
    })
    
    batting_df = display_df[['Player', 'Seasons', 'Matches Batted', 'Runs', 
                            'Batting Avg', 'Strike Rate', 'Highest', '100s', '50s']]
    
    bowling_df = display_df[['Player', 'Matches Bowled', 'Wickets', 
                            'Bowling Avg', 'Economy', 'Bowling SR']]
    
    other_df = display_df[['Player', 'Catches', 'Stumpings', 'Fours', 'Sixes']]
    
    stat_tab1, stat_tab2, stat_tab3 = st.tabs(["Batting", "Bowling", "Other Stats"])
    
    with stat_tab1:
        st.dataframe(batting_df.set_index('Player'), use_container_width=True)
    
    with stat_tab2:
        st.dataframe(bowling_df.set_index('Player'), use_container_width=True)
    
    with stat_tab3:
        st.dataframe(other_df.set_index('Player'), use_container_width=True)

def create_comparison_visualization(comparison_df, metrics=None):
    """
    Plot comparison charts for multiple players using Matplotlib and Seaborn,
    matching the style of the IPLPlayerAnalysis class
    
    Parameters:
    -----------
    comparison_df : pandas.DataFrame
        DataFrame containing player comparison metrics
    metrics : list, optional
        List of metrics to compare. If None, default metrics will be used.
        
    Returns:
    --------
    fig : matplotlib.figure.Figure
        The figure containing the comparison visualizations
    """
    import matplotlib.pyplot as plt
    import seaborn as sns
    import numpy as np
    from matplotlib.gridspec import GridSpec
    
    plt.style.use('seaborn-v0_8-whitegrid')
    
    fig = plt.figure(figsize=(18, 12))
    gs = GridSpec(2, 2, figure=fig)
    
    num_players = len(comparison_df)
    
    if metrics is None:
        metrics = [
            'Total_Runs', 'Batting_Average', 'Batting_Strike_Rate', 
            'Wickets', 'Bowling_Average', 'Economy_Rate'
        ]
    
    player_colors = sns.color_palette("husl", num_players)
    
    ax1 = plt.subplot(gs[0, 0])
    batting_metrics = ['Total_Runs', 'Batting_Average', 'Batting_Strike_Rate']
    batting_metrics = [m for m in batting_metrics if m in comparison_df.columns]
    
    batting_df = comparison_df.melt(id_vars='Player_Name', 
                                  value_vars=batting_metrics,
                                  var_name='Metric', value_name='Value')
    sns.barplot(x='Metric', y='Value', hue='Player_Name', data=batting_df, 
              palette=player_colors, ax=ax1)
    ax1.set_title('Batting Comparison', fontsize=12, fontweight='bold')
    ax1.set_xlabel('')
    ax1.set_ylabel('Value')
    ax1.tick_params(axis='x', rotation=30)
    ax1.legend(title='Player')
    
    ax2 = plt.subplot(gs[0, 1])
    bowling_metrics = ['Wickets', 'Bowling_Average', 'Economy_Rate']
    bowling_metrics = [m for m in bowling_metrics if m in comparison_df.columns]
    
    bowling_df = comparison_df.melt(id_vars='Player_Name', 
                                  value_vars=bowling_metrics,
                                  var_name='Metric', value_name='Value')
    sns.barplot(x='Metric', y='Value', hue='Player_Name', data=bowling_df, 
              palette=player_colors, ax=ax2)
    ax2.set_title('Bowling Comparison', fontsize=12, fontweight='bold')
    ax2.set_xlabel('')
    ax2.set_ylabel('Value')
    ax2.tick_params(axis='x', rotation=30)
    ax2.legend(title='Player')
    
    ax3 = plt.subplot(gs[1, 0])
    boundary_metrics = ['Fours', 'Sixes']
    boundary_metrics = [m for m in boundary_metrics if m in comparison_df.columns]
    
    if any(metric in comparison_df.columns for metric in boundary_metrics):
        boundaries_df = comparison_df.melt(id_vars='Player_Name', 
                                         value_vars=boundary_metrics,
                                         var_name='Boundary_Type', value_name='Count')
        sns.barplot(x='Player_Name', y='Count', hue='Boundary_Type', 
                   data=boundaries_df, palette=['cornflowerblue', 'coral'], ax=ax3)
        ax3.set_title('Boundaries Comparison', fontsize=12, fontweight='bold')
        ax3.set_xlabel('')
        ax3.set_ylabel('Count')
        ax3.legend(title='Boundary Type')
    else:
        ax3.text(0.5, 0.5, "No boundaries data available", 
               horizontalalignment='center', verticalalignment='center', transform=ax3.transAxes)
    
    ax4 = plt.subplot(gs[1, 1], polar=True)
    
    categories = ['Batting', 'Strike_Rate', 'Bowling', 'Economy', 'Fielding', 'Consistency']
    
    radar_mapping = {
        'Batting': 'Total_Runs',
        'Strike_Rate': 'Batting_Strike_Rate',
        'Bowling': 'Wickets',
        'Economy': 'Economy_Rate', 
        'Fielding': 'Catches',
        'Consistency': 'Batting_Average'
    }
    
    max_values = {
        'Total_Runs': 5000,
        'Batting_Strike_Rate': 200,
        'Wickets': 100,
        'Economy_Rate': 12,
        'Catches': 100,
        'Batting_Average': 50
    }
    
    N = len(categories)
    
    angles = [n / float(N) * 2 * np.pi for n in range(N)]
    angles += [angles[0]]  
    
    for i, (_, player) in enumerate(comparison_df.iterrows()):
        values = []
        for cat in categories:
            col = radar_mapping[cat]
            if col in player.index and not pd.isna(player[col]):
                if col == 'Economy_Rate':
                    values.append(1 - min(player[col] / max_values[col], 1))
                else:
                    values.append(min(player[col] / max_values[col], 1))
            else:
                values.append(0)
        
        values += [values[0]]
        
        ax4.plot(angles, values, linewidth=2, linestyle='solid', 
               label=player['Player_Name'], color=player_colors[i])
        ax4.fill(angles, values, alpha=0.1, color=player_colors[i])
    
    ax4.set_xticks(angles[:-1])
    ax4.set_xticklabels(categories)
    
    ax4.set_yticklabels([])
    ax4.set_title('All-Round Performance Comparison', fontsize=12, fontweight='bold')
    ax4.legend(loc='upper right', bbox_to_anchor=(0.1, 0.1))
    
    plt.tight_layout()
    plt.suptitle("Player Comparison Analysis", fontsize=16, fontweight='bold', y=1.05)
    
    return fig

def display_team_analysis(team_stats, team_name):
    st.markdown(f'<div class="sub-header">{team_name} Analysis</div>', unsafe_allow_html=True)
    
    top_batsmen = team_stats.sort_values('Runs_Scored', ascending=False).head(5)
    top_bowlers = team_stats.sort_values('Wickets_Taken', ascending=False).head(5)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### Top Batsmen")
        batsmen_df = top_batsmen[['Player_Name', 'Runs_Scored', 'Batting_Average', 'Batting_Strike_Rate']]
        batsmen_df.columns = ['Player', 'Runs', 'Average', 'Strike Rate']
        batsmen_df['Average'] = batsmen_df['Average'].round(2)
        batsmen_df['Strike Rate'] = batsmen_df['Strike Rate'].round(2)
        st.dataframe(batsmen_df, hide_index=True, use_container_width=True)
        
        fig_batsmen = px.bar(
            top_batsmen, 
            x='Player_Name', 
            y='Runs_Scored',
            title=f"Top Run Scorers for {team_name}",
            labels={'Player_Name': 'Player', 'Runs_Scored': 'Runs'},
            color_discrete_sequence=['royalblue']
        )
        st.pyplot(fig_batsmen, use_container_width=True)
    
    with col2:
        st.markdown("### Top Bowlers")
        bowlers_df = top_bowlers[['Player_Name', 'Wickets_Taken', 'Bowling_Average', 'Economy_Rate']]
        bowlers_df.columns = ['Player', 'Wickets', 'Average', 'Economy']
        bowlers_df['Average'] = bowlers_df['Average'].round(2)
        bowlers_df['Economy'] = bowlers_df['Economy'].round(2)
        st.dataframe(bowlers_df, hide_index=True, use_container_width=True)
        
        fig_bowlers = px.bar(
            top_bowlers, 
            x='Player_Name', 
            y='Wickets_Taken',
            title=f"Top Wicket Takers for {team_name}",
            labels={'Player_Name': 'Player', 'Wickets_Taken': 'Wickets'},
            color_discrete_sequence=['seagreen']
        )
        st.pyplot(fig_bowlers, use_container_width=True)
    
    if 'Year' in team_stats.columns:
        st.markdown("### Team Performance by Season")
        
        season_performance = team_stats.groupby('Year').agg({
            'Runs_Scored': 'sum',
            'Wickets_Taken': 'sum',
            'Player_Name': 'nunique'
        }).reset_index()
        
        season_performance.columns = ['Season', 'Total Runs', 'Total Wickets', 'No. of Players']
        
        tab1, tab2 = st.tabs(["📋 Data", "📈 Chart"])
        
        with tab1:
            st.dataframe(season_performance, hide_index=True, use_container_width=True)
        
        with tab2:
            fig_season = go.Figure()
            
            fig_season.add_trace(go.Scatter(
                x=season_performance['Season'],
                y=season_performance['Total Runs'],
                mode='lines+markers',
                name='Total Runs',
                line=dict(color='royalblue', width=2),
                marker=dict(size=8)
            ))
            
            fig_season.add_trace(go.Scatter(
                x=season_performance['Season'],
                y=season_performance['Total Wickets'] * 20, 
                mode='lines+markers',
                name='Total Wickets (×20)',
                line=dict(color='seagreen', width=2),
                marker=dict(size=8)
            ))
            
            fig_season.update_layout(
                title=f"{team_name} - Performance Trend by Season",
                xaxis_title="Season",
                yaxis_title="Value",
                height=400,
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
            )
            
            st.pyplot(fig_season, use_container_width=True)

def season_records_section(ipl_analysis):
    st.markdown('<div class="sub-header">Season Records</div>', unsafe_allow_html=True)
    
    if 'Year' in ipl_analysis.df.columns:
        all_seasons = sorted(ipl_analysis.df['Year'].dropna().unique())
        
        selected_season = st.selectbox("Select a season:", all_seasons)
        
        if st.button("View Season Records"):
            with st.spinner(f"Processing season {selected_season} records..."):
                season_stats = ipl_analysis.df[ipl_analysis.df['Year'] == selected_season]
                
                if not season_stats.empty:
                    display_season_records(season_stats, selected_season)
                else:
                    st.error(f"Season {selected_season} not found in the dataset.")
    else:
        st.warning("Season information is not available in the dataset.")

def display_season_records(season_stats, season_year):
    st.markdown(f'<div class="sub-header">IPL {season_year} Records</div>', unsafe_allow_html=True)
    
    available_columns = season_stats.columns.tolist()

    
    column_mappings = {
        'team': ['TEAM', 'Team', 'team', 'FRANCHISE', 'Franchise', 'franchise', 'Club', 'CLUB'],
        'player': ['Player_Name', 'Player', 'player', 'PLAYER', 'Name', 'name'],
        'runs': ['Runs_Scored', 'Runs', 'runs', 'RUNS', 'Total_Runs'],
        'wickets': ['Wickets_Taken', 'Wickets', 'wickets', 'WICKETS', 'Total_Wickets'],
        'batting_avg': ['Batting_Average', 'Bat_Avg', 'Average', 'AVG', 'avg'],
        'batting_sr': ['Batting_Strike_Rate', 'Strike_Rate', 'SR', 'sr', 'Bat_SR'],
        'bowling_avg': ['Bowling_Average', 'Bowl_Avg', 'Bowling_AVG'],
        'economy': ['Economy_Rate', 'Economy', 'Econ', 'ECON'],
        'balls_faced': ['Balls_Faced', 'Balls', 'balls', 'BF']
    }
    
    def find_column(key):
        for col in column_mappings.get(key, []):
            if col in available_columns:
                return col
        return None
    
    team_col = find_column('team')
    player_col = find_column('player')
    runs_col = find_column('runs')
    wickets_col = find_column('wickets')
    batting_avg_col = find_column('batting_avg')
    batting_sr_col = find_column('batting_sr')
    bowling_avg_col = find_column('bowling_avg')
    economy_col = find_column('economy')
    balls_faced_col = find_column('balls_faced')
    
    if not player_col:
        st.error("Player name column not found. Please check your data structure.")
        return
    
    if not runs_col:
        st.error("Runs column not found. Please check your data structure.")
        return
    
    top_run_scorers = season_stats.sort_values(runs_col, ascending=False).head(10)
    
    if wickets_col:
        top_wicket_takers = season_stats.sort_values(wickets_col, ascending=False).head(10)
    else:
        top_wicket_takers = pd.DataFrame() 
    
    tab1, tab2, tab3, tab4 = st.tabs(["🏏 Top Run Scorers", "🎯 Top Wicket Takers", "💥 Highest Strike Rates", "📊 Team Stats"])
    
    with tab1:
        st.markdown(f"### Top Run Scorers of IPL {season_year}")
        
        runs_columns = [player_col, runs_col]
        runs_display_names = ['Player', 'Runs']
        
        if team_col:
            runs_columns.insert(1, team_col)
            runs_display_names.insert(1, 'Team')
        
        if batting_avg_col:
            runs_columns.append(batting_avg_col)
            runs_display_names.append('Average')
        
        if batting_sr_col:
            runs_columns.append(batting_sr_col)
            runs_display_names.append('Strike Rate')
        
        runs_df = top_run_scorers[runs_columns].copy()
        runs_df.columns = runs_display_names
        
        if 'Average' in runs_df.columns:
            runs_df['Average'] = runs_df['Average'].round(2)
        if 'Strike Rate' in runs_df.columns:
            runs_df['Strike Rate'] = runs_df['Strike Rate'].round(2)
        
        st.dataframe(runs_df, hide_index=True, use_container_width=True)
        
        fig_runs = px.bar(
            top_run_scorers,
            x=player_col,
            y=runs_col,
            color=team_col if team_col else None,
            title=f"Top Run Scorers of IPL {season_year}",
            labels={player_col: 'Player', runs_col: 'Runs'},
            height=500
        )
        
        fig_runs.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig_runs, use_container_width=True)
    
    with tab2:
        if not top_wicket_takers.empty:
            st.markdown(f"### Top Wicket Takers of IPL {season_year}")
            
            wickets_columns = [player_col, wickets_col]
            wickets_display_names = ['Player', 'Wickets']
            
            if team_col:
                wickets_columns.insert(1, team_col)
                wickets_display_names.insert(1, 'Team')
            
            if bowling_avg_col:
                wickets_columns.append(bowling_avg_col)
                wickets_display_names.append('Average')
            
            if economy_col:
                wickets_columns.append(economy_col)
                wickets_display_names.append('Economy')
            
            wickets_df = top_wicket_takers[wickets_columns].copy()
            wickets_df.columns = wickets_display_names
            
            if 'Average' in wickets_df.columns:
                wickets_df['Average'] = wickets_df['Average'].round(2)
            if 'Economy' in wickets_df.columns:
                wickets_df['Economy'] = wickets_df['Economy'].round(2)
            
            st.dataframe(wickets_df, hide_index=True, use_container_width=True)
            
            fig_wickets = px.bar(
                top_wicket_takers,
                x=player_col,
                y=wickets_col,
                color=team_col if team_col else None,
                title=f"Top Wicket Takers of IPL {season_year}",
                labels={player_col: 'Player', wickets_col: 'Wickets'},
                height=500
            )
            
            fig_wickets.update_layout(xaxis_tickangle=-45)
            st.plotly_chart(fig_wickets, use_container_width=True)
        else:
            st.warning("Wickets data is not available for this season.")
    
    with tab3:
        if batting_sr_col:
            st.markdown(f"### Highest Strike Rates of IPL {season_year}")
            
            min_runs = 100
            qualified_batsmen = season_stats[season_stats[runs_col] >= min_runs]
            
            if not qualified_batsmen.empty:
                top_strike_rates = qualified_batsmen.sort_values(batting_sr_col, ascending=False).head(10)
                
                sr_columns = [player_col, batting_sr_col, runs_col]
                sr_display_names = ['Player', 'Strike Rate', 'Runs']
                
                if team_col:
                    sr_columns.insert(1, team_col)
                    sr_display_names.insert(1, 'Team')
                
                if balls_faced_col:
                    sr_columns.append(balls_faced_col)
                    sr_display_names.append('Balls Faced')
                
                sr_df = top_strike_rates[sr_columns].copy()
                sr_df.columns = sr_display_names
                
                sr_df['Strike Rate'] = sr_df['Strike Rate'].round(2)
                
                st.dataframe(sr_df, hide_index=True, use_container_width=True)
                
                fig_sr = px.bar(
                    top_strike_rates,
                    x=player_col,
                    y=batting_sr_col,
                    color=team_col if team_col else None,
                    title=f"Highest Strike Rates of IPL {season_year} (min. {min_runs} runs)",
                    labels={player_col: 'Player', batting_sr_col: 'Strike Rate'},
                    height=500
                )
                
                fig_sr.update_layout(xaxis_tickangle=-45)
                st.plotly_chart(fig_sr, use_container_width=True)
            else:
                st.warning(f"No players found with minimum {min_runs} runs for strike rate analysis.")
        else:
            st.warning("Strike rate data is not available for this season.")
    
    with tab4:
        if team_col:
            st.markdown(f"### Team Statistics for IPL {season_year}")
            
            agg_dict = {runs_col: 'sum', player_col: 'nunique'}
            display_names = ['Team', 'Total Runs', 'No. of Players']
            
            if wickets_col:
                agg_dict[wickets_col] = 'sum'
                display_names.insert(2, 'Total Wickets')
            
            team_stats = season_stats.groupby(team_col).agg(agg_dict).reset_index()
            team_stats.columns = display_names
            
            fig_team = px.line_polar(
                team_stats, 
                r='Total Runs',
                theta='Team',
                line_close=True,
                title=f"Team Run Distribution - IPL {season_year}",
                height=600,
                color_discrete_sequence=px.colors.qualitative.Bold
            )
            
            fig_team.update_traces(fill='toself')
            
            col1, col2 = st.columns([2, 3])
            
            with col1:
                st.dataframe(team_stats, hide_index=True, use_container_width=True)
            
            with col2:
                st.plotly_chart(fig_team, use_container_width=True)
        else:
            st.warning("Team information is not available for this season.")

def debug_dataframe_columns(df, df_name="DataFrame"):
    """
    Helper function to debug and display DataFrame column information
    """
    st.write(f"### {df_name} Column Information")
    st.write(f"**Shape:** {df.shape}")
    st.write(f"**Columns:** {list(df.columns)}")
    st.write("**Sample data:**")
    st.dataframe(df.head(), use_container_width=True)
    return df.columns.tolist()

def global_search_section(ipl_analysis):
    st.markdown('<div class="sub-header">Global Player Search</div>', unsafe_allow_html=True)
    
    search_query = st.text_input("Search for a player by name or team:", "")
    
    if search_query and len(search_query) >= 3:
        player_matches = ipl_analysis.df[ipl_analysis.df['Player_Name'].str.contains(search_query, case=False, na=False)]
        
        team_matches = pd.DataFrame()
        if 'TEAM' in ipl_analysis.df.columns:
            team_matches = ipl_analysis.df[ipl_analysis.df['TEAM'].str.contains(search_query, case=False, na=False)]
        
        search_results = pd.concat([player_matches, team_matches]).drop_duplicates()
        
        if not search_results.empty:
            st.success(f"Found {len(search_results)} matching records")
            
            agg_dict = {
                'Year': lambda x: list(x.unique()),
                'Runs_Scored': 'sum',
                'Wickets_Taken': 'sum'
            }
            
            if 'TEAM' in search_results.columns:
                agg_dict['TEAM'] = lambda x: list(x.unique())
            
            grouped_results = search_results.groupby('Player_Name').agg(agg_dict).reset_index()
            
            grouped_results['Seasons'] = grouped_results['Year'].apply(lambda x: ', '.join(str(y) for y in sorted(x)))
            
            if 'TEAM' in grouped_results.columns:
                grouped_results['Teams'] = grouped_results['TEAM'].apply(lambda x: ', '.join(set(t for t in x if pd.notna(t))))
                result_df = grouped_results[['Player_Name', 'Seasons', 'Teams', 'Runs_Scored', 'Wickets_Taken']]
                result_df.columns = ['Player', 'Seasons', 'Teams', 'Total Runs', 'Total Wickets']
            else:
                result_df = grouped_results[['Player_Name', 'Seasons', 'Runs_Scored', 'Wickets_Taken']]
                result_df.columns = ['Player', 'Seasons', 'Total Runs', 'Total Wickets']
            
            st.dataframe(result_df, hide_index=True, use_container_width=True)
            
            st.markdown("### Select a player to analyze")
            for player in result_df['Player'].unique():
                if st.button(f"Analyze {player}", key=f"btn_{player}"):
                    with st.spinner(f"Analyzing {player}'s performance data..."):
                        player_stats = ipl_analysis.get_player_stats(player)
                        
                        if player_stats is not None:
                            tab1, tab2, tab3 = st.tabs(["📊 Stats", "📈 Visualizations", "📝 Career Summary"])
                            
                            with tab1:
                                display_player_stats(player_stats, player)
                            
                            with tab2:
                                st.pyplot(create_player_visualization(player_stats, player), use_container_width=True)
                            
                            with tab3:
                                display_career_summary(player_stats, player)
        else:
            st.warning(f"No results found for '{search_query}'")
    elif search_query:
        st.info("Please enter at least 3 characters to search")
def data_insights_section(ipl_analysis):
    st.markdown('<div class="sub-header">Data Insights</div>', unsafe_allow_html=True)
    
    tab1, tab2, tab3 = st.tabs(["🏆 Top Performers", "📈 Performance Trends", "📊 Statistical Analysis"])
    
    with tab1:
        st.markdown("### All-Time Top Performers")
        
        top_run_scorers_all_time = ipl_analysis.df.groupby('Player_Name')['Runs_Scored'].sum().reset_index()
        top_run_scorers_all_time = top_run_scorers_all_time.sort_values('Runs_Scored', ascending=False).head(10)
        
        top_wicket_takers_all_time = ipl_analysis.df.groupby('Player_Name')['Wickets_Taken'].sum().reset_index()
        top_wicket_takers_all_time = top_wicket_takers_all_time.sort_values('Wickets_Taken', ascending=False).head(10)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### Top Run Scorers of All Time")
            
            fig_runs = px.bar(
                top_run_scorers_all_time,
                x='Player_Name',
                y='Runs_Scored',
                text='Runs_Scored',
                title="All-Time Top Run Scorers",
                labels={'Player_Name': 'Player', 'Runs_Scored': 'Runs'},
                color='Runs_Scored',
                color_continuous_scale='Blues'
            )
            
            fig_runs.update_traces(texttemplate='%{text:.0f}', textposition='outside')
            fig_runs.update_layout(xaxis_tickangle=-45)
            
            st.plotly_chart(fig_runs, use_container_width=True)
        
        with col2:
            st.markdown("#### Top Wicket Takers of All Time")
            
            fig_wickets = px.bar(
                top_wicket_takers_all_time,
                x='Player_Name',
                y='Wickets_Taken',
                text='Wickets_Taken',
                title="All-Time Top Wicket Takers",
                labels={'Player_Name': 'Player', 'Wickets_Taken': 'Wickets'},
                color='Wickets_Taken',
                color_continuous_scale='Greens'
            )
            
            fig_wickets.update_traces(texttemplate='%{text:.0f}', textposition='outside')
            fig_wickets.update_layout(xaxis_tickangle=-45)
            
            st.plotly_chart(fig_wickets, use_container_width=True)
    
    with tab2:
        st.markdown("### Performance Trends Over Seasons")
        
        if 'Year' in ipl_analysis.df.columns:
            season_trends = ipl_analysis.df.groupby('Year').agg({
                'Batting_Strike_Rate': 'mean',
                'Economy_Rate': 'mean',
                'Runs_Scored': 'mean',
                'Wickets_Taken': 'mean',
                'Sixes': 'sum',
                'Fours': 'sum'
            }).reset_index()
            
            for col in season_trends.columns:
                if col != 'Year':
                    season_trends[col] = season_trends[col].round(2)
            
            trend_metric = st.selectbox(
                "Select metric to view trend:",
                ['Batting_Strike_Rate', 'Economy_Rate', 'Runs_Scored', 'Wickets_Taken', 'Sixes', 'Fours']
            )
            
            metric_labels = {
                'Batting_Strike_Rate': 'Average Batting Strike Rate',
                'Economy_Rate': 'Average Economy Rate',
                'Runs_Scored': 'Average Runs per Player',
                'Wickets_Taken': 'Average Wickets per Player',
                'Sixes': 'Total Sixes',
                'Fours': 'Total Fours'
            }
            
            fig_trend = px.line(
                season_trends,
                x='Year',
                y=trend_metric,
                markers=True,
                title=f"Trend of {metric_labels[trend_metric]} Over Seasons",
                labels={'Year': 'Season', trend_metric: metric_labels[trend_metric]},
                line_shape='spline'
            )
            
            fig_trend.update_traces(line=dict(width=3))
            
            st.plotly_chart(fig_trend, use_container_width=True)
            
            st.dataframe(
                season_trends,
                hide_index=True,
                use_container_width=True
            )
        else:
            st.warning("Season (Year) information is not available in the dataset.")
    
    with tab3:
        st.markdown("### Statistical Analysis")
        
        st.markdown("#### Correlation Between Key Performance Metrics")
        
        correlation_cols = [
            'Runs_Scored', 'Balls_Faced', 'Batting_Average', 'Batting_Strike_Rate',
            'Wickets_Taken', 'Runs_Conceded', 'Bowling_Average', 'Economy_Rate',
            'Fours', 'Sixes'
        ]
        
        correlation_cols = [col for col in correlation_cols if col in ipl_analysis.df.columns]
        
        if correlation_cols:
            corr_matrix = ipl_analysis.df[correlation_cols].corr().round(2)
            
            fig_corr = px.imshow(
                corr_matrix,
                text_auto=True,
                aspect="auto",
                color_continuous_scale='RdBu_r',
                title="Correlation Between Performance Metrics"
            )
            
            fig_corr.update_layout(height=600)
            
            st.plotly_chart(fig_corr, use_container_width=True)
            
            st.markdown("#### Distribution Analysis")
            
            dist_metric = st.selectbox(
                "Select metric to view distribution:",
                correlation_cols
            )
            
            fig_dist = px.histogram(
                ipl_analysis.df,
                x=dist_metric,
                nbins=30,
                title=f"Distribution of {dist_metric}",
                color_discrete_sequence=['lightseagreen']
            )
            
            fig_dist.update_layout(bargap=0.1)
            
            st.plotly_chart(fig_dist, use_container_width=True)
            
            st.markdown("#### Summary Statistics")
            
            stats_df = ipl_analysis.df[correlation_cols].describe().T.reset_index()
            stats_df.columns = ['Metric', 'Count', 'Mean', 'Std', 'Min', '25%', '50%', '75%', 'Max']
            
            for col in stats_df.columns:
                if col != 'Metric':
                    stats_df[col] = stats_df[col].round(2)
            
            st.dataframe(stats_df, hide_index=True, use_container_width=True)
        else:
            st.warning("Not enough numeric columns available for correlation analysis.")


def about_section():
    st.header("About This Dashboard")
    
    st.subheader("IPL Player Analysis Dashboard")
    st.write("This interactive dashboard allows you to analyze and compare player performances in the Indian Premier League (IPL) cricket tournament across multiple seasons.")
    
    st.subheader("Key Features:")
    st.write("""
    - Detailed player analysis with batting and bowling statistics
    - Player comparison with visualizations  
    - Team analysis and performance trends
    - Season-by-season records
    - Global player search
    - Data insights and statistical analysis
    """)
    
    st.subheader("Data Information:")
    st.write("This dashboard uses historical IPL data covering multiple seasons of the tournament. The dataset includes detailed performance metrics for batsmen and bowlers, allowing for comprehensive analysis of player statistics.")
    
    st.subheader("How to Use:")
    st.write("Navigate through the different sections using the sidebar menu. Each section provides specific analytical tools tailored for different aspects of IPL cricket analysis.")
    
    st.divider()
    st.caption("IPL Player Analysis Dashboard v1.0")
    st.caption("Created with Streamlit, Pandas, and Plotly")
def main():
    create_header()
    
    try:
        ipl_analysis = IPLPlayerAnalysis()
    except Exception as e:
        st.error(f"Error initializing IPL data analysis: {str(e)}")
        st.stop()
    

    st.sidebar.markdown('<div class="sidebar-header">Navigation</div>', unsafe_allow_html=True)
    
 
    st.sidebar.image("https://upload.wikimedia.org/wikipedia/en/thumb/8/84/Indian_Premier_League_Official_Logo.svg/1200px-Indian_Premier_League_Official_Logo.svg.png", width=200)
    

    navigation = st.sidebar.radio(
        "Select Analysis Section:",
        [
            "🏏 Player Analysis",
            "🔄 Player Comparison",
            "🏆 Season Records",
            "🔍 Global Search",
            "📊 Data Insights",
            "ℹ️ About"
        ]
    )
    
    if navigation == "🏏 Player Analysis":
        player_analysis_section(ipl_analysis)
    elif navigation == "🔄 Player Comparison":
        player_comparison_section(ipl_analysis)

    elif navigation == "🏆 Season Records":
        season_records_section(ipl_analysis)
    elif navigation == "🔍 Global Search":
        global_search_section(ipl_analysis)
    elif navigation == "📊 Data Insights":
        data_insights_section(ipl_analysis)
    elif navigation == "ℹ️ About":
        about_section()
    
    st.markdown("""
    <div class="footer">
        <p>Data last updated: April 2025</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
