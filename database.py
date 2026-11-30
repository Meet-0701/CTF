import os
import hashlib
import json
from datetime import datetime, timedelta
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_SERVICE_KEY = os.getenv("SUPABASE_SERVICE_KEY")

db_connected = False
connection_error_message = ""
_supabase_client = None

def get_client():
    global _supabase_client
    if _supabase_client is None:
        from supabase import create_client
        _supabase_client = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY)
    return _supabase_client

def check_db_connection():
    global db_connected, connection_error_message

    if not SUPABASE_URL or not SUPABASE_SERVICE_KEY:
        connection_error_message = "SUPABASE_URL or SUPABASE_SERVICE_KEY not set in .env"
        db_connected = False
        print("\n" + "="*80)
        print(" [ERROR] Supabase credentials missing in .env file.")
        print("="*80 + "\n")
        return False

    try:
        client = get_client()
        # Simple ping — list tables in event_settings
        client.table("event_settings").select("id").limit(1).execute()
        db_connected = True
        connection_error_message = ""
        print("\n" + "="*80)
        print(" [SUCCESS] Connected to Supabase (PostgreSQL)!")
        print(f" Project URL: {SUPABASE_URL}")
        print("="*80 + "\n")
        seed_database()
        return True
    except Exception as e:
        db_connected = False
        connection_error_message = str(e)
        print("\n" + "="*80)
        print(" [ERROR] Supabase connection failed:")
        print(f" {connection_error_message}")
        print("="*80 + "\n")
        return False

def get_db():
    """Returns the supabase client. Raises if not connected."""
    if not db_connected:
        raise ConnectionError(f"Database not connected. {connection_error_message}")
    return get_client()

# ---------------------------------------------------------------------------
# Seed helpers
# ---------------------------------------------------------------------------

def seed_database():
    try:
        client = get_client()

        # 1. Seed admin
        res = client.table("admins").select("id").limit(1).execute()
        if not res.data:
            client.table("admins").insert({
                "username": "admin",
                "password_hash": generate_password_hash("ChangeMe123!")
            }).execute()
            print("\n" + "!"*80)
            print(" [WARNING] SEEDED DEFAULT ADMIN ACCOUNT")
            print(" Username: admin  |  Password: ChangeMe123!")
            print(" Change this immediately via /admin/settings")
            print("!"*80 + "\n")

        # 2. Seed event settings
        res = client.table("event_settings").select("id").limit(1).execute()
        if not res.data:
            now = datetime.now()
            client.table("event_settings").insert({
                "event_name": "Cyber Bureau Investigation CTF",
                "start_time": now.strftime("%Y-%m-%dT%H:%M"),
                "end_time": (now + timedelta(days=1)).strftime("%Y-%m-%dT%H:%M"),
                "registration_open": True,
                "scoreboard_frozen": False,
                "challenges_visible": True
            }).execute()
            print(" [INFO] Seeded default event settings.")

        # 3. Seed challenges
        res = client.table("challenges").select("id").limit(1).execute()
        if not res.data:
            _seed_challenges(client)

    except Exception as e:
        print(f" [ERROR] Seeding failed: {e}")


def _seed_challenges(client):
    seeded = False
    try:
        import importlib.util
        sc_path = os.path.join(os.path.dirname(__file__), "seed_challenges.py")
        if os.path.exists(sc_path):
            spec = importlib.util.spec_from_file_location("seed_challenges_data", sc_path)
            if spec and spec.loader:
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                if hasattr(mod, "CHALLENGES"):
                    rows = []
                    for ch in mod.CHALLENGES:
                        rows.append({
                            "name": ch["name"],
                            "category": ch["category"],
                            "points": ch["points"],
                            "difficulty": ch["difficulty"],
                            "description": ch["description"],
                            "hints": json.dumps(ch.get("hints", [])),
                            "flag_hash": hashlib.sha256(ch["flag"].encode()).hexdigest(),
                            "resource_link": ch.get("resource_link", ""),
                            "is_active": True
                        })
                    if rows:
                        client.table("challenges").insert(rows).execute()
                        print(f" [INFO] Seeded {len(rows)} challenges.")
                        seeded = True
    except Exception as se:
        print(f" [INFO] seed_challenges fallback: {se}")

    if not seeded:
        sample = [
            {"name": "Inspector General", "category": "Web", "points": 100, "difficulty": 1,
             "description": "There's a hidden flag in the source code of this page. Can you inspect your way to victory?",
             "hints": json.dumps([{"text": "Use F12 or right-click to inspect the page source.", "point_deduction": 20}]),
             "flag_hash": hashlib.sha256(b"flag{inspect_element_is_your_friend}").hexdigest(),
             "resource_link": "", "is_active": True},
            {"name": "Caesar's Shift", "category": "Crypto", "points": 150, "difficulty": 1,
             "description": "We intercepted this encrypted message: 'synt{e1_p31v4e_p1c31_v1_z30}'. Shift of 13.",
             "hints": json.dumps([{"text": "ROT13 is a simple Caesar cipher with a shift of 13.", "point_deduction": 30}]),
             "flag_hash": hashlib.sha256(b"flag{r1_c31i4r_c1p31_i1_m30}").hexdigest(),
             "resource_link": "", "is_active": True},
        ]
        client.table("challenges").insert(sample).execute()
        print(" [INFO] Seeded sample challenges.")


# ---------------------------------------------------------------------------
# Convenience wrappers used in routes (thin layer over supabase-py)
# ---------------------------------------------------------------------------

class DB:
    """
    Thin wrapper so existing route code like db.teams.find_one(...)
    can be migrated incrementally. Each sub-object exposes the
    methods actually used in this project.
    """
    def __init__(self, client):
        self._c = client
        self.teams       = _Table(client, "teams")
        self.admins      = _Table(client, "admins")
        self.challenges  = _Table(client, "challenges")
        self.submissions = _Table(client, "submissions")
        self.event_settings = _Table(client, "event_settings")


class _Table:
    def __init__(self, client, name):
        self._c = client
        self._name = name

    def _map_col(self, key: str) -> str:
        if self._name == "teams" and key == "login_id":
            return "username"
        return key

    # -- READ --
    def find_one(self, query: dict):
        q = self._c.table(self._name).select("*")
        for k, v in query.items():
            if isinstance(v, dict):
                pass
            else:
                q = q.eq(self._map_col(k), v)
        res = q.limit(1).execute()
        row = res.data[0] if res.data else None
        return _decode_row(row, self._name)

    def find(self, query: dict = None, sort=None):
        return _Cursor(self._c, self._name, query or {}, sort)

    def count_documents(self, query: dict = None):
        q = self._c.table(self._name).select("id", count="exact")
        if query:
            for k, v in (query or {}).items():
                if not isinstance(v, dict):
                    q = q.eq(k, v)
        res = q.execute()
        return res.count or 0

    def aggregate(self, pipeline):
        """
        Only the specific pipelines used in this project are supported.
        Returns a list of dicts matching the MongoDB aggregate shape.
        """
        return _run_aggregate(self._c, self._name, pipeline)

    # -- WRITE --
    def insert_one(self, doc: dict):
        clean = _encode_doc(doc, self._name)
        res = self._c.table(self._name).insert(clean).execute()
        row = res.data[0] if res.data else {}
        return _InsertResult(row.get("id"))

    def insert_many(self, docs):
        clean = [_encode_doc(d, self._name) for d in docs]
        self._c.table(self._name).insert(clean).execute()

    def update_one(self, query: dict, update: dict, upsert=False):
        # Build SET payload
        set_data = {}
        if "$set" in update:
            set_data.update(update["$set"])
        if "$inc" in update:
            # Fetch current then add delta
            row = self.find_one(query)
            if row:
                for field, delta in update["$inc"].items():
                    set_data[field] = (row.get(field) or 0) + delta
        if "$push" in update:
            # Fetch current array then append
            row = self.find_one(query)
            if row:
                for field, value in update["$push"].items():
                    current = row.get(field) or []
                    if not isinstance(current, list):
                        try:
                            current = json.loads(current)
                        except Exception:
                            current = []
                    current.append(value)
                    set_data[field] = json.dumps(current)

        if not set_data:
            return

        clean_set = _encode_doc(set_data, self._name)
        q = self._c.table(self._name).update(clean_set)
        for k, v in query.items():
            if not isinstance(v, dict):
                q = q.eq(k, v)
        q.execute()

    def delete_one(self, query: dict):
        q = self._c.table(self._name).delete()
        for k, v in query.items():
            if not isinstance(v, dict):
                q = q.eq(k, v)
        q.execute()

    def delete_many(self, query: dict):
        self.delete_one(query)  # Supabase delete matches all rows that satisfy


class _Cursor:
    def __init__(self, client, name, query, sort):
        self._c = client
        self._name = name
        self._query = query
        self._sort = sort
        self._limit_val = None

    def sort(self, key_or_list, direction=None):
        if isinstance(key_or_list, list):
            self._sort = key_or_list
        else:
            self._sort = [(key_or_list, direction)]
        return self

    def limit(self, n):
        self._limit_val = n
        return self

    def __iter__(self):
        return iter(self._execute())

    def __len__(self):
        return len(self._execute())

    def _execute(self):
        q = self._c.table(self._name).select("*")
        for k, v in self._query.items():
            if isinstance(v, dict):
                if "$regex" in v:
                    q = q.ilike(k, f"%{v['$regex']}%")
                elif "$in" in v:
                    q = q.in_(k, [str(x) for x in v["$in"]])
            else:
                q = q.eq(k, v)
        if self._sort:
            pairs = self._sort if isinstance(self._sort, list) else [(self._sort, 1)]
            for field, direction in pairs:
                q = q.order(field, desc=(direction == -1))
        if self._limit_val:
            q = q.limit(self._limit_val)
        res = q.execute()
        return [_decode_row(r, self._name) for r in (res.data or [])]


class _InsertResult:
    def __init__(self, inserted_id):
        self.inserted_id = inserted_id


def _encode_doc(doc: dict, table_name: str) -> dict:
    """Convert Python types to Supabase-safe types before INSERT/UPDATE."""
    out = {}
    for k, v in doc.items():
        if k == "_id":
            continue  # Skip MongoDB _id field — Supabase uses auto-increment `id`
        if table_name == "teams":
            if k == "login_id":
                k = "username"  # Maps login_id to UNIQUE username column in Supabase
            elif k == "team_size":
                continue  # Derived from len(members) so no extra Supabase column needed
        if isinstance(v, (list, dict)):
            out[k] = json.dumps(v)
        elif isinstance(v, datetime):
            out[k] = v.isoformat()
        else:
            out[k] = v
    return out


def _decode_row(row: dict, table_name: str):
    """Convert JSON strings back to Python lists/dicts and ISO timestamps to datetime."""
    if row is None:
        return None
    out = dict(row)
    # Map Supabase int `id` back to `_id` for compatibility with existing route code
    if "id" in out:
        out["_id"] = out["id"]
    # Decode known JSON columns
    for field in ("hints", "solved_challenges", "revealed_hints", "members", "leader"):
        if field in out and isinstance(out[field], str):
            try:
                out[field] = json.loads(out[field])
            except Exception:
                pass
    # Teams convenience fields: login_id & team_size
    if table_name == "teams":
        out["login_id"] = out.get("login_id") or out.get("username", "")
        members_list = out.get("members") or []
        leader_obj = out.get("leader") or {}
        if leader_obj and isinstance(leader_obj, dict) and leader_obj.get("full_name"):
            out["team_size"] = 1 + len(members_list)
        else:
            out["team_size"] = len(members_list) if members_list else 1
    # Parse ISO timestamp strings into datetime objects so .strftime() works in templates
    for dt_field in ("created_at", "timestamp", "last_solve_time"):
        val = out.get(dt_field)
        if isinstance(val, str) and val:
            try:
                out[dt_field] = datetime.fromisoformat(val.replace("Z", "+00:00"))
            except Exception:
                pass
    return out


# ---------------------------------------------------------------------------
# Aggregate helpers
# ---------------------------------------------------------------------------

def _run_aggregate(client, table_name, pipeline):
    """
    Supports the specific pipelines used in admin.py and app.py.
    Not a general MongoDB aggregation engine.
    """
    # Pipeline 1: submissions grouped by challenge_name (most/least solved)
    # Pipeline 2: submissions grouped by submitted_flag (cheat detection)
    # Pipeline 3: challenges grouped by category

    match_stage = {}
    group_stage = {}
    second_match = {}

    for stage in pipeline:
        if "$match" in stage:
            if not group_stage:
                match_stage = stage["$match"]
            else:
                second_match = stage["$match"]
        elif "$group" in stage:
            group_stage = stage["$group"]

    # Fetch all rows matching the first $match
    q = client.table(table_name).select("*")
    for k, v in match_stage.items():
        if isinstance(v, dict):
            if "$gt" in v:
                q = q.gt(k, v["$gt"])
            elif "$in" in v:
                q = q.in_(k, [str(x) for x in v["$in"]])
        else:
            q = q.eq(k, v)
    res = q.execute()
    rows = [_decode_row(r, table_name) for r in (res.data or [])]

    # Determine grouping field
    group_id_field = group_stage.get("_id", "").lstrip("$")
    if not group_id_field:
        return []

    # Group in Python
    from collections import defaultdict
    groups = defaultdict(list)
    for row in rows:
        key = row.get(group_id_field, "")
        groups[key].append(row)

    result = []
    for key, group_rows in groups.items():
        entry = {"_id": key, "count": len(group_rows)}
        # sub_details for cheat detection pipeline
        if "sub_details" in group_stage:
            entry["sub_details"] = [{
                "id": r.get("id"),
                "team_id": r.get("team_id"),
                "team_name": r.get("team_name"),
                "timestamp": _parse_dt(r.get("timestamp"))
            } for r in group_rows]
        result.append(entry)

    # Apply second $match (e.g. count > 1)
    if second_match:
        for k, v in second_match.items():
            if isinstance(v, dict) and "$gt" in v:
                result = [r for r in result if r.get(k, 0) > v["$gt"]]

    # Sort by count desc (matches MongoDB default for these pipelines)
    result.sort(key=lambda x: x["count"], reverse=True)
    return result


def _parse_dt(val):
    if isinstance(val, datetime):
        return val
    if isinstance(val, str):
        try:
            return datetime.fromisoformat(val)
        except Exception:
            pass
    return datetime.min


# ---------------------------------------------------------------------------
# Global DB object (used as `db = get_db()` throughout routes)
# ---------------------------------------------------------------------------

_db_wrapper = None

def get_db():
    global _db_wrapper
    if not db_connected:
        raise ConnectionError(f"Database not connected. {connection_error_message}")
    if _db_wrapper is None:
        _db_wrapper = DB(get_client())
    return _db_wrapper


# Initialize on import
check_db_connection()
