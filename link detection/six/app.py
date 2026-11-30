import base64
import socket
import ssl
import requests
import whois
from flask import Flask, render_template, request, jsonify
from datetime import datetime
from urllib.parse import urlparse

app = Flask(__name__)

# --- APNI VIRUSTOTAL API KEY YAHAN DALEIN ---
VT_API_KEY = "e3685bb6ac5117c31aeb28f3e155f2c41b6ce68171347e3272feb699afddaa29"

def get_domain(url):
    parsed = urlparse(url)
    domain = parsed.netloc or parsed.path
    return domain.split(':')[0]

def domain_exists(domain):
    try:
        socket.gethostbyname(domain)
        return True
    except socket.gaierror:
        return False

def check_ssl(domain):
    try:
        context = ssl.create_default_context()
        with socket.create_connection((domain, 443), timeout=3) as sock:
            with context.wrap_socket(sock, server_hostname=domain) as ssock:
                return True, "Secure (HTTPS)"
    except:
        return False, "Insecure (No SSL)"

def get_age(domain):
    try:
        w = whois.whois(domain)
        creation = w.creation_date
        if isinstance(creation, list): creation = creation[0]
        if creation:
            return (datetime.now() - creation).days
        return None
    except: return None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/scan', methods=['POST'])
def scan_link():
    raw_url = request.json.get('url', '').strip()
    if not raw_url: return jsonify({"error": "No URL"}), 400

    # 1. URL Cleanup & Unshorten
    if not raw_url.startswith(('http://', 'https://')):
        url = 'http://' + raw_url
    else: url = raw_url

    try:
        res = requests.head(url, allow_redirects=True, timeout=5)
        final_url = res.url
    except: final_url = url

    domain = get_domain(final_url)

    # 2. DNS Check (Does it exist?)
    if not domain_exists(domain):
        return jsonify({"status": "not_found", "msg": "This website does not exist!"})

    # 3. VirusTotal Check
    url_id = base64.urlsafe_b64encode(final_url.encode()).decode().strip("=")
    vt_res = requests.get(f"https://www.virustotal.com/api/v3/urls/{url_id}", 
                          headers={"x-apikey": VT_API_KEY})
    
    vt_stats = {"malicious": 0, "harmless": 0}
    if vt_res.status_code == 200:
        vt_stats = vt_res.json().get('data', {}).get('attributes', {}).get('last_analysis_stats', vt_stats)

    # 4. Other Checks
    ssl_ok, ssl_msg = check_ssl(domain)
    age = get_age(domain)

    # 5. Risk Scoring Logic
    risk_score = 0
    if vt_stats['malicious'] > 0: risk_score = 100
    elif not ssl_ok: risk_score = 60
    elif age and age < 30: risk_score = 50

    return jsonify({
        "status": "success",
        "url": final_url,
        "malicious": vt_stats['malicious'],
        "harmless": vt_stats['harmless'],
        "ssl_ok": ssl_ok,
        "ssl_msg": ssl_msg,
        "age": age if age else "Unknown",
        "risk_score": risk_score
    })

if __name__ == '__main__':
    app.run(debug=True)