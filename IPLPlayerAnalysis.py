import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from matplotlib.gridspec import GridSpec

class IPLPlayerAnalysis:
    def __init__(self, data_path='cricket_data.csv'):
        """
        Initialize the IPL Player Analysis class with the dataset
        
        Parameters:
        -----------
        data_path : str
            Path to the IPL dataset CSV file
        """
        self.df = pd.read_csv(data_path)
        # Convert columns to appropriate data types
        numeric_cols = ['Matches_Batted', 'Not_Outs', 'Runs_Scored', 'Highest_Score', 'Batting_Average', 
                       'Balls_Faced', 'Batting_Strike_Rate', 'Centuries', 'Half_Centuries', 'Fours', 
                       'Sixes', 'Catches_Taken', 'Stumpings', 'Matches_Bowled', 'Balls_Bowled', 
                       'Runs_Conceded', 'Wickets_Taken', 'Bowling_Average', 'Economy_Rate', 
                       'Bowling_Strike_Rate', 'Four_Wicket_Hauls', 'Five_Wicket_Hauls']
        
        # Handle potential string values in numeric columns (like '-' or 'NA')
        for col in numeric_cols:
            if col in self.df.columns:
                self.df[col] = pd.to_numeric(self.df[col], errors='coerce')
                
        # Extract numeric values from Best_Bowling_Match if it exists
        if 'Best_Bowling_Match' in self.df.columns:
            # Handle format like "3/25" - we'll extract the wickets (before the slash)
            self.df['Best_Bowling_Wickets'] = self.df['Best_Bowling_Match'].str.split('/', expand=True)[0]
            self.df['Best_Bowling_Wickets'] = pd.to_numeric(self.df['Best_Bowling_Wickets'], errors='coerce')
    
    def player_exists(self, player_name):
        """Check if a player exists in the dataset"""
        return player_name in self.df['Player_Name'].values
    
    def get_player_stats(self, player_name):
        """Retrieve a player's statistics from all seasons"""
        if not self.player_exists(player_name):
            return None
        return self.df[self.df['Player_Name'] == player_name]
    
    def analyze_player(self, player_name, display_stats=True, plot_graphs=True):
        """
        Analyze an individual player's performance across seasons
        
        Parameters:
        -----------
        player_name : str
            Name of the player to analyze
        display_stats : bool, optional
            Whether to display the player's statistics
        plot_graphs : bool, optional
            Whether to plot graphs of the player's performance
        
        Returns:
        --------
        player_stats : pandas.DataFrame
            DataFrame containing the player's statistics
        """
        player_stats = self.get_player_stats(player_name)
        
        if player_stats is None:
            print(f"Player '{player_name}' not found in the dataset.")
            return None
        
        if display_stats:
            print(f"\n{'=' * 50}")
            print(f"PLAYER PROFILE: {player_name.upper()}")
            print(f"{'=' * 50}")
            
            # Career summary
            seasons = player_stats['Year'].nunique()
            print(f"\nCareer Summary ({seasons} seasons):")
            print(f"{'=' * 50}")
            
            # Batting stats
            total_runs = player_stats['Runs_Scored'].sum()
            total_matches_batted = player_stats['Matches_Batted'].sum()
            
            if total_matches_batted > 0:
                print("\nBATTING CAREER:")
                print("-" * 50)
                print(f"Total Matches Batted: {total_matches_batted}")
                print(f"Total Runs: {total_runs}")
                print(f"Highest Score: {player_stats['Highest_Score'].max()}")
                
                # Calculate career batting average
                total_dismissals = total_matches_batted - player_stats['Not_Outs'].sum()
                career_avg = total_runs / total_dismissals if total_dismissals > 0 else total_runs
                print(f"Career Batting Average: {career_avg:.2f}")
                
                # Calculate career strike rate
                total_balls = player_stats['Balls_Faced'].sum()
                career_sr = (total_runs / total_balls * 100) if total_balls > 0 else 0
                print(f"Career Strike Rate: {career_sr:.2f}")
                
                print(f"Centuries: {player_stats['Centuries'].sum()}")
                print(f"Half Centuries: {player_stats['Half_Centuries'].sum()}")
                print(f"Fours: {player_stats['Fours'].sum()}")
                print(f"Sixes: {player_stats['Sixes'].sum()}")
            
            # Bowling stats
            total_wickets = player_stats['Wickets_Taken'].sum()
            total_matches_bowled = player_stats['Matches_Bowled'].sum()
            
            if total_matches_bowled > 0:
                print("\nBOWLING CAREER:")
                print("-" * 50)
                print(f"Total Matches Bowled: {total_matches_bowled}")
                print(f"Total Wickets: {total_wickets}")
                
                # Find best bowling performance
                best_bowling_idx = player_stats['Best_Bowling_Wickets'].idxmax()
                if not pd.isna(best_bowling_idx):
                    best_bowling = player_stats.loc[best_bowling_idx, 'Best_Bowling_Match']
                    print(f"Best Bowling: {best_bowling}")
                
                # Calculate career bowling average
                total_runs_conceded = player_stats['Runs_Conceded'].sum()
                bowling_avg = total_runs_conceded / total_wickets if total_wickets > 0 else float('inf')
                print(f"Career Bowling Average: {bowling_avg:.2f}")
                
                # Calculate career economy rate
                total_balls_bowled = player_stats['Balls_Bowled'].sum()
                total_overs = total_balls_bowled / 6
                economy = total_runs_conceded / total_overs if total_overs > 0 else 0
                print(f"Career Economy Rate: {economy:.2f}")
                
                # Calculate career strike rate
                bowling_sr = total_balls_bowled / total_wickets if total_wickets > 0 else float('inf')
                print(f"Career Bowling Strike Rate: {bowling_sr:.2f}")
                
                print(f"4-Wicket Hauls: {player_stats['Four_Wicket_Hauls'].sum()}")
                print(f"5-Wicket Hauls: {player_stats['Five_Wicket_Hauls'].sum()}")
            
            # Fielding stats
            total_catches = player_stats['Catches_Taken'].sum()
            total_stumpings = player_stats['Stumpings'].sum()
            
            if total_catches > 0 or total_stumpings > 0:
                print("\nFIELDING CAREER:")
                print("-" * 50)
                print(f"Total Catches: {total_catches}")
                print(f"Total Stumpings: {total_stumpings}")
            
            # Season-wise performance
            print("\nSEASON-WISE PERFORMANCE:")
            print("-" * 50)
            season_stats = player_stats[['Year', 'Runs_Scored', 'Wickets_Taken']].set_index('Year')
            print(season_stats)
        
        if plot_graphs and not player_stats.empty:
            self._plot_player_analysis(player_stats, player_name)
        
        return player_stats
    
    def _plot_player_analysis(self, player_stats, player_name):
        """Plot comprehensive analysis graphs for a player"""
        plt.figure(figsize=(18, 12))
        gs = GridSpec(2, 3, figure=plt.gcf())
        
        # Set a clean style
        plt.style.use('seaborn-v0_8-whitegrid')
        
        # Convert Year to numeric for proper sorting
        player_stats = player_stats.copy()
        player_stats['Year'] = pd.to_numeric(player_stats['Year'], errors='coerce')
        player_stats = player_stats.sort_values('Year')
        
        # 1. Season-wise Runs - Fixed barplot with hue parameter
        ax1 = plt.subplot(gs[0, 0])
        # Create a temporary column for hue with a constant value
        player_stats['temp'] = 'Runs'
        sns.barplot(x='Year', y='Runs_Scored', hue='temp', data=player_stats, 
                  palette='Blues_d', ax=ax1, legend=False)
        ax1.set_title(f"{player_name} - Runs by Season", fontsize=12, fontweight='bold')
        ax1.set_xlabel("Season")
        ax1.set_ylabel("Runs Scored")
        ax1.tick_params(axis='x', rotation=45)
        
        # 2. Season-wise Wickets (if applicable) - Fixed barplot with hue parameter
        if player_stats['Wickets_Taken'].sum() > 0:
            ax2 = plt.subplot(gs[0, 1])
            # Create a temporary column for hue with a constant value
            player_stats['temp'] = 'Wickets'
            sns.barplot(x='Year', y='Wickets_Taken', hue='temp', data=player_stats, 
                      palette='Greens_d', ax=ax2, legend=False)
            ax2.set_title(f"{player_name} - Wickets by Season", fontsize=12, fontweight='bold')
            ax2.set_xlabel("Season")
            ax2.set_ylabel("Wickets Taken")
            ax2.tick_params(axis='x', rotation=45)
        
        # 3. Batting Strike Rate by Season
        ax3 = plt.subplot(gs[0, 2])
        sns.lineplot(x='Year', y='Batting_Strike_Rate', data=player_stats, marker='o', 
                    color='red', linewidth=2, markersize=8, ax=ax3)
        ax3.set_title(f"{player_name} - Batting Strike Rate Trend", fontsize=12, fontweight='bold')
        ax3.set_xlabel("Season")
        ax3.set_ylabel("Strike Rate")
        ax3.tick_params(axis='x', rotation=45)
        
        # 4. Batting vs Bowling Performance (if applicable) - Fixed scatter with numeric color
        ax4 = plt.subplot(gs[1, 0])
        if player_stats['Wickets_Taken'].sum() > 0:
            player_stats_clean = player_stats.dropna(subset=['Runs_Scored', 'Wickets_Taken'])
            if not player_stats_clean.empty:
                # Create a numeric color map based on years
                years_numeric = player_stats_clean['Year'].astype(float)  # Ensure numeric for colormap
                scatter = ax4.scatter(player_stats_clean['Runs_Scored'], 
                                    player_stats_clean['Wickets_Taken'], 
                                    c=years_numeric, 
                                    cmap='viridis', 
                                    s=100, 
                                    alpha=0.7)
                ax4.set_title(f"{player_name} - Batting vs Bowling Performance", fontsize=12, fontweight='bold')
                ax4.set_xlabel("Runs Scored")
                ax4.set_ylabel("Wickets Taken")
                
                # Add year labels to points
                for i, row in player_stats_clean.iterrows():
                    ax4.annotate(int(row['Year']), 
                                (row['Runs_Scored'], row['Wickets_Taken']),
                                xytext=(5, 5), textcoords='offset points')
        else:
            ax4.text(0.5, 0.5, "No bowling data available", 
                   horizontalalignment='center', verticalalignment='center', transform=ax4.transAxes)
        
        # 5. Boundaries Analysis
        ax5 = plt.subplot(gs[1, 1])
        if player_stats['Fours'].sum() > 0 or player_stats['Sixes'].sum() > 0:
            boundaries = player_stats.groupby('Year')[['Fours', 'Sixes']].sum().reset_index()
            boundaries_melted = pd.melt(boundaries, id_vars=['Year'], value_vars=['Fours', 'Sixes'],
                                      var_name='Boundary_Type', value_name='Count')
            sns.barplot(x='Year', y='Count', hue='Boundary_Type', data=boundaries_melted, 
                      palette=['cornflowerblue', 'coral'], ax=ax5)
            ax5.set_title(f"{player_name} - Boundaries Analysis", fontsize=12, fontweight='bold')
            ax5.set_xlabel("Season")
            ax5.set_ylabel("Count")
            ax5.tick_params(axis='x', rotation=45)
            ax5.legend(title='Boundary Type')
        else:
            ax5.text(0.5, 0.5, "No boundaries data available", 
                   horizontalalignment='center', verticalalignment='center', transform=ax5.transAxes)
            
        # 6. Player Performance Radar Chart
        ax6 = plt.subplot(gs[1, 2], polar=True)
        self._plot_radar_chart(player_stats, player_name, ax6)
        
        plt.tight_layout()
        plt.suptitle(f"Comprehensive Analysis: {player_name}", fontsize=16, fontweight='bold', y=1.02)
        plt.show()
    
    def _plot_radar_chart(self, player_stats, player_name, ax=None):
        """Create a radar chart for player's all-round abilities"""
        if ax is None:
            fig, ax = plt.subplots(figsize=(6, 6), subplot_kw=dict(polar=True))
        
        # Calculate normalized metrics for the radar chart
        latest_season = player_stats['Year'].max()
        career = player_stats.copy()
        
        # Metrics to display (normalized between 0-1)
        metrics = {
            'Batting': min(career['Runs_Scored'].sum() / 5000, 1),  # Normalized to 5000 runs
            'Strike Rate': min(career['Batting_Strike_Rate'].mean() / 200, 1),  # Normalized to 200 SR
            'Bowling': min(career['Wickets_Taken'].sum() / 100, 1),  # Normalized to 100 wickets
            'Economy': 1 - min(career['Economy_Rate'].mean() / 12, 1),  # Inverse (lower is better), normalized to 12
            'Fielding': min((career['Catches_Taken'].sum() + career['Stumpings'].sum()) / 100, 1),  # Normalized to 100
            'Consistency': min(career['Batting_Average'].mean() / 50, 1)  # Normalized to average of 50
        }
        
        # Fill NaN values with 0
        metrics = {k: 0 if pd.isna(v) else v for k, v in metrics.items()}
        
        # Prepare data for radar chart
        categories = list(metrics.keys())
        values = list(metrics.values())
        
        # Close the radar plot
        values.append(values[0])
        categories.append(categories[0])
        
        # Number of variables
        N = len(categories)
        
        # What will be the angle of each axis in the plot
        angles = [n / float(N-1) * 2 * np.pi for n in range(N)]
        
        # Draw the chart
        ax.plot(angles, values, linewidth=2, linestyle='solid', color='#1f77b4')
        ax.fill(angles, values, alpha=0.3, color='#1f77b4')
        
        # Add labels
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(categories[:-1])
        
        # Remove radial labels and set grid
        ax.set_yticklabels([])
        ax.set_title(f"{player_name} - Performance Radar", fontsize=12, fontweight='bold', pad=20)
        
        # Add performance percentage in the middle
        overall_rating = sum(list(metrics.values())[:-1]) / (len(metrics) - 1) * 100
        ax.text(0, 0, f"{overall_rating:.1f}%", 
               horizontalalignment='center', verticalalignment='center', 
               fontsize=15, fontweight='bold')
        
        return ax
    
    def compare_players(self, player_names, metrics=None):
        """
        Compare 2-5 players across various performance metrics
        
        Parameters:
        -----------
        player_names : list
            List of player names to compare (2-5 players)
        metrics : list, optional
            List of metrics to compare. If None, default metrics will be used.
            
        Returns:
        --------
        comparison_df : pandas.DataFrame
            DataFrame containing the comparison metrics for all players
        """
        if len(player_names) < 2 or len(player_names) > 5:
            print("Please provide between 2 and 5 players to compare.")
            return None
        
        # Check if all players exist
        for player in player_names:
            if not self.player_exists(player):
                print(f"Player '{player}' not found in the dataset.")
                return None
        
        # Default metrics if none provided
        if metrics is None:
            metrics = [
                'Runs_Scored', 'Batting_Average', 'Batting_Strike_Rate', 
                'Wickets_Taken', 'Bowling_Average', 'Economy_Rate'
            ]
        
        # Create comparison dataframe
        comparison_data = []
        
        for player in player_names:
            player_stats = self.get_player_stats(player)
            
            # Calculate career metrics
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
        
        # Display comparison table
        print("\nPLAYER COMPARISON")
        print("=" * 80)
        print(comparison_df.set_index('Player_Name'))
        
        # Plot comparisons
        self._plot_player_comparison(comparison_df, metrics)
        
        return comparison_df
    
    def _plot_player_comparison(self, comparison_df, metrics):
        """Plot comparison charts for multiple players"""
        num_players = len(comparison_df)
        num_metrics = len(metrics)
        
        # Set color palette for consistent player colors
        player_colors = sns.color_palette("husl", num_players)
        
        # Create a grid of plots based on metrics
        plt.figure(figsize=(18, 12))
        
        # 1. Batting Comparison
        plt.subplot(2, 2, 1)
        batting_metrics = ['Total_Runs', 'Batting_Average', 'Batting_Strike_Rate']
        batting_df = comparison_df.melt(id_vars='Player_Name', 
                                      value_vars=[m for m in batting_metrics if m in comparison_df.columns],
                                      var_name='Metric', value_name='Value')
        sns.barplot(x='Metric', y='Value', hue='Player_Name', data=batting_df, palette=player_colors)
        plt.title('Batting Comparison', fontsize=12, fontweight='bold')
        plt.xlabel('')
        plt.xticks(rotation=30)
        plt.legend(title='Player')
        
        # 2. Bowling Comparison
        plt.subplot(2, 2, 2)
        bowling_metrics = ['Wickets', 'Bowling_Average', 'Economy_Rate']
        bowling_df = comparison_df.melt(id_vars='Player_Name', 
                                      value_vars=[m for m in bowling_metrics if m in comparison_df.columns],
                                      var_name='Metric', value_name='Value')
        sns.barplot(x='Metric', y='Value', hue='Player_Name', data=bowling_df, palette=player_colors)
        plt.title('Bowling Comparison', fontsize=12, fontweight='bold')
        plt.xlabel('')
        plt.xticks(rotation=30)
        plt.legend(title='Player')
        
        # 3. Boundaries Comparison
        plt.subplot(2, 2, 3)
        boundaries_df = comparison_df.melt(id_vars='Player_Name', 
                                         value_vars=['Fours', 'Sixes'],
                                         var_name='Boundary_Type', value_name='Count')
        sns.barplot(x='Player_Name', y='Count', hue='Boundary_Type', data=boundaries_df, 
                   palette=['cornflowerblue', 'coral'])
        plt.title('Boundaries Comparison', fontsize=12, fontweight='bold')
        plt.xlabel('')
        plt.ylabel('Count')
        plt.legend(title='Boundary Type')
        
        # 4. Radar Chart Comparison
        ax = plt.subplot(2, 2, 4, polar=True)        
        
        # Prepare radar chart data
        categories = ['Batting', 'Strike_Rate', 'Bowling', 'Economy', 'Fielding', 'Consistency']
        
        # Map dataframe columns to radar categories
        radar_mapping = {
            'Batting': 'Total_Runs',
            'Strike_Rate': 'Batting_Strike_Rate',
            'Bowling': 'Wickets',
            'Economy': 'Economy_Rate',  # Note: Lower is better
            'Fielding': 'Catches',
            'Consistency': 'Batting_Average'
        }
        
        # Prepare normalized data for radar chart
        max_values = {
            'Total_Runs': 5000,
            'Batting_Strike_Rate': 200,
            'Wickets': 100,
            'Economy_Rate': 12,  # Will be inverted
            'Catches': 100,
            'Batting_Average': 50
        }
        
        # Number of variables
        N = len(categories)
        
        # What will be the angle of each axis in the plot
        angles = [n / float(N) * 2 * np.pi for n in range(N)]
        angles += [angles[0]]  # Close the loop
        
        # Plot for each player
        for i, (_, player) in enumerate(comparison_df.iterrows()):
            values = []
            for cat in categories:
                col = radar_mapping[cat]
                if col in player.index:
                    # Normalize the value
                    if col == 'Economy_Rate':
                        # Invert economy rate (lower is better)
                        values.append(1 - min(player[col] / max_values[col], 1))
                    else:
                        values.append(min(player[col] / max_values[col], 1))
                else:
                    values.append(0)
            
            # Close the loop
            values += [values[0]]
            
            # Plot
            ax.plot(angles, values, linewidth=2, linestyle='solid', label=player['Player_Name'],
                   color=player_colors[i])
            ax.fill(angles, values, alpha=0.1, color=player_colors[i])
        
        # Add labels
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(categories)
        
        # Remove radial labels and set grid
        ax.set_yticklabels([])
        ax.set_title('All-Round Performance Comparison', fontsize=12, fontweight='bold')
        plt.legend(loc='upper right', bbox_to_anchor=(0.1, 0.1))
        
        plt.tight_layout()
        plt.suptitle("Player Comparison Analysis", fontsize=16, fontweight='bold', y=1.05)
        plt.show()

# Example usage:
# ipl_analysis = IPLPlayerAnalysis('cricket_data.csv')

# # Analyze single player
# ipl_analysis.analyze_player('Virat Kohli')

# # Compare multiple players
# ipl_analysis.compare_players(['Virat Kohli', 'Rohit Sharma', 'MS Dhoni'])
