"""
Data Analysis Module — Online Voting System
Run this script to generate charts and export CSV reports.
Usage: python analysis/analyze.py
"""

import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import os

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'votes.db')
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), 'output')
os.makedirs(OUTPUT_DIR, exist_ok=True)

COLORS = ['#185FA5', '#3B6D11', '#A32D2D', '#854F0B', '#533DB7']

def get_data():
    conn = sqlite3.connect(DB_PATH)
    df_votes = pd.read_sql_query('''
        SELECT c.name as candidate, c.party, COUNT(v.id) as votes
        FROM candidates c LEFT JOIN votes v ON c.id = v.candidate_id
        GROUP BY c.id ORDER BY votes DESC
    ''', conn)
    df_voters = pd.read_sql_query('SELECT * FROM voters', conn)
    df_timeline = pd.read_sql_query('''
        SELECT strftime('%H:%M', voted_at) as time_slot, COUNT(*) as count
        FROM votes GROUP BY time_slot ORDER BY time_slot
    ''', conn)
    conn.close()
    return df_votes, df_voters, df_timeline

def plot_bar_chart(df_votes):
    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.bar(df_votes['candidate'], df_votes['votes'],
                  color=COLORS[:len(df_votes)], edgecolor='white', linewidth=1.5, width=0.55)
    for bar, val in zip(bars, df_votes['votes']):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.05,
                str(int(val)), ha='center', va='bottom', fontweight='bold', fontsize=11)
    ax.set_title('Vote Count per Candidate', fontsize=15, fontweight='bold', pad=15)
    ax.set_xlabel('Candidate', fontsize=12)
    ax.set_ylabel('Number of Votes', fontsize=12)
    ax.set_ylim(0, df_votes['votes'].max() + 2)
    ax.spines[['top','right']].set_visible(False)
    ax.grid(axis='y', alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, 'bar_chart.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print("  ✓ bar_chart.png")

def plot_pie_chart(df_votes):
    fig, ax = plt.subplots(figsize=(7, 7))
    total = df_votes['votes'].sum()
    wedge_props = dict(width=0.6, edgecolor='white', linewidth=2)
    wedges, texts, autotexts = ax.pie(
        df_votes['votes'], labels=None, autopct='%1.1f%%',
        colors=COLORS[:len(df_votes)], wedgeprops=wedge_props, startangle=90
    )
    for at in autotexts:
        at.set_fontsize(11); at.set_fontweight('bold'); at.set_color('white')
    ax.set_title(f'Vote Share Distribution\n(Total: {int(total)} votes)', fontsize=14, fontweight='bold')
    legend_labels = [f"{r['candidate']} ({int(r['votes'])})" for _, r in df_votes.iterrows()]
    ax.legend(legend_labels, loc='lower center', bbox_to_anchor=(0.5, -0.12),
              ncol=2, frameon=False, fontsize=11)
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, 'pie_chart.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print("  ✓ pie_chart.png")

def plot_participation(df_voters):
    voted = df_voters['has_voted'].sum()
    not_voted = len(df_voters) - voted
    fig, ax = plt.subplots(figsize=(6, 5))
    bars = ax.bar(['Voted', 'Not Voted'], [voted, not_voted],
                  color=['#3B6D11', '#A32D2D'], width=0.45, edgecolor='white', linewidth=2)
    for bar, val in zip(bars, [voted, not_voted]):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.05,
                str(int(val)), ha='center', va='bottom', fontweight='bold', fontsize=13)
    turnout = round(voted / len(df_voters) * 100, 1) if len(df_voters) > 0 else 0
    ax.set_title(f'Voter Participation\nTurnout: {turnout}%', fontsize=14, fontweight='bold')
    ax.spines[['top','right']].set_visible(False)
    ax.set_ylim(0, max(voted, not_voted) + 3)
    ax.grid(axis='y', alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, 'participation.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print("  ✓ participation.png")

def export_csv(df_votes, df_voters):
    total = df_votes['votes'].sum()
    df_votes['percentage'] = df_votes['votes'].apply(
        lambda x: f"{round(x/total*100, 2)}%" if total > 0 else "0%")
    df_votes['rank'] = range(1, len(df_votes)+1)
    df_votes[['rank','candidate','party','votes','percentage']].to_csv(
        os.path.join(OUTPUT_DIR, 'results.csv'), index=False)
    print("  ✓ results.csv")

    df_voters[['name','email','voter_id','has_voted','voted_at']].to_csv(
        os.path.join(OUTPUT_DIR, 'voters.csv'), index=False)
    print("  ✓ voters.csv")

def print_summary(df_votes, df_voters):
    total_votes = df_votes['votes'].sum()
    total_voters = len(df_voters)
    turnout = round(total_votes / total_voters * 100, 1) if total_voters > 0 else 0
    print("\n" + "="*50)
    print("  ELECTION RESULTS SUMMARY")
    print("="*50)
    print(f"  Total Voters Registered : {total_voters}")
    print(f"  Total Votes Cast        : {int(total_votes)}")
    print(f"  Voter Turnout           : {turnout}%")
    print("-"*50)
    for _, row in df_votes.iterrows():
        pct = round(row['votes']/total_votes*100, 1) if total_votes > 0 else 0
        bar = '█' * int(pct // 5)
        print(f"  {row['candidate']:<20} {int(row['votes']):>3} votes  {pct:>5.1f}%  {bar}")
    if not df_votes.empty and total_votes > 0:
        winner = df_votes.iloc[0]
        print("-"*50)
        print(f"  🏆 WINNER: {winner['candidate']} ({winner['party']})")
    print("="*50 + "\n")

if __name__ == '__main__':
    print("\n📊 Running data analysis...\n")
    df_votes, df_voters, df_timeline = get_data()
    print("Generating charts:")
    plot_bar_chart(df_votes)
    plot_pie_chart(df_votes)
    plot_participation(df_voters)
    print("\nExporting CSV files:")
    export_csv(df_votes, df_voters)
    print_summary(df_votes, df_voters)
    print(f"All outputs saved to: analysis/output/\n")
