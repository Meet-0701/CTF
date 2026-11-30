import hashlib
import json
import csv
import io
from datetime import datetime, timedelta
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, session, Response
from werkzeug.security import generate_password_hash, check_password_hash
from database import get_db
from auth import admin_required

admin_bp = Blueprint('admin', __name__)

# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------

@admin_bp.route('/admin/dashboard', methods=['GET'])
@admin_required
def dashboard():
    db = get_db()

    total_teams       = db.teams.count_documents({})
    total_submissions = db.submissions.count_documents({})
    total_solves      = db.submissions.count_documents({"is_correct": True})

    pipeline = [
        {"$match": {"is_correct": True}},
        {"$group": {"_id": "$challenge_name", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}}
    ]
    solves_aggregated = list(db.submissions.aggregate(pipeline))

    if solves_aggregated:
        most_solved  = f"{solves_aggregated[0]['_id']} ({solves_aggregated[0]['count']} solves)"
        least_solved = f"{solves_aggregated[-1]['_id']} ({solves_aggregated[-1]['count']} solves)"
    else:
        most_solved = least_solved = "No solves yet"

    return render_template('admin_dashboard.html',
                           total_teams=total_teams,
                           total_submissions=total_submissions,
                           total_solves=total_solves,
                           most_solved=most_solved,
                           least_solved=least_solved)

# ---------------------------------------------------------------------------
# Challenges
# ---------------------------------------------------------------------------

@admin_bp.route('/admin/challenges', methods=['GET', 'POST'])
@admin_required
def challenges():
    db = get_db()

    if request.method == 'POST':
        name         = request.form.get('name', '').strip()
        category     = request.form.get('category', '').strip()
        points       = request.form.get('points', '0')
        difficulty   = request.form.get('difficulty', '1')
        description  = request.form.get('description', '').strip()
        flag         = request.form.get('flag', '').strip()
        resource_link = request.form.get('resource_link', '').strip()
        is_active    = request.form.get('is_active') == 'on'

        hint_texts      = request.form.getlist('hint_text[]')
        hint_deductions = request.form.getlist('hint_deduction[]')
        hints = []
        for text, deduction in zip(hint_texts, hint_deductions):
            if text.strip():
                try:
                    ded = int(deduction) if deduction else 0
                    hints.append({"text": text.strip(), "point_deduction": max(0, ded)})
                except ValueError:
                    hints.append({"text": text.strip(), "point_deduction": 0})

        if not name or not category or not points or not description or not flag:
            flash("Required fields (Name, Category, Points, Description, Flag) are missing.", "danger")
            return redirect(url_for('admin.challenges'))

        try:
            points_int     = int(points)
            difficulty_int = int(difficulty)
        except ValueError:
            flash("Points and Difficulty must be integers.", "danger")
            return redirect(url_for('admin.challenges'))

        db.submissions.insert_one  # just to trigger a touch; actual insert:
        db.challenges.insert_one({
            "name":         name,
            "category":     category,
            "points":       points_int,
            "difficulty":   difficulty_int,
            "description":  description,
            "hints":        hints,         # _encode_doc will json.dumps this
            "flag_hash":    hashlib.sha256(flag.encode()).hexdigest(),
            "resource_link": resource_link,
            "is_active":    is_active
        })
        flash(f"Challenge '{name}' created successfully.", "success")
        return redirect(url_for('admin.challenges'))

    challenges_list = list(db.challenges.find({}).sort("id", -1))
    return render_template('admin_challenges.html', challenges=challenges_list)


@admin_bp.route('/admin/challenges/<int:id>/edit', methods=['GET', 'POST'])
@admin_required
def edit_challenge(id):
    db = get_db()
    challenge = db.challenges.find_one({"id": id})
    if not challenge:
        flash("Challenge not found.", "danger")
        return redirect(url_for('admin.challenges'))

    if request.method == 'POST':
        name         = request.form.get('name', '').strip()
        category     = request.form.get('category', '').strip()
        points       = request.form.get('points', '0')
        difficulty   = request.form.get('difficulty', '1')
        description  = request.form.get('description', '').strip()
        flag         = request.form.get('flag', '').strip()
        resource_link = request.form.get('resource_link', '').strip()
        is_active    = request.form.get('is_active') == 'on'

        hint_texts      = request.form.getlist('hint_text[]')
        hint_deductions = request.form.getlist('hint_deduction[]')
        hints = []
        for text, deduction in zip(hint_texts, hint_deductions):
            if text.strip():
                try:
                    ded = int(deduction) if deduction else 0
                    hints.append({"text": text.strip(), "point_deduction": max(0, ded)})
                except ValueError:
                    hints.append({"text": text.strip(), "point_deduction": 0})

        if not name or not category or not points or not description:
            flash("Name, Category, Points, and Description are required.", "danger")
            return render_template('admin_challenge_edit.html', challenge=challenge)

        try:
            points_int     = int(points)
            difficulty_int = int(difficulty)
        except ValueError:
            flash("Points and Difficulty must be integers.", "danger")
            return render_template('admin_challenge_edit.html', challenge=challenge)

        update = {
            "name": name, "category": category, "points": points_int,
            "difficulty": difficulty_int, "description": description,
            "hints": json.dumps(hints), "resource_link": resource_link,
            "is_active": is_active
        }
        if flag:
            update["flag_hash"] = hashlib.sha256(flag.encode()).hexdigest()

        get_db()._c.table("challenges").update(update).eq("id", id).execute()
        flash(f"Challenge '{name}' updated successfully.", "success")
        return redirect(url_for('admin.challenges'))

    return render_template('admin_challenge_edit.html', challenge=challenge)


@admin_bp.route('/admin/challenges/<int:id>/toggle_active', methods=['POST'])
@admin_required
def toggle_challenge_active(id):
    db = get_db()
    challenge = db.challenges.find_one({"id": id})
    if not challenge:
        return jsonify({"status": "error", "message": "Challenge not found."}), 404
    new_state = not challenge.get("is_active", True)
    get_db()._c.table("challenges").update({"is_active": new_state}).eq("id", id).execute()
    return jsonify({"status": "success", "is_active": new_state})


@admin_bp.route('/admin/challenges/<int:id>/delete', methods=['POST'])
@admin_required
def delete_challenge(id):
    try:
        get_db()._c.table("challenges").delete().eq("id", id).execute()
        flash("Challenge deleted successfully.", "success")
    except Exception as e:
        flash(f"Failed to delete challenge: {e}", "danger")
    return redirect(url_for('admin.challenges'))

# ---------------------------------------------------------------------------
# Teams
# ---------------------------------------------------------------------------

@admin_bp.route('/admin/teams', methods=['GET'])
@admin_required
def teams():
    db = get_db()
    search = request.args.get('search', '').strip()
    query  = {"team_name": {"$regex": search}} if search else {}
    teams_list = list(db.teams.find(query).sort("points", -1))
    return render_template('admin_teams.html', teams=teams_list, search=search)


@admin_bp.route('/admin/teams/<int:id>/toggle_ban', methods=['POST'])
@admin_required
def toggle_team_ban(id):
    db = get_db()
    team = db.teams.find_one({"id": id})
    if not team:
        return jsonify({"status": "error", "message": "Team not found."}), 404
    new_state = not team.get("is_banned", False)
    get_db()._c.table("teams").update({"is_banned": new_state}).eq("id", id).execute()
    return jsonify({"status": "success", "is_banned": new_state})


@admin_bp.route('/admin/teams/<int:id>/delete', methods=['POST'])
@admin_required
def delete_team(id):
    try:
        get_db()._c.table("teams").delete().eq("id", id).execute()
        get_db()._c.table("submissions").delete().eq("team_id", id).execute()
        flash("Team and their submissions deleted successfully.", "success")
    except Exception as e:
        flash(f"Failed to delete team: {e}", "danger")
    return redirect(url_for('admin.teams'))


@admin_bp.route('/admin/teams/<int:id>/reset_password', methods=['POST'])
@admin_required
def reset_team_password(id):
    db  = get_db()
    team = db.teams.find_one({"id": id})
    if not team:
        return jsonify({"status": "error", "message": "Team not found."}), 404

    new_password  = request.form.get('new_password', '').strip()
    confirm       = request.form.get('confirm_password', '').strip()

    if not new_password:
        return jsonify({"status": "error", "message": "New password is required."}), 400
    if len(new_password) < 8:
        return jsonify({"status": "error", "message": "Password must be at least 8 characters."}), 400
    if new_password != confirm:
        return jsonify({"status": "error", "message": "Passwords do not match."}), 400

    hashed = generate_password_hash(new_password)
    try:
        get_db()._c.table("teams").update({"password_hash": hashed}).eq("id", id).execute()
    except Exception as e:
        return jsonify({"status": "error", "message": f"DB error: {e}"}), 500

    return jsonify({
        "status": "success",
        "message": f"Password reset successfully for {team.get('team_name', 'team')}."
    })


@admin_bp.route('/admin/teams/<int:id>/regenerate_login_id', methods=['POST'])
@admin_required
def regenerate_team_login_id(id):
    from auth import generate_unique_login_id
    db   = get_db()
    team = db.teams.find_one({"id": id})
    if not team:
        return jsonify({"status": "error", "message": "Team not found."}), 404

    old_login_id = team.get('login_id') or team.get('username', '')
    team_name    = team.get('team_name', '')

    new_login_id = generate_unique_login_id(db, team_name)

    try:
        # username column = login_id storage (via _map_col mapping)
        get_db()._c.table("teams").update({"username": new_login_id}).eq("id", id).execute()
    except Exception as e:
        return jsonify({"status": "error", "message": f"DB error: {e}"}), 500

    return jsonify({
        "status": "success",
        "old_login_id": old_login_id,
        "new_login_id": new_login_id,
        "team_name":    team_name,
        "message": f"Login ID regenerated for {team_name}: {old_login_id} → {new_login_id}"
    })


@admin_bp.route('/admin/teams/export', methods=['GET'])
@admin_required
def export_teams():
    db = get_db()
    teams = list(db.teams.find({}).sort("points", -1))

    si = io.StringIO()
    writer = csv.writer(si)
    header = ['team_name','login_id','team_size','points','solved','experience',
              'member1_name','member1_sem','member1_div',
              'member2_name','member2_sem','member2_div',
              'member3_name','member3_sem','member3_div']
    writer.writerow(header)

    for t in teams:
        solved = t.get('solved_challenges') or []
        members = t.get('members') or []
        team_size = t.get('team_size') or len(members) or 1
        row = [t.get('team_name',''), t.get('login_id') or t.get('username',''), team_size, t.get('points',0), len(solved), t.get('experience_level','')]
        for i in range(3):
            if i < len(members):
                m = members[i]
                if isinstance(m, dict):
                    row.extend([m.get('full_name',''), m.get('semester',''), m.get('division','')])
                else:
                    row.extend([m,'',''])
            else:
                row.extend(['','',''])
        writer.writerow(row)

    return Response(si.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment;filename=cbi_teams_export.csv"})

# ---------------------------------------------------------------------------
# Submissions
# ---------------------------------------------------------------------------

@admin_bp.route('/admin/submissions', methods=['GET'])
@admin_required
def submissions():
    db = get_db()
    team_filter      = request.args.get('team', '').strip()
    challenge_filter = request.args.get('challenge', '').strip()
    status_filter    = request.args.get('status', '').strip()

    query = {}
    if team_filter:
        query["team_name"] = {"$regex": team_filter}
    if challenge_filter:
        query["challenge_name"] = {"$regex": challenge_filter}
    if status_filter == "correct":
        query["is_correct"] = True
    elif status_filter == "incorrect":
        query["is_correct"] = False

    submissions_list = list(db.submissions.find(query).sort("timestamp", -1))

    # Cheat detection
    pipeline = [
        {"$match": {"is_correct": False}},
        {"$group": {
            "_id": "$submitted_flag",
            "count": {"$sum": 1},
            "sub_details": {"$push": {"id": "$_id", "team_id": "$team_id",
                                      "team_name": "$team_name", "timestamp": "$timestamp"}}
        }},
        {"$match": {"count": {"$gt": 1}}}
    ]
    collisions    = list(db.submissions.aggregate(pipeline))
    suspicious_ids = set()
    for coll in collisions:
        subs = sorted(coll['sub_details'], key=lambda x: x.get('timestamp') or '')
        for i in range(len(subs)):
            for j in range(i + 1, len(subs)):
                if subs[i]['team_id'] != subs[j]['team_id']:
                    from database import _parse_dt
                    t1 = _parse_dt(subs[i].get('timestamp'))
                    t2 = _parse_dt(subs[j].get('timestamp'))
                    if abs((t2 - t1).total_seconds()) <= 600:
                        suspicious_ids.add(str(subs[i]['id']))
                        suspicious_ids.add(str(subs[j]['id']))

    return render_template('admin_submissions.html',
                           submissions=submissions_list,
                           suspicious_ids=suspicious_ids,
                           team_filter=team_filter,
                           challenge_filter=challenge_filter,
                           status_filter=status_filter)

# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------

@admin_bp.route('/admin/settings', methods=['GET', 'POST'])
@admin_required
def settings():
    db = get_db()
    settings_doc = db.event_settings.find_one({})
    if not settings_doc:
        settings_doc = {
            "event_name": "Cyber Bureau Investigation CTF",
            "start_time": datetime.now().strftime("%Y-%m-%dT%H:%M"),
            "end_time":   (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%dT%H:%M"),
            "registration_open": True,
            "scoreboard_frozen": False,
            "challenges_visible": True
        }

    if request.method == 'POST':
        event_name          = request.form.get('event_name', '').strip()
        start_time          = request.form.get('start_time', '').strip()
        end_time            = request.form.get('end_time', '').strip()
        registration_open   = request.form.get('registration_open') == 'on'
        scoreboard_frozen   = request.form.get('scoreboard_frozen') == 'on'
        challenges_visible  = request.form.get('challenges_visible') == 'on'

        if not event_name or not start_time or not end_time:
            flash("Event Name, Start Time, and End Time are required.", "danger")
            return render_template('admin_settings.html', settings=settings_doc)

        updated = {
            "event_name": event_name, "start_time": start_time,
            "end_time": end_time, "registration_open": registration_open,
            "scoreboard_frozen": scoreboard_frozen,
            "challenges_visible": challenges_visible
        }

        client = get_db()._c
        if settings_doc.get('id'):
            client.table("event_settings").update(updated).eq("id", settings_doc['id']).execute()
        else:
            client.table("event_settings").insert(updated).execute()

        flash("Event settings updated successfully.", "success")
        return redirect(url_for('admin.settings'))

    return render_template('admin_settings.html', settings=settings_doc)


# ---------------------------------------------------------------------------
# Admin Credentials Change
# ---------------------------------------------------------------------------

@admin_bp.route('/admin/settings/credentials', methods=['POST'])
@admin_required
def change_credentials():
    db = get_db()

    current_password = request.form.get('current_password', '').strip()
    new_username     = request.form.get('new_username', '').strip()
    new_password     = request.form.get('new_password', '').strip()
    confirm_password = request.form.get('confirm_password', '').strip()

    # Fetch the current admin record
    admin_username = session.get('admin_username', '')
    admin = db.admins.find_one({'username': admin_username})
    if not admin:
        flash("Admin account not found. Please log in again.", "danger")
        return redirect(url_for('auth.admin_login'))

    # 1. Verify current password first — reject everything if wrong
    if not current_password or not check_password_hash(admin.get('password_hash', ''), current_password):
        flash("Current password is incorrect. No changes were made.", "danger")
        return redirect(url_for('admin.settings') + '#credentials')

    # 2. Check that at least one change was requested
    if not new_username and not new_password:
        flash("No changes submitted — provide a new username and/or new password.", "warning")
        return redirect(url_for('admin.settings') + '#credentials')

    updates = {}

    # 3. Username change validation
    if new_username:
        if new_username == admin_username:
            flash("New username is the same as the current one — no change made to username.", "warning")
            return redirect(url_for('admin.settings') + '#credentials')
        # Check uniqueness against other admin accounts
        existing = db.admins.find_one({'username': new_username})
        if existing and str(existing.get('id')) != str(admin.get('id')):
            flash("Username already in use by another admin account.", "danger")
            return redirect(url_for('admin.settings') + '#credentials')
        updates['username'] = new_username

    # 4. Password change validation
    if new_password:
        if len(new_password) < 8:
            flash("New password must be at least 8 characters long.", "danger")
            return redirect(url_for('admin.settings') + '#credentials')
        if new_password != confirm_password:
            flash("New password and confirmation do not match.", "danger")
            return redirect(url_for('admin.settings') + '#credentials')
        updates['password_hash'] = generate_password_hash(new_password)

    # 5. Apply updates to Supabase
    try:
        admin_id = admin.get('id') or admin.get('_id')
        get_db()._c.table('admins').update(updates).eq('id', admin_id).execute()
    except Exception as e:
        flash(f"Database error while saving credentials: {e}", "danger")
        return redirect(url_for('admin.settings') + '#credentials')

    # 6. Session handling — force re-login for security after any credential change
    session.clear()
    flash("Credentials updated successfully. Please log in with your new credentials.", "success")
    return redirect(url_for('auth.admin_login'))
