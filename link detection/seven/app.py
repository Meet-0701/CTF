import base64
import socket
import ssl
import requests
import whois
from flask import Flask, render_template, request, jsonify
from datetime import datetime
from urllib.parse import urlparse

app = Flask(__name__)

# --- API KEY ---
VT_API_KEY = "e3685bb6ac5117c31aeb28f3e155f2c41b6ce68171347e3272feb699afddaa29"
def get_domain(url):
    parsed = urlparse(url)
    domain = parsed.netloc or parsed.path
    return domain.split(':')[0]

def domain_exists(domain):
    try:
        socket.gethostbyname(domain)
        return True
    except: return False

def check_ssl(domain):
    try:
        context = ssl.create_default_context()
        with socket.create_connection((domain, 443), timeout=3) as sock:
            with context.wrap_socket(sock, server_hostname=domain) as ssock:
                return True, "Secure (HTTPS)"
    except: return False, "Insecure (No SSL)"

def get_age(domain):
    try:
        w = whois.whois(domain)
        creation = w.creation_date
        if isinstance(creation, list): creation = creation[0]
        return (datetime.now() - creation).days if creation else None
    except: return None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/scan', methods=['POST'])
def scan_link():
    raw_url = request.json.get('url', '').strip()
    if not raw_url: return jsonify({"error": "No URL"}), 400

    if not raw_url.startswith(('http://', 'https://')):
        url = 'http://' + raw_url
    else: url = raw_url

    # Check Redirection
    try:
        res = requests.head(url, allow_redirects=True, timeout=5)
        final_url = res.url
        is_redirected = url.rstrip('/') != final_url.rstrip('/')
    except: 
        final_url = url
        is_redirected = False

    domain = get_domain(final_url)

    if not domain_exists(domain):
        return jsonify({"status": "not_found"})

    # VirusTotal
    url_id = base64.urlsafe_b64encode(final_url.encode()).decode().strip("=")
    vt_res = requests.get(f"https://www.virustotal.com/api/v3/urls/{url_id}", headers={"x-apikey": VT_API_KEY})
    vt_stats = vt_res.json().get('data', {}).get('attributes', {}).get('last_analysis_stats', {"malicious": 0})

    ssl_ok, ssl_msg = check_ssl(domain)
    age = get_age(domain)

    # Logic
    risk_score = 0
    if vt_stats.get('malicious', 0) > 0: risk_score = 100
    elif not ssl_ok: risk_score = 60
    elif age and age < 30: risk_score = 50

    return jsonify({
        "status": "success",
        "url": final_url,
        "is_redirected": is_redirected,
        "malicious": vt_stats.get('malicious', 0),
        "ssl_ok": ssl_ok,
        "ssl_msg": ssl_msg,
        "age": age if age else "Unknown",
        "risk_score": risk_score
    })

if __name__ == '__main__':
    app.run(debug=True)