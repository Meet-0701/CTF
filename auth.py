import os
from flask import Blueprint, render_template, redirect, url_for, flash, request, session
from functools import wraps
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from database import get_db
import database

auth_bp = Blueprint('auth', __name__)

# ---------------------------------------------------------------------------
# Decorators
# ---------------------------------------------------------------------------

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
        except Exception:
            pass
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
# Routes
# ---------------------------------------------------------------------------

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if not database.db_connected:
        return redirect(url_for('db_error'))
    if 'team_id' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        form_data = request.form
        team_name        = form_data.get('team_name', '').strip()
        username         = form_data.get('username', '').strip()
        password         = form_data.get('password', '')
        confirm_password = form_data.get('confirm_password', '')
        team_size        = form_data.get('team_size', '1')
        experience_level = form_data.get('experience_level', 'Beginner')

        import json
        leader = {
            "full_name": form_data.get('leader_full_name', '').strip(),
            "email":     form_data.get('leader_email', '').strip(),
            "mobile":    form_data.get('leader_mobile', '').strip(),
            "semester":  form_data.get('leader_semester', '').strip(),
            "division":  form_data.get('leader_division', '').strip()
        }

        # --- Validation ---
        if not team_name or not username or not password or not confirm_password:
            flash("All fields are required.", "danger")
            return render_template('register.html', form_data=form_data)
        if len(team_name) > 50:
            flash("Team name must be 50 characters or less.", "danger")
            return render_template('register.html', form_data=form_data)
        if len(username) > 30 or ' ' in username:
            flash("Username must be 30 chars max with no spaces.", "danger")
            return render_template('register.html', form_data=form_data)
        if len(password) < 8:
            flash("Password must be at least 8 characters long.", "danger")
            return render_template('register.html', form_data=form_data)
        if password != confirm_password:
            flash("Passwords do not match.", "danger")
            return render_template('register.html', form_data=form_data)

        try:
            team_size = int(team_size)
            if team_size < 1 or team_size > 4:
                raise ValueError
        except ValueError:
            flash("Team size must be between 1 and 4.", "danger")
            return render_template('register.html', form_data=form_data)

        if not all([leader['full_name'], leader['email'], leader['mobile'], leader['semester'], leader['division']]):
            flash("All team leader details are required.", "danger")
            return render_template('register.html', form_data=form_data)
        if len(leader['mobile']) != 10 or not leader['mobile'].isdigit():
            flash("Leader mobile number must be exactly 10 digits.", "danger")
            return render_template('register.html', form_data=form_data)
        if '@' not in leader['email']:
            flash("Invalid leader email format.", "danger")
            return render_template('register.html', form_data=form_data)

        members = []
        required_members = team_size - 1
        for i in range(1, required_members + 1):
            member = {
                "full_name": form_data.get(f'member_{i}_full_name', '').strip(),
                "email":     form_data.get(f'member_{i}_email', '').strip(),
                "mobile":    form_data.get(f'member_{i}_mobile', '').strip(),
                "semester":  form_data.get(f'member_{i}_semester', '').strip(),
                "division":  form_data.get(f'member_{i}_division', '').strip()
            }
            if not all([member['full_name'], member['email'], member['mobile'], member['semester'], member['division']]):
                flash(f"All details for Member {i} are required.", "danger")
                return render_template('register.html', form_data=form_data)
            if len(member['mobile']) != 10 or not member['mobile'].isdigit():
                flash(f"Member {i} mobile must be exactly 10 digits.", "danger")
                return render_template('register.html', form_data=form_data)
            if '@' not in member['email']:
                flash(f"Invalid email for Member {i}.", "danger")
                return render_template('register.html', form_data=form_data)
            members.append(member)

        try:
            db = get_db()
            if db.teams.find_one({"username": username}):
                flash("Username is already taken by another team.", "danger")
                return render_template('register.html', form_data=form_data)
            if db.teams.find_one({"team_name": team_name}):
                flash("Team name is already taken.", "danger")
                return render_template('register.html', form_data=form_data)

            new_team = {
                "team_name":       team_name,
                "username":        username,
                "password_hash":   generate_password_hash(password),
                "experience_level": experience_level,
                "leader":          leader,         # stored as JSONB in Supabase
                "members":         members,        # stored as JSONB
                "points":          0,
                "solved_challenges": [],           # JSONB array
                "revealed_hints":  [],             # JSONB array
                "created_at":      datetime.now().isoformat(),
                "is_banned":       False,
                "last_solve_time": None
            }
            db.teams.insert_one(new_team)
            flash("Team registered successfully! You can now log in.", "success")
            return redirect(url_for('auth.login'))

        except Exception as e:
            flash("An error occurred during registration. Please try again.", "danger")
            print(f"[ERROR] Registration failed: {e}")

    return render_template('register.html', form_data=None)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if not database.db_connected:
        return redirect(url_for('db_error'))
    if 'team_id' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        if not username or not password:
            flash("Please enter both username and password.", "danger")
            return render_template('login.html')

        try:
            db = get_db()
            team = db.teams.find_one({"username": username})

            if not team or not check_password_hash(team['password_hash'], password):
                flash("Invalid username or password.", "danger")
                return render_template('login.html')

            if team.get("is_banned", False):
                flash("Your team has been banned from the competition.", "danger")
                return render_template('login.html')

            session.clear()
            session['team_id']   = team['id']      # Supabase int primary key
            session['team_name'] = team['team_name']
            session['username']  = team['username']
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
