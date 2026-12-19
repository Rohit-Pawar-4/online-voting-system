from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import sqlite3
import os
import hashlib
import random
from functools import wraps

app = Flask(__name__)
app.secret_key = 'voting_system_secret_key_2025'

DB_PATH = 'data/votes.db'

def init_db():
    os.makedirs('data', exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS voters (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        voter_id TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        has_voted INTEGER DEFAULT 0,
        voted_at TEXT
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS candidates (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        party TEXT NOT NULL,
        symbol TEXT DEFAULT '★',
        bio TEXT DEFAULT ''
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS votes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        voter_id INTEGER NOT NULL,
        candidate_id INTEGER NOT NULL,
        voted_at TEXT DEFAULT (datetime('now','localtime')),
        FOREIGN KEY (voter_id) REFERENCES voters(id),
        FOREIGN KEY (candidate_id) REFERENCES candidates(id)
    )''')
    c.execute('SELECT COUNT(*) FROM candidates')
    if c.fetchone()[0] == 0:
        candidates = [
            ('Aarav Sharma', 'Progressive Alliance', '🔵', 'Focused on digital infrastructure and student welfare.'),
            ('Priya Nair', 'Development Front', '🟢', 'Committed to education reform and campus sustainability.'),
            ('Kiran Mehta', 'Students Union', '🟡', 'Champion of affordable education and inclusivity.'),
        ]
        c.executemany('INSERT INTO candidates (name, party, symbol, bio) VALUES (?,?,?,?)', candidates)
    conn.commit()
    conn.close()

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'voter_id' not in session:
            flash('Please log in first.', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('is_admin'):
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated

@app.route('/')
def index():
    return render_template('home.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name'].strip()
        email = request.form['email'].strip().lower()
        voter_id = request.form['voter_id'].strip().upper()
        password = hash_password(request.form['password'])
        try:
            conn = get_db()
            conn.execute('INSERT INTO voters (name, email, voter_id, password) VALUES (?,?,?,?)',
                         (name, email, voter_id, password))
            conn.commit()
            conn.close()
            flash('Registration successful! You can now log in.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Email or Voter ID already registered.', 'error')
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email'].strip().lower()
        password = hash_password(request.form['password'])
        conn = get_db()
        voter = conn.execute('SELECT * FROM voters WHERE email=? AND password=?', (email, password)).fetchone()
        conn.close()
        if voter:
            session['voter_id'] = voter['id']
            session['voter_name'] = voter['name']
            session['has_voted'] = voter['has_voted']
            return redirect(url_for('vote'))
        flash('Invalid email or password.', 'error')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/vote', methods=['GET', 'POST'])
@login_required
def vote():
    conn = get_db()
    candidates = conn.execute('SELECT * FROM candidates').fetchall()
    voter = conn.execute('SELECT * FROM voters WHERE id=?', (session['voter_id'],)).fetchone()
    if request.method == 'POST':
        if voter['has_voted']:
            flash('You have already cast your vote!', 'error')
            return redirect(url_for('results'))
        candidate_id = request.form.get('candidate_id')
        if not candidate_id:
            flash('Please select a candidate.', 'error')
            return render_template('vote.html', candidates=candidates, voter=voter)
        conn.execute('INSERT INTO votes (voter_id, candidate_id) VALUES (?,?)',
                     (session['voter_id'], candidate_id))
        conn.execute("UPDATE voters SET has_voted=1, voted_at=datetime('now','localtime') WHERE id=?",
                     (session['voter_id'],))
        conn.commit()
        conn.close()
        session['has_voted'] = 1
        flash('Your vote has been successfully recorded!', 'success')
        return redirect(url_for('results'))
    conn.close()
    return render_template('vote.html', candidates=candidates, voter=voter)

@app.route('/results')
def results():
    conn = get_db()
    results = conn.execute('''
        SELECT c.id, c.name, c.party, c.symbol, COUNT(v.id) as vote_count
        FROM candidates c LEFT JOIN votes v ON c.id=v.candidate_id
        GROUP BY c.id ORDER BY vote_count DESC
    ''').fetchall()
    total = conn.execute('SELECT COUNT(*) as t FROM votes').fetchone()['t']
    conn.close()
    return render_template('results.html', results=results, total=total)

@app.route('/api/results')
def api_results():
    conn = get_db()
    rows = conn.execute('''
        SELECT c.name, c.party, COUNT(v.id) as votes
        FROM candidates c LEFT JOIN votes v ON c.id=v.candidate_id
        GROUP BY c.id ORDER BY votes DESC
    ''').fetchall()
    total = conn.execute('SELECT COUNT(*) as t FROM votes').fetchone()['t']
    conn.close()
    data = {
        'labels': [r['name'] for r in rows],
        'votes': [r['votes'] for r in rows],
        'parties': [r['party'] for r in rows],
        'total': total
    }
    return jsonify(data)

@app.route('/api/stats')
@admin_required
def api_stats():
    conn = get_db()
    total_voters = conn.execute('SELECT COUNT(*) as t FROM voters').fetchone()['t']
    voted = conn.execute('SELECT COUNT(*) as t FROM voters WHERE has_voted=1').fetchone()['t']
    total_votes = conn.execute('SELECT COUNT(*) as t FROM votes').fetchone()['t']
    conn.close()
    return jsonify({
        'total_voters': total_voters,
        'voted': voted,
        'not_voted': total_voters - voted,
        'total_votes': total_votes,
        'turnout': round((voted / total_voters * 100), 1) if total_voters else 0
    })

ADMIN_ID = 'admin'
ADMIN_PASSWORD = hash_password('Rohit@579407')

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        admin_id = request.form.get('admin_id', '')
        password = request.form.get('password', '')
        if admin_id == ADMIN_ID and hash_password(password) == ADMIN_PASSWORD:
            session['is_admin'] = True
            return redirect(url_for('admin_dashboard'))
        flash('Invalid Admin ID or Password.', 'error')
    return render_template('admin_login.html')

@app.route('/admin/logout')
def admin_logout():
    session.pop('is_admin', None)
    return redirect(url_for('index'))
@app.route('/admin')
@admin_required
def admin_dashboard():
    conn = get_db()
    voters = conn.execute('SELECT * FROM voters ORDER BY has_voted DESC, voted_at DESC').fetchall()
    candidates = conn.execute('''
        SELECT c.*, COUNT(v.id) as vote_count
        FROM candidates c LEFT JOIN votes v ON c.id=v.candidate_id
        GROUP BY c.id ORDER BY vote_count DESC
    ''').fetchall()
    total_voters = conn.execute('SELECT COUNT(*) as t FROM voters').fetchone()['t']
    voted = conn.execute('SELECT COUNT(*) as t FROM voters WHERE has_voted=1').fetchone()['t']
    total_votes = conn.execute('SELECT COUNT(*) as t FROM votes').fetchone()['t']
    conn.close()
    return render_template('admin.html', voters=voters, candidates=candidates,
                            total_voters=total_voters, voted=voted,
                            not_voted=total_voters - voted, total_votes=total_votes)

@app.route('/admin/add_candidate', methods=['POST'])
@admin_required
def add_candidate():
    name = request.form['name'].strip()
    party = request.form['party'].strip()
    bio = request.form.get('bio', '').strip()
    if name and party:
        conn = get_db()
        conn.execute('INSERT INTO candidates (name, party, bio) VALUES (?,?,?)', (name, party, bio))
        conn.commit()
        conn.close()
        flash(f'Candidate {name} added!', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/delete_candidate/<int:cid>', methods=['POST'])
@admin_required
def delete_candidate(cid):
    conn = get_db()
    conn.execute('DELETE FROM votes WHERE candidate_id=?', (cid,))
    conn.execute('DELETE FROM candidates WHERE id=?', (cid,))
    conn.commit()
    conn.close()
    flash('Candidate removed.', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/reset_votes', methods=['POST'])
@admin_required
def reset_votes():
    conn = get_db()
    conn.execute('DELETE FROM votes')
    conn.execute('UPDATE voters SET has_voted=0, voted_at=NULL')
    conn.commit()
    conn.close()
    flash('All votes have been reset.', 'success')
    return redirect(url_for('admin_dashboard'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True)