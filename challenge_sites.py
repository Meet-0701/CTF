import os
import sqlite3
from flask import Blueprint, render_template_string, request, make_response, send_from_directory, redirect, url_for
from werkzeug.utils import secure_filename

challenge_sites_bp = Blueprint('challenge_sites', __name__, url_prefix='/challenge-site')

# Helper to query challenge sqlite database
def query_sqlite(query, one=False):
    import shutil
    import tempfile
    src_db = os.path.join(os.path.dirname(os.path.abspath(__file__)), "challenge_data.db")
    tmp_db = os.path.join(tempfile.gettempdir(), "challenge_data.db")
    if not os.path.exists(tmp_db) and os.path.exists(src_db):
        shutil.copy2(src_db, tmp_db)
    db_path = tmp_db if os.path.exists(tmp_db) else src_db
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    try:
        cursor.execute(query)
        rv = cursor.fetchall()
        conn.commit()
        return (rv[0] if rv else None) if one else rv
    except Exception as e:
        raise e
    finally:
        conn.close()

# Base styling for all challenge sites (dark terminal CRT look matching main site)
BASE_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{{ title }}</title>
    <style>
        :root {
            --bg-color: #070b12;
            --panel-bg: #0d1527;
            --accent: #00ffb2;
            --text: #c5d1e6;
            --text-muted: #7d8a9e;
            --border-color: rgba(0, 255, 178, 0.15);
        }
        *, *::before, *::after {
            box-sizing: border-box;
        }
        html, body {
            max-width: 100%;
            overflow-x: hidden;
        }
        body {
            background-color: var(--bg-color);
            color: var(--text);
            font-family: 'Courier New', Courier, monospace;
            padding: 40px;
            max-width: 800px;
            width: 100%;
            margin: 0 auto;
        }
        .container {
            background-color: var(--panel-bg);
            border: 1px solid var(--border-color);
            padding: 30px;
            box-shadow: 0 0 20px rgba(0, 255, 178, 0.05);
            border-radius: 4px;
            max-width: 100%;
            overflow-wrap: break-word;
            word-wrap: break-word;
        }
        h1, h2, h3 {
            color: var(--accent);
            border-bottom: 1px solid var(--border-color);
            padding-bottom: 10px;
            word-break: break-word;
        }
        h1 { font-size: clamp(1.2rem, 4.5vw, 1.9rem); }
        h2 { font-size: clamp(1.05rem, 4vw, 1.5rem); }
        h3 { font-size: clamp(0.95rem, 3.5vw, 1.25rem); }
        p {
            line-height: 1.6;
        }
        .terminal-btn {
            background: transparent;
            color: var(--accent);
            border: 1px solid var(--accent);
            padding: 10px 20px;
            min-height: 44px;
            font-family: inherit;
            cursor: pointer;
            text-decoration: none;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            margin-top: 15px;
            transition: all 0.2s ease;
            max-width: 100%;
            text-align: center;
        }
        .terminal-btn:hover {
            background: rgba(0, 255, 178, 0.1);
            box-shadow: 0 0 10px rgba(0, 255, 178, 0.2);
        }
        .terminal-input {
            background: rgba(7, 11, 18, 0.6);
            border: 1px solid var(--border-color);
            color: #fff;
            padding: 10px;
            min-height: 44px;
            font-family: inherit;
            width: 100%;
            box-sizing: border-box;
            margin-bottom: 15px;
            max-width: 100%;
        }
        .terminal-input:focus {
            outline: none;
            border-color: var(--accent);
        }
        .alert {
            background: rgba(0, 255, 178, 0.1);
            border-left: 4px solid var(--accent);
            padding: 15px;
            margin: 15px 0;
            overflow-wrap: anywhere;
            word-break: break-word;
            max-width: 100%;
        }
        .alert-error {
            background: rgba(255, 59, 92, 0.1);
            border-left: 4px solid #ff3b5c;
            color: #ff3b5c;
        }
        .flag-box {
            background: rgba(0, 255, 178, 0.15);
            border: 1px dashed var(--accent);
            padding: 10px;
            text-align: center;
            font-weight: bold;
            margin-top: 20px;
            font-size: clamp(0.85rem, 3.5vw, 1.1rem);
            color: #fff;
            word-break: break-all;
            overflow-wrap: anywhere;
            max-width: 100%;
        }
        .table-wrap {
            width: 100%;
            max-width: 100%;
            overflow-x: auto;
            -webkit-overflow-scrolling: touch;
            margin-top: 20px;
        }
        table {
            width: 100%;
            border-collapse: collapse;
        }
        th, td {
            border: 1px solid var(--border-color);
            padding: 12px;
            text-align: left;
            word-break: break-word;
        }
        th {
            background: rgba(0, 255, 178, 0.05);
            color: var(--accent);
        }
        @media (max-width: 768px) {
            body {
                padding: 16px 12px;
            }
            .container {
                padding: 20px 14px;
            }
            .terminal-input {
                font-size: 16px;
            }
            th, td {
                padding: 8px 10px;
                font-size: 0.85rem;
            }
        }
        @media (max-width: 480px) {
            body {
                padding: 10px 8px;
            }
            .container {
                padding: 16px 12px;
            }
            .terminal-btn {
                width: 100%;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        {{ body_content | safe }}
    </div>
</body>
</html>
"""

# 1. Hidden Welcome
@challenge_sites_bp.route('/hidden-welcome')
def hidden_welcome():
    body = """
    <h1>TechCore Systems Welcome Portal</h1>
    <p>Welcome to the TechCore employee intranet dashboard. We are glad to have you on board!</p>
    <p>All newly onboarded investigators and engineers are required to complete the initial safety walkthrough and configure their terminal profiles.</p>
    <p class="monospace" style="color: var(--text-muted); font-size: 0.85rem;">&gt; System Status: Operational</p>
    <!-- flag{html_comments_are_not_hidden} -->
    """
    return render_template_string(BASE_HTML, title="TechCore Welcome Portal", body_content=body)

# 2. Curious Robots
@challenge_sites_bp.route('/curious-robots')
def curious_robots():
    body = """
    <h1>TechCore Search Engine Gateway</h1>
    <p>This directory serves public resources. Indexing crawlers are requested to follow guidelines defined in our local policy files.</p>
    <p>If you are a web crawler, please look for the crawl rules at the standard location for this site.</p>
    <p style="color: var(--text-muted); font-size: 0.85rem;">&gt; HINT: The crawl policy file is located at the root of this challenge domain.</p>
    """
    return render_template_string(BASE_HTML, title="Curious Robots", body_content=body)

# Redirect if student tries /curious-robots/robots.txt (common wrong guess)
@challenge_sites_bp.route('/curious-robots/robots.txt')
def curious_robots_txt_redirect():
    return redirect(url_for('challenge_sites.robots_txt'))

@challenge_sites_bp.route('/robots.txt')
def robots_txt():
    lines = [
        "User-agent: *",
        "Disallow: /",
        "Disallow: /challenge-site/secret-admin-panel-x7f2/",
        ""
    ]
    content = "\n".join(lines)
    response = make_response(content)
    response.headers['Content-Type'] = 'text/plain; charset=utf-8'
    return response

@challenge_sites_bp.route('/secret-admin-panel-x7f2')
@challenge_sites_bp.route('/secret-admin-panel-x7f2/')
def secret_admin_panel():
    body = """
    <h1>TechCore Restricted Admin Panel</h1>
    <p>Authorized personnel only. Logging is enabled.</p>
    <div class="flag-box">flag{r0b0ts_txt_reveals_secrets}</div>
    """
    return render_template_string(BASE_HTML, title="Secret Admin Panel", body_content=body)

# 3. Strange Text
@challenge_sites_bp.route('/strange-text')
def strange_text():
    body = """
    <h1>Intercepted Base64 Transmission</h1>
    <p>Our intercept nodes caught a ciphered transmission from a TechCore engineer's workstation. It looks like standard encoding.</p>
    <div class="alert" style="font-family: monospace; word-break: break-all; font-size: 1.2rem;">
        ZmxhZ3tiYXNlNjRfaXNfbm90X2VuY3J5cHRpb259
    </div>
    <p>Find a way to decode this text transmission.</p>
    """
    return render_template_string(BASE_HTML, title="Strange Text", body_content=body)

# 4. Hidden Details
@challenge_sites_bp.route('/hidden-details')
def hidden_details():
    body = """
    <h1>Forensics Case File: evidence.jpg</h1>
    <p>This file was recovered from a suspect's laptop. Inspect the metadata layers to find the flag.</p>
    <a href="/static/challenge_assets/evidence.jpg" download class="terminal-btn">Download Evidence Photo</a>
    """
    return render_template_string(BASE_HTML, title="Hidden Details", body_content=body)

# 5. Broken Login
@challenge_sites_bp.route('/broken-login', methods=['GET', 'POST'])
def broken_login():
    error_msg = None
    success_flag = None
    
    if request.method == 'POST':
        username = request.form.get('username', '')
        password = request.form.get('password', '')
        
        # Intentional Vulnerability: SQL Injection via String Interpolation
        query = f"SELECT * FROM users WHERE username='{username}' AND password='{password}'"
        
        try:
            result = query_sqlite(query, one=True)
            if result:
                success_flag = "flag{sql1_byp4ss_login}"
            else:
                error_msg = "Authentication failure: Invalid credentials."
        except Exception as e:
            error_msg = f"SQL Database Error: {str(e)}"
            
    body = f"""
    <h1>TechCore Systems Internal Staff Portal</h1>
    <p>Unauthorized access is strictly prohibited.</p>
    """
    
    if error_msg:
        body += f'<div class="alert alert-error">{error_msg}</div>'
    if success_flag:
        body += f'<div class="alert">Welcome back, Administrator!<br><div class="flag-box">{success_flag}</div></div>'
        
    body += """
    <form method="POST">
        <label>LOG_ID (USERNAME)</label>
        <input type="text" name="username" class="terminal-input" placeholder="admin" required>
        <label>PASS_CODE</label>
        <input type="password" name="password" class="terminal-input" placeholder="••••••••" required>
        <button type="submit" class="terminal-btn">AUTHENTICATE</button>
    </form>
    """
    return render_template_string(BASE_HTML, title="Broken Login", body_content=body)

# 6. Hidden Archive
@challenge_sites_bp.route('/hidden-archive')
def hidden_archive():
    body = """
    <h1>Forensics Case File: combined.jpg</h1>
    <p>We found a file that is suspiciously larger than a normal JPEG image of its scale. Perhaps there is an embedded archive appended to it.</p>
    <a href="/static/challenge_assets/combined.jpg" download class="terminal-btn">Download Evidence Photo</a>
    """
    return render_template_string(BASE_HTML, title="Hidden Archive", body_content=body)

# 7. Suspicious Script
@challenge_sites_bp.route('/suspicious-script')
def suspicious_script():
    body = """
    <h1>Malware Analysis: suspicious.bat</h1>
    <p>We intercepted this batch file. Download it and inspect its operations in a text editor to reconstruct the flag.</p>
    <a href="/static/challenge_assets/suspicious.bat" download class="terminal-btn">Download Suspicious File</a>
    """
    return render_template_string(BASE_HTML, title="Suspicious Script", body_content=body)

# 8. Vulnerable Search
@challenge_sites_bp.route('/vulnerable-search', methods=['GET'])
def vulnerable_search():
    search = request.args.get('search', '')
    results = []
    error_msg = None
    
    if search:
        # Intentional Vulnerability: SQL Injection in search query
        query = f"SELECT id, name, price, secret_notes FROM products WHERE name LIKE '%{search}%'"
        try:
            results = query_sqlite(query)
        except Exception as e:
            error_msg = f"Database Error: {str(e)}"
            
    body = """
    <h1>TechCore Systems Product Inventory</h1>
    <p>Search our inventory of secure systems hardware and appliances.</p>
    <form method="GET">
        <input type="text" name="search" class="terminal-input" placeholder="Enter product name..." value="{{ search }}" required>
        <button type="submit" class="terminal-btn">SEARCH INVENTORY</button>
    </form>
    """
    
    if error_msg:
        body += f'<div class="alert alert-error">{error_msg}</div>'
        
    if search and not error_msg:
        body += "<h3>Search Results:</h3>"
        if results:
            body += "<div class=\"table-wrap\"><table><tr><th>ID</th><th>Name</th><th>Price ($)</th><th>Notes</th></tr>"
            for row in results:
                body += f"<tr><td>{row['id']}</td><td>{row['name']}</td><td>{row['price']}</td><td>{row['secret_notes']}</td></tr>"
            body += "</table></div>"
        else:
            body += "<p>No products matched your search.</p>"
            
    return render_template_string(BASE_HTML, title="Vulnerable Search", body_content=body, search=search)

# 9. Greeting Page
@challenge_sites_bp.route('/greeting')
def greeting():
    name = request.args.get('name', '')
    
    body = """
    <h1>Dynamic Greeting Terminal</h1>
    <p>Enter your investigator handle to initialize the greeting session.</p>
    <form method="GET">
        <input type="text" name="name" class="terminal-input" placeholder="Investigator" required>
        <button type="submit" class="terminal-btn">GENERATE GREETING</button>
    </form>
    """
    
    if name:
        # Check server-side for script tags (simple simulation of XSS detection)
        if "<script" in name.lower():
            body += f"""
            <div class="alert">
                Hello, {name}!<br>
                <div class="flag-box" style="margin-top: 15px;">Script execution detected! flag{{xss_alert_box_escape}}</div>
            </div>
            """
        else:
            # Intentional Vulnerability: Reflected XSS by rendering input safely/unsafely
            body += f"""
            <div class="alert">
                Hello, {name}!
            </div>
            """
            
    return render_template_string(BASE_HTML, title="Greeting Page", body_content=body)

# 10. Upload Trick
@challenge_sites_bp.route('/upload-trick', methods=['GET', 'POST'])
def upload_trick():
    message = None
    is_success = False
    
    if request.method == 'POST':
        if 'file' not in request.files:
            message = "No file parts detected."
        else:
            file = request.files['file']
            if file.filename == '':
                message = "No file selected."
            else:
                # Vulnerable logic: checks extension by splitting only on the last dot
                filename = file.filename
                parts = filename.split('.')
                ext = parts[-1].lower() if len(parts) > 1 else ''
                
                if ext == 'php':
                    message = "Security Violation: PHP scripts are blocked from execution."
                else:
                    is_success = True
                    # Simulate saving, return success flag
                    message = f"File '{secure_filename(filename)}' uploaded successfully.<br><div class='flag-box'>flag{{file_upload_bypass_php}}</div>"
                    
    body = """
    <h1>TechCore Profile Image Upload</h1>
    <p>Upload a new profile photo. Only image formats are allowed (PHP files are strictly forbidden).</p>
    """
    
    if message:
        body += f'<div class="alert {"" if is_success else "alert-error"}">{message}</div>'
        
    body += """
    <form method="POST" enctype="multipart/form-data">
        <input type="file" name="file" class="terminal-input" required>
        <button type="submit" class="terminal-btn">UPLOAD IMAGE</button>
    </form>
    """
    return render_template_string(BASE_HTML, title="Upload Trick", body_content=body)

# 11. Cookie Manipulation
@challenge_sites_bp.route('/cookie-manipulation')
def cookie_manipulation():
    role = request.cookies.get('role')
    
    body = f"""
    <h1>TechCore Access Gateway</h1>
    <p>Verifying identity credentials based on active browser tokens...</p>
    <div class="alert">
        <strong>Detected Role:</strong> {role if role else "None"}
    </div>
    """
    
    if role == 'admin':
        body += """
        <div class="flag-box">
            Access Granted. Welcome Administrator.<br>
            flag{c00kie_m0nster_admin}
        </div>
        """
    else:
        body += """
        <div class="alert alert-error">
            Access Denied. Administrator role is required to display secure flags.
        </div>
        """
        
    response = make_response(render_template_string(BASE_HTML, title="Cookie Manipulation", body_content=body))
    if not role:
        response.set_cookie('role', 'user')
    return response

# 12. Caesar Cipher
@challenge_sites_bp.route('/caesar-cipher')
def caesar_cipher():
    body = """
    <h1>Historical Encryption Memo</h1>
    <p>This message was recovered from an archival storage drive. It seems to utilize one of the oldest shift ciphers known.</p>
    <div class="alert" style="font-family: monospace; font-size: 1.2rem;">
        synt{jhyvhf_fnvq_ebgngr_13}
    </div>
    <p>Find the shift offset to decrypt the flag.</p>
    """
    return render_template_string(BASE_HTML, title="Caesar Cipher", body_content=body)

# 13. Hidden Admin Panel (IDOR)
@challenge_sites_bp.route('/profile')
def profile_site():
    profile_id = request.args.get('id', '')
    
    profiles = {
        "1": {"name": "Admin Supervisor", "email": "supervisor@techcore.local", "bio": "Overwatching core security layouts. Active flag: flag{idor_url_param_bypass}"},
        "2": {"name": "Alice Developer", "email": "alice@techcore.local", "bio": "Junior software developer. Likes baking."},
        "3": {"name": "Bob Networker", "email": "bob@techcore.local", "bio": "Network engineer. Monitors the core router."}
    }
    
    if profile_id in profiles:
        prof = profiles[profile_id]
        body = f"""
        <h1>TechCore User Profile: {prof['name']}</h1>
        <p><strong>Email:</strong> {prof['email']}</p>
        <p><strong>Biography:</strong> {prof['bio']}</p>
        """
    else:
        # Default profile shown (ID 42 / no ID)
        body = """
        <h1>TechCore User Profile: Guest Investigator</h1>
        <p><strong>Email:</strong> investigator_42@cbi.local</p>
        <p><strong>Biography:</strong> Currently investigating system anomalies. Try changing the profile parameters in the URL to view other staff members.</p>
        """
        
    return render_template_string(BASE_HTML, title="User Profile", body_content=body)

# 14. PCAP Analysis
@challenge_sites_bp.route('/pcap-analysis')
def pcap_analysis():
    body = """
    <h1>Traffic Capture Recovery</h1>
    <p>We captured a small packet stream during a potential administrative exfiltration incident. Analyze it in your browser tools or Wireshark.</p>
    <a href="/static/challenge_assets/capture.pcap" download class="terminal-btn">Download Network Capture (.pcap)</a>
    """
    return render_template_string(BASE_HTML, title="PCAP Analysis", body_content=body)

# 15. Reverse Intro
@challenge_sites_bp.route('/reverse-intro')
def reverse_intro():
    body = """
    <h1>Executable Asset Inspection</h1>
    <p>This program file was retrieved from the malware quarantine zone. Extract strings embedded within its byte structure to find the flag.</p>
    <a href="/static/challenge_assets/crackme.exe" download class="terminal-btn">Download Binary File (.exe)</a>
    """
    return render_template_string(BASE_HTML, title="Reverse Intro", body_content=body)
