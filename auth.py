import os
import re
import random
import string
from flask import Blueprint, render_template, redirect, url_for, flash, request, session, jsonify
from functools import wraps
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from database import get_db
import database

auth_bp = Blueprint('auth', __name__)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def generate_unique_login_id(db, team_name: str) -> str:
    """
    Generate a guaranteed-unique Login ID from team_name:
    - Uppercase, strip all spaces & non-alphanumeric chars
    - Fallback to 'TEAM' + 4 random alphanumeric chars if empty
    - Append 2-digit suffix 01..99 until unused in db.teams
    """
    base = re.sub(r'[^A-Za-z0-9]', '', team_name or '').upper()
    if not base:
        rand_part = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
        base = f"TEAM{rand_part}"

    # Keep base reasonable length so base + 2 digits <= 30 chars
    base = base[:26]

    for i in range(1, 100):
        candidate = f"{base}{i:02d}"
        if not db.teams.find_one({"login_id": candidate}):
            return candidate

    # Fallback if 01-99 are all exhausted
    for _ in range(20):
        suffix = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
        candidate = f"{base[:24]}{suffix}"
        if not db.teams.find_one({"login_id": candidate}):
            return candidate

    return f"{base[:20]}{random.randint(1000, 9999)}"


# ---------------------------------------------------------------------------
# Decorators
# ---------------------------------------------------------------------------

def get_valid_team_session():
    """Verify session['team_id'] corresponds to an existing, non-banned team in DB.
    Clears session and returns None if missing, invalid, banned, or DB check fails."""
    team_id = session.get('team_id')
    if not team_id:
        return None
    try:
        db = get_db()
        team = db.teams.find_one({"id": team_id})
        if not team or team.get("is_banned", False):
            session.clear()
            return None
        return team
    except Exception as e:
        print(f"[ERROR] Session verification failed: {e}")
        return None


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not database.db_connected:
            return redirect(url_for('db_error'))
        if 'team_id' not in session:
            flash("Please log in to access this page.", "warning")
            return redirect(url_for('auth.login'))
        try:
            db = get_db()
            team = db.teams.find_one({"id": session['team_id']})
            if not team:
                session.clear()
                flash("Your team session is invalid.", "danger")
                return redirect(url_for('auth.login'))
            if team.get("is_banned", False):
                session.clear()
                flash("Your team has been banned from the competition.", "danger")
                return redirect(url_for('auth.login'))
        except Exception as e:
            print(f"[ERROR] login_required DB check failed: {e}")
            flash("Unable to verify session. Please log in again.", "warning")
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not database.db_connected:
            return redirect(url_for('db_error'))
        if not session.get('is_admin', False):
            flash("Administrator login required.", "warning")
            return redirect(url_for('auth.admin_login'))
        return f(*args, **kwargs)
    return decorated_function


# ---------------------------------------------------------------------------
# API: Auto-generate Login ID preview
# ---------------------------------------------------------------------------

@auth_bp.route('/api/generate-login-id', methods=['POST'])
def api_generate_login_id():
    if not database.db_connected:
        return jsonify({"error": "Database not connected"}), 503
    data = request.get_json(silent=True) or {}
    team_name = (data.get('team_name') or '').strip()
    if not team_name:
        return jsonify({"login_id": ""})
    try:
        db = get_db()
        login_id = generate_unique_login_id(db, team_name)
        return jsonify({"login_id": login_id})
    except Exception as e:
        print(f"[ERROR] Login ID preview failed: {e}")
        return jsonify({"error": "Failed to generate Login ID"}), 500


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if not database.db_connected:
        return redirect(url_for('db_error'))
    if get_valid_team_session():
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        form_data        = request.form
        team_name        = form_data.get('team_name', '').strip()
        preview_login_id = form_data.get('login_id', '').strip().upper()
        password         = form_data.get('password', '')
        confirm_password = form_data.get('confirm_password', '')
        team_size_raw    = form_data.get('team_size', '1')
        experience_level = form_data.get('experience_level', 'Beginner')

        # --- Validation ---
        if not team_name or not password or not confirm_password:
            flash("Team Name, Password, and Confirm Password are required.", "danger")
            return render_template('register.html', form_data=form_data)
        if len(team_name) > 50:
            flash("Team name must be 50 characters or less.", "danger")
            return render_template('register.html', form_data=form_data)
        if len(password) < 8:
            flash("Password must be at least 8 characters long.", "danger")
            return render_template('register.html', form_data=form_data)
        if password != confirm_password:
            flash("Passwords do not match.", "danger")
            return render_template('register.html', form_data=form_data)

        try:
            team_size = int(team_size_raw)
            if team_size < 1 or team_size > 3:
                raise ValueError
        except ValueError:
            flash("Team size must be between 1 and 3.", "danger")
            return render_template('register.html', form_data=form_data)

        # Parse & validate exact `team_size` member blocks
        members = []
        for i in range(1, team_size + 1):
            member = {
                "full_name": form_data.get(f'member_{i}_full_name', '').strip(),
                "semester":  form_data.get(f'member_{i}_semester', '').strip(),
                "division":  form_data.get(f'member_{i}_division', '').strip()
            }
            if not all([member['full_name'], member['semester'], member['division']]):
                flash(f"All details (Full Name, Semester, Division) for Member {i} are required.", "danger")
                return render_template('register.html', form_data=form_data)
            members.append(member)

        try:
            db = get_db()

            if db.teams.find_one({"team_name": team_name}):
                flash("Team name is already taken.", "danger")
                return render_template('register.html', form_data=form_data)

            # Determine guaranteed-unique Login ID
            # Re-verify preview_login_id if valid; otherwise (or if race-taken) generate fresh
            base_expected = re.sub(r'[^A-Za-z0-9]', '', team_name).upper()[:26]
            if preview_login_id and (
                (base_expected and preview_login_id.startswith(base_expected))
                or (not base_expected and preview_login_id.startswith("TEAM"))
            ) and not db.teams.find_one({"login_id": preview_login_id}):
                final_login_id = preview_login_id
            else:
                final_login_id = generate_unique_login_id(db, team_name)

            # Insert with race-condition retry loop on login_id uniqueness
            inserted = False
            for _ in range(5):
                new_team = {
                    "team_name":         team_name,
                    "login_id":          final_login_id,
                    "password_hash":     generate_password_hash(password),
                    "experience_level":  experience_level,
                    "team_size":         team_size,
                    "leader":            {},
                    "members":           members,
                    "points":            0,
                    "solved_challenges": [],
                    "revealed_hints":    [],
                    "created_at":        datetime.now().isoformat(),
                    "is_banned":         False,
                    "last_solve_time":   None
                }
                try:
                    db.teams.insert_one(new_team)
                    inserted = True
                    break
                except Exception as ins_err:
                    err_msg = str(ins_err).lower()
                    if "23505" in err_msg or "duplicate" in err_msg or "unique" in err_msg:
                        if "team_name" in err_msg:
                            flash("Team name is already taken.", "danger")
                            return render_template('register.html', form_data=form_data)
                        # login_id collided in race condition — regenerate and retry
                        final_login_id = generate_unique_login_id(db, team_name)
                        continue
                    raise ins_err

            if not inserted:
                flash("Could not assign a unique Login ID. Please try again.", "danger")
                return render_template('register.html', form_data=form_data)

            return render_template(
                'register.html',
                form_data=None,
                registration_success=True,
                assigned_login_id=final_login_id,
                registered_team_name=team_name
            )

        except Exception as e:
            flash("An error occurred during registration. Please try again.", "danger")
            print(f"[ERROR] Registration failed: {e}")

    return render_template('register.html', form_data=None)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if not database.db_connected:
        return redirect(url_for('db_error'))
    if get_valid_team_session():
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        raw_login_id = (request.form.get('login_id') or request.form.get('username') or '').strip()
        password     = request.form.get('password', '')

        if not raw_login_id or not password:
            flash("Please enter both Login ID and Password.", "danger")
            return render_template('login.html')

        try:
            db = get_db()
            team = db.teams.find_one({"login_id": raw_login_id.upper()})
            if not team and raw_login_id != raw_login_id.upper():
                # Backward-compatible fallback for any older mixed/lowercase legacy accounts
                team = db.teams.find_one({"login_id": raw_login_id})

            if not team or not check_password_hash(team['password_hash'], password):
                flash("Invalid Login ID or Password.", "danger")
                return render_template('login.html')

            if team.get("is_banned", False):
                flash("Your team has been banned from the competition.", "danger")
                return render_template('login.html')

            session.clear()
            session.permanent = True
            session['team_id']   = team['id']
            session['team_name'] = team['team_name']
            session['login_id']  = team.get('login_id') or team.get('username', '')
            session['username']  = session['login_id']
            return redirect(url_for('dashboard'))

        except Exception as e:
            flash("An error occurred during login. Please try again.", "danger")
            print(f"[ERROR] Login failed: {e}")

    return render_template('login.html')


@auth_bp.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if not database.db_connected:
        return redirect(url_for('db_error'))
    if session.get('is_admin', False):
        return redirect(url_for('admin.dashboard'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        if not username or not password:
            flash("Please enter both username and password.", "danger")
            return render_template('admin_login.html')

        try:
            db = get_db()
            admin = db.admins.find_one({"username": username})

            if not admin or not check_password_hash(admin['password_hash'], password):
                flash("Invalid admin credentials.", "danger")
                return render_template('admin_login.html')

            session.clear()
            session.permanent = True
            session['is_admin']       = True
            session['admin_username'] = admin['username']
            return redirect(url_for('admin.dashboard'))

        except Exception as e:
            flash("An error occurred during admin login. Please try again.", "danger")
            print(f"[ERROR] Admin login failed: {e}")

    return render_template('admin_login.html')


@auth_bp.route('/logout')
def logout():
    session.clear()
    flash("You have logged out successfully.", "info")
    return redirect(url_for('auth.login'))
