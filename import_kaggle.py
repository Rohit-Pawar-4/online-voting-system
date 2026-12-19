import sqlite3
import pandas as pd
import os

DB_PATH = 'data/votes.db'
CSV_PATH = 'data/candidates_with_phase.csv'

conn = sqlite3.connect(DB_PATH)

# Clear existing
conn.execute('DELETE FROM votes')
conn.execute('DELETE FROM candidates')
conn.execute('UPDATE voters SET has_voted=0, voted_at=NULL')

df = pd.read_csv(CSV_PATH, encoding='utf-8')

# Filter Maharashtra
df_maha = df[df['State'] == 'Maharashtra'].copy()

# Remove duplicate names — keep only one candidate per unique name
df_maha = df_maha.drop_duplicates(subset=['Candidate Name'], keep='first')

# Take top 20
df_maha = df_maha.head(20).reset_index(drop=True)

symbols = ['🔵','🟢','🟡','🔴','🟠','🟣','⚪','🟤','🔶','🔷',
           '🌟','🎯','🏅','🎖️','🌀','💠','🔸','🔹','🌐','⭐']

for i, (_, row) in enumerate(df_maha.iterrows()):
    name   = str(row['Candidate Name']).strip().title()
    party  = str(row['Party']).strip()
    symbol = symbols[i % len(symbols)]
   photo  = str(row.get('Photo Link', '')).strip()
bio    = f"Age: {row['Age']} | Constituency: {row['Constituency']} | Gender: {row['Gender'].title()} | photo:{photo}"

    conn.execute(
        'INSERT INTO candidates (name, party, symbol, bio) VALUES (?,?,?,?)',
        (name, party, symbol, bio)
    )
    print(f"✅ Added: {name} — {party}")

conn.commit()
conn.close()
print("\n🎉 Candidates imported successfully!")