{% extends 'base.html' %}
{% block title %}Cast Your Vote — VoteSecure{% endblock %}

{% block hero %}
<section class="hero hero-short">
  <div class="hero-overlay"></div>
  <div class="hero-content">
    <p class="hero-tag">ELECTION 2025</p>
    <h1 class="hero-title">Cast Your Vote</h1>
    <p class="hero-sub">Select your candidate carefully. Your vote is final and anonymous.</p>
  </div>
</section>
{% endblock %}

{% block content %}
<div class="section-container">
  {% if voter['has_voted'] %}
  <div class="already-voted-box">
    <div class="av-icon">✅</div>
    <h2>Vote Successfully Recorded!</h2>
    <p>Thank you, <strong>{{ voter['name'] }}</strong>. Your vote has been securely stored.</p>
    <a href="{{ url_for('results') }}" class="btn-gold">VIEW LIVE RESULTS →</a>
  </div>
  {% else %}
  <div class="vote-layout">
    <div class="vote-instructions">
      <h2 class="section-heading">How to Vote</h2>
      <ol class="instructions-list">
        <li>Read each candidate's profile carefully</li>
        <li>Click on your preferred candidate to select them</li>
        <li>Click Submit Vote to confirm</li>
        <li>You can only vote once — choose wisely!</li>
      </ol>
      <div class="vote-warning">
        Your vote is permanent and cannot be changed after submission.
      </div>
    </div>

    <div class="candidates-section">
      <h2 class="section-heading">Select Your Candidate</h2>
      <form method="POST" class="vote-form" id="voteForm">
        <div class="candidates-list">
          {% set avatar_colors = ['#C9A84C','#3B6D11','#185FA5','#A32D2D','#533DB7','#0F6E56','#854F0B','#993556','#C9A84C','#3B6D11','#185FA5','#A32D2D','#533DB7','#0F6E56','#854F0B','#993556','#C9A84C','#3B6D11','#185FA5','#A32D2D'] %}
          {% for c in candidates %}
          {% set color = avatar_colors[loop.index0 % 20] %}

          {% set photo_url = '' %}
          {% set bio_display = '' %}
          {% for part in c['bio'].split('|') %}
            {% if 'photo:' in part %}
              {% set photo_url = part.split('photo:')[1].strip() %}
            {% else %}
              {% set bio_display = bio_display + part + ' | ' %}
            {% endif %}
          {% endfor %}

          <label class="candidate-card" for="cand_{{ c['id'] }}">
            <input type="radio" name="candidate_id" id="cand_{{ c['id'] }}" value="{{ c['id'] }}" hidden/>
            <div class="cand-number">{{ loop.index }}</div>

            {% if photo_url and photo_url != 'nan' and photo_url != '' %}
              <img src="{{ photo_url }}" class="cand-img"
                   onerror="this.style.display='none';this.nextElementSibling.style.display='flex'"/>
              <div class="cand-avatar" style="display:none;background:{{ color }};">{{ c['name'][0] }}</div>
            {% else %}
              <div class="cand-avatar" style="background:{{ color }};">{{ c['name'][0] }}</div>
            {% endif %}

            <div class="cand-info">
              <div class="cand-name">{{ c['name'] }}</div>
              <div class="cand-party">{{ c['party'] }}</div>
              <div class="cand-bio">{{ bio_display.rstrip(' | ') }}</div>
            </div>
            <div class="cand-radio">
              <div class="radio-outer"><div class="radio-inner"></div></div>
            </div>
          </label>
          {% endfor %}
        </div>

        <div class="vote-submit-area">
          <button type="submit" class="btn-gold large" id="submitBtn" disabled>
            🗳️ &nbsp;SUBMIT MY VOTE
          </button>
          <p class="submit-hint">Select a candidate above to enable voting</p>
        </div>
      </form>
    </div>
  </div>
  {% endif %}
</div>

<script>
  const radios = document.querySelectorAll('input[type=radio]');
  const btn = document.getElementById('submitBtn');
  const hint = document.querySelector('.submit-hint');
  const cards = document.querySelectorAll('.candidate-card');

  radios.forEach((r, i) => {
    r.addEventListener('change', () => {
      cards.forEach(c => c.classList.remove('selected'));
      cards[i].classList.add('selected');
      btn.disabled = false;
      hint.textContent = 'Click above to confirm your vote';
    });
  });

  document.getElementById('voteForm').addEventListener('submit', e => {
    if (!confirm('Are you sure you want to submit your vote? This cannot be undone.')) e.preventDefault();
  });
</script>
{% endblock %}