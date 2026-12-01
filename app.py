import os
import json
from datetime import datetime, timedelta
from dotenv import load_dotenv
from flask import Flask, render_template, redirect, url_for, session, flash, request, make_response
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.middleware.proxy_fix import ProxyFix

load_dotenv()

# Import database connection
from database import get_db, db_connected, connection_error_message, check_db_connection

# Load configuration and initialize app
app = Flask(__name__)
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)

app.config['SECRET_KEY'] = os.getenv("SECRET_KEY") or "cbi_ctf_fixed_secret_key_9f8e7d6c5b4a3210_1337"
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=12)
_is_prod = bool(os.getenv("VERCEL") or os.getenv("VERCEL_ENV") or os.getenv("FLASK_ENV") == "production")
app.config['SESSION_COOKIE_SECURE'] = _is_prod
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_PATH'] = '/'
app.config['SESSION_REFRESH_EACH_REQUEST'] = True

# Register Blueprints
from auth import auth_bp, login_required, get_valid_team_session
from challenges import challenges_bp
from admin import admin_bp
from challenge_sites import challenge_sites_bp
from tools_routes import tools_routes_bp

app.register_blueprint(auth_bp)
app.register_blueprint(challenges_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(challenge_sites_bp)
app.register_blueprint(tools_routes_bp)

# Check database connection before each request
@app.before_request
def check_db_status():
    if request.endpoint in ('db_error', 'static', 'robots_txt_root'):
        return
    if not db_connected:
        check_db_connection()
    if not db_connected:
        return redirect(url_for('db_error'))

@app.route('/db-error')
def db_error():
    if db_connected:
        return redirect(url_for('dashboard'))
    return render_template('db_error.html', error=connection_error_message)

@app.errorhandler(404)
def page_not_found(e):
    return render_template('error_404.html'), 404

@app.route('/robots.txt')
def robots_txt_root():
    content = "User-agent: *\nDisallow:\n"
    response = make_response(content)
    response.headers['Content-Type'] = 'text/plain; charset=utf-8'
    return response

@app.route('/admin')
def admin_redirect():
    if session.get('is_admin', False):
        return redirect(url_for('admin.dashboard'))
    return redirect(url_for('auth.admin_login'))

@app.route('/')
def index():
    if get_valid_team_session():
        return redirect(url_for('dashboard'))
    return redirect(url_for('auth.login'))

@app.route('/dashboard')
@login_required
def dashboard():
    db = get_db()
    team_id = session['team_id']

    team = db.teams.find_one({"id": team_id})
    if not team:
        session.clear()
        return redirect(url_for('auth.login'))

    # Ranking — sort by points desc
    all_teams = list(db.teams.find({"is_banned": False}).sort("points", -1))

    rank = 0
    for idx, t in enumerate(all_teams):
        if t['id'] == team_id:
            rank = idx + 1
            break

    total_active_challenges = db.challenges.count_documents({"is_active": True})
    solved_list  = team.get("solved_challenges") or []
    solved_count = len(solved_list)

    settings     = db.event_settings.find_one({})
    end_time_str = settings.get("end_time") if settings else ""

    recent_submissions = list(
        db.submissions.find({"team_id": team_id}).sort("timestamp", -1).limit(5)
    )

    # Category breakdown
    category_breakdown = {}
    if solved_list:
        solved_ids = []
        for x in solved_list:
            try:
                solved_ids.append(int(x))
            except (ValueError, TypeError):
                pass
        if solved_ids:
            pipeline = [
                {"$match": {"id": {"$in": solved_ids}}},
                {"$group": {"_id": "$category", "count": {"$sum": 1}}}
            ]
            for item in db.challenges.aggregate(pipeline):
                category_breakdown[item['_id']] = item['count']

    return render_template('dashboard.html',
                           team=team,
                           rank=rank,
                           total_teams=len(all_teams),
                           solved_count=solved_count,
                           total_challenges=total_active_challenges,
                           end_time_str=end_time_str,
                           recent_submissions=recent_submissions,
                           category_breakdown=category_breakdown)

@app.route('/scoreboard')
@login_required
def scoreboard():
    db = get_db()
    settings = db.event_settings.find_one({})
    frozen   = settings.get("scoreboard_frozen", False) if settings else False
    teams_list = list(db.teams.find({"is_banned": False}).sort("points", -1))
    current_team_id = session.get('team_id')
    return render_template('scoreboard.html',
                           teams=teams_list,
                           current_team_id=current_team_id,
                           frozen=frozen,
                           settings=settings)

@app.route('/tools')
@login_required
def tools():
    return render_template('tools.html')

@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    db = get_db()
    team_id = session['team_id']
    team    = db.teams.find_one({"id": team_id})

    if request.method == 'POST':
        action = request.form.get('action')

        if action == 'update_profile':
            team_name = request.form.get('team_name', '').strip()
            if not team_name:
                flash("Team name cannot be empty.", "danger")
                return render_template('profile.html', team=team)
            if team_name != team['team_name']:
                existing = db.teams.find_one({"team_name": team_name})
                if existing:
                    flash("Team name is already taken.", "danger")
                    return render_template('profile.html', team=team)
            get_db()._c.table("teams").update({"team_name": team_name}).eq("id", team_id).execute()
            session['team_name'] = team_name
            flash("Profile updated successfully.", "success")
            return redirect(url_for('profile'))

        elif action == 'change_password':
            current_pw = request.form.get('current_password', '')
            new_pw     = request.form.get('new_password', '')
            confirm_pw = request.form.get('confirm_password', '')
            if not current_pw or not new_pw or not confirm_pw:
                flash("All password fields are required.", "danger")
                return render_template('profile.html', team=team)
            if not check_password_hash(team['password_hash'], current_pw):
                flash("Current password incorrect.", "danger")
                return render_template('profile.html', team=team)
            if len(new_pw) < 8:
                flash("New password must be at least 8 characters.", "danger")
                return render_template('profile.html', team=team)
            if new_pw != confirm_pw:
                flash("New passwords do not match.", "danger")
                return render_template('profile.html', team=team)
            get_db()._c.table("teams").update(
                {"password_hash": generate_password_hash(new_pw)}
            ).eq("id", team_id).execute()
            flash("Password updated successfully.", "success")
            return redirect(url_for('profile'))

    return render_template('profile.html', team=team)

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=True)
