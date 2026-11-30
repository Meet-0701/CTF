import hashlib
import json
from datetime import datetime
from flask import Blueprint, render_template, request, jsonify, session, abort
from database import get_db, db_connected
from auth import login_required

challenges_bp = Blueprint('challenges', __name__)

@challenges_bp.route('/challenges', methods=['GET'])
@login_required
def list_challenges():
    db = get_db()

    settings = db.event_settings.find_one({})
    if not settings:
        settings = {"event_name": "Cyber Bureau Investigation CTF", "challenges_visible": True}

    if not settings.get("challenges_visible", True):
        return render_template('challenges.html', released=False, settings=settings)

    team_id = session.get('team_id')
    team = db.teams.find_one({"id": team_id})
    if not team:
        abort(404, description="Team not found.")

    challenges = list(db.challenges.find({"is_active": True}))

    solved_set        = set(str(x) for x in (team.get("solved_challenges") or []))
    revealed_hints_set = set(team.get("revealed_hints") or [])

    processed_challenges = []
    for c in challenges:
        c_id_str = str(c['id'])
        c['id_str'] = c_id_str
        c['solved'] = c_id_str in solved_set

        # hints is stored as JSON string in Supabase; already decoded by _decode_row
        hints_raw = c.get('hints') or []
        if isinstance(hints_raw, str):
            try:
                hints_raw = json.loads(hints_raw)
            except Exception:
                hints_raw = []

        hints_processed = []
        for idx, hint in enumerate(hints_raw):
            hint_key = f"{c_id_str}:{idx}"
            hints_processed.append({
                "index": idx,
                "point_deduction": hint.get('point_deduction', 0),
                "unlocked": hint_key in revealed_hints_set,
                "text": hint.get('text') if hint_key in revealed_hints_set else ""
            })
        c['hints_list'] = hints_processed
        c.pop('flag_hash', None)
        processed_challenges.append(c)

    categories = sorted(list(set(c['category'] for c in processed_challenges)))

    return render_template('challenges.html',
                           released=True,
                           challenges=processed_challenges,
                           categories=categories,
                           settings=settings,
                           team=team)


@challenges_bp.route('/challenges/<int:id>/submit', methods=['POST'])
@login_required
def submit_flag(id):
    db = get_db()
    team_id = session.get('team_id')

    challenge = db.challenges.find_one({"id": id, "is_active": True})
    if not challenge:
        return jsonify({"status": "error", "message": "Challenge not found or inactive."}), 404

    team = db.teams.find_one({"id": team_id})
    if not team:
        return jsonify({"status": "error", "message": "Team profile not found."}), 404

    if team.get("is_banned", False):
        return jsonify({"status": "error", "message": "Your team has been banned."}), 403

    challenge_id_str = str(challenge['id'])
    solved_list = team.get("solved_challenges") or []
    if isinstance(solved_list, str):
        solved_list = json.loads(solved_list)

    if challenge_id_str in [str(x) for x in solved_list]:
        return jsonify({"status": "already_solved", "message": "Already solved by your team."})

    # Rate limit
    incorrect_attempts = db.submissions.count_documents({
        "team_id": team_id,
        "challenge_id": id,
        "is_correct": False
    })
    if incorrect_attempts >= 15:
        return jsonify({"status": "rate_limited",
                        "message": "Too many incorrect attempts! Submissions locked."}), 429

    submitted_flag = request.form.get('flag', '').strip()
    if not submitted_flag:
        return jsonify({"status": "error", "message": "Flag cannot be empty."}), 400

    submitted_hash = hashlib.sha256(submitted_flag.encode('utf-8')).hexdigest()
    is_correct = (submitted_hash == challenge['flag_hash'])
    timestamp  = datetime.now().isoformat()

    db.submissions.insert_one({
        "team_id":        team_id,
        "team_name":      team['team_name'],
        "challenge_id":   id,
        "challenge_name": challenge['name'],
        "submitted_flag": submitted_flag,
        "is_correct":     is_correct,
        "timestamp":      timestamp
    })

    if is_correct:
        hints_raw = challenge.get('hints') or []
        if isinstance(hints_raw, str):
            hints_raw = json.loads(hints_raw)

        revealed_hints = team.get("revealed_hints") or []
        if isinstance(revealed_hints, str):
            revealed_hints = json.loads(revealed_hints)

        deductions = 0
        for idx, hint in enumerate(hints_raw):
            if f"{challenge_id_str}:{idx}" in revealed_hints:
                deductions += hint.get('point_deduction', 0)

        points_awarded = max(0, challenge['points'] - deductions)

        # Update solved_challenges (append)
        solved_list.append(challenge_id_str)
        client = get_db()._c
        client.table("teams").update({
            "solved_challenges": json.dumps(solved_list),
            "points": (team.get("points") or 0) + points_awarded,
            "last_solve_time": timestamp
        }).eq("id", team_id).execute()

        return jsonify({"status": "correct",
                        "message": f"Flag captured! +{points_awarded} points awarded."})
    else:
        attempts_left = max(0, 15 - (incorrect_attempts + 1))
        return jsonify({"status": "incorrect",
                        "message": f"Incorrect flag. ({attempts_left} attempts remaining)"})


@challenges_bp.route('/challenges/<int:id>/hint/<int:hint_index>', methods=['POST'])
@login_required
def unlock_hint(id, hint_index):
    db = get_db()
    team_id = session.get('team_id')

    challenge = db.challenges.find_one({"id": id, "is_active": True})
    if not challenge:
        return jsonify({"status": "error", "message": "Challenge not found."}), 404

    team = db.teams.find_one({"id": team_id})
    if not team:
        return jsonify({"status": "error", "message": "Team not found."}), 404

    hints_raw = challenge.get('hints') or []
    if isinstance(hints_raw, str):
        hints_raw = json.loads(hints_raw)

    if hint_index < 0 or hint_index >= len(hints_raw):
        return jsonify({"status": "error", "message": "Hint index out of range."}), 404

    hint = hints_raw[hint_index]
    hint_key = f"{str(challenge['id'])}:{hint_index}"

    revealed_hints = team.get("revealed_hints") or []
    if isinstance(revealed_hints, str):
        revealed_hints = json.loads(revealed_hints)

    if hint_key in revealed_hints:
        return jsonify({"status": "already_unlocked", "hint_text": hint['text']})

    deduction = hint.get('point_deduction', 0)
    revealed_hints.append(hint_key)
    new_points = max(0, (team.get("points") or 0) - deduction)

    client = get_db()._c
    client.table("teams").update({
        "revealed_hints": json.dumps(revealed_hints),
        "points": new_points
    }).eq("id", team_id).execute()

    return jsonify({
        "status":     "unlocked",
        "hint_text":  hint['text'],
        "deduction":  deduction,
        "new_score":  new_points
    })
