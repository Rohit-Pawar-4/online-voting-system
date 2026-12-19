import sqlite3
import pandas as pd
import os

DB_PATH = 'data/votes.db'
OUTPUT_DIR = 'powerbi_data'
os.makedirs(OUTPUT_DIR, exist_ok=True)

conn = sqlite3.connect(DB_PATH)

# ── 1. Candidate Results ──────────────────────────────────
df_cands = pd.read_sql_query('''
    SELECT c.name as Candidate, c.party as Party,
           COUNT(v.id) as Votes
    FROM candidates c
    LEFT JOIN votes v ON c.id = v.candidate_id
    GROUP BY c.id ORDER BY Votes DESC
''', conn)

total = df_cands['Votes'].sum()
df_cands['Percentage'] = df_cands['Votes'].apply(
    lambda x: round(x / total * 100, 2) if total > 0 else 0)
df_cands['Rank'] = range(1, len(df_cands) + 1)
df_cands.to_csv(f'{OUTPUT_DIR}/candidate_results.csv', index=False)
print("✅ candidate_results.csv")

# ── 2. Voter Participation ────────────────────────────────
total_voters = pd.read_sql_query('SELECT COUNT(*) as t FROM voters', conn).iloc[0]['t']
voted = pd.read_sql_query('SELECT COUNT(*) as t FROM voters WHERE has_voted=1', conn).iloc[0]['t']
not_voted = total_voters - voted
turnout = round(voted / total_voters * 100, 2) if total_voters > 0 else 0

df_part = pd.DataFrame({
    'Status': ['Voted', 'Not Voted'],
    'Count': [voted, not_voted],
    'Percentage': [turnout, round(100 - turnout, 2)]
})
df_part.to_csv(f'{OUTPUT_DIR}/voter_participation.csv', index=False)
print("✅ voter_participation.csv")

# ── 3. Votes Timeline ─────────────────────────────────────
df_timeline = pd.read_sql_query('''
    SELECT substr(voted_at, 1, 13) as Hour,
           COUNT(*) as VotesInHour
    FROM votes
    WHERE voted_at IS NOT NULL
    GROUP BY Hour ORDER BY Hour
''', conn)

df_timeline['CumulativeVotes'] = df_timeline['VotesInHour'].cumsum()
df_timeline.columns = ['DateTime', 'VotesInHour', 'CumulativeVotes']
df_timeline.to_csv(f'{OUTPUT_DIR}/votes_timeline.csv', index=False)
print("✅ votes_timeline.csv")

# ── 4. Voter Details ──────────────────────────────────────
df_voters = pd.read_sql_query('''
    SELECT name as Name, email as Email,
           voter_id as VoterID,
           CASE WHEN has_voted=1 THEN 'Voted' ELSE 'Not Voted' END as Status,
           voted_at as VotedAt
    FROM voters
    ORDER BY has_voted DESC, voted_at DESC
''', conn)
df_voters.to_csv(f'{OUTPUT_DIR}/voter_details.csv', index=False)
print("✅ voter_details.csv")

# ── 5. Party Summary ──────────────────────────────────────
df_party = pd.read_sql_query('''
    SELECT c.party as Party,
           COUNT(v.id) as TotalVotes,
           COUNT(DISTINCT c.id) as Candidates
    FROM candidates c
    LEFT JOIN votes v ON c.id = v.candidate_id
    GROUP BY c.party ORDER BY TotalVotes DESC
''', conn)
df_party.to_csv(f'{OUTPUT_DIR}/party_summary.csv', index=False)
print("✅ party_summary.csv")

conn.close()

print(f"\n🎉 All files saved to: {OUTPUT_DIR}/")
print(f"\n📊 Summary:")
print(f"   Total Voters  : {int(total_voters):,}")
print(f"   Votes Cast    : {int(voted):,}")
print(f"   Not Voted     : {int(not_voted):,}")
print(f"   Turnout       : {turnout}%")
if len(df_cands) > 0:
    print(f"   Winner        : {df_cands.iloc[0]['Candidate']} ({int(df_cands.iloc[0]['Votes']):,} votes)")