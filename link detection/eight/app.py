import base64
import socket
import ssl
import requests
import whois
import os
from flask import Flask, render_template, request, jsonify, url_for
from datetime import datetime
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright

app = Flask(__name__)

# --- CONFIG ---
VT_API_KEY =  "e3685bb6ac5117c31aeb28f3e155f2c41b6ce68171347e3272feb699afddaa29"
SCREENSHOT_DIR = os.path.join('static', 'screenshots')
if not os.path.exists(SCREENSHOT_DIR):
    os.makedirs(SCREENSHOT_DIR)

def take_screenshot(url):
    """Headless browser se website ki photo kheenchna"""
    try:
        filename = f"snap_{int(datetime.now().timestamp())}.png"
        path = os.path.join(SCREENSHOT_DIR, filename)
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            # 10 second ka timeout taaki heavy sites hang na karein
            page.goto(url, timeout=10000)
            page.screenshot(path=path)
            browser.close()
        return filename
    except Exception as e:
        print(f"Screenshot Error: {e}")
        return None

# ... (Purane functions: get_domain, check_security_headers, analyze_risk wahi rahenge) ...
def get_domain(url):
    try:
        parsed = urlparse(url)
        domain = parsed.netloc or parsed.path
        return domain.split(':')[0]
    except: return ""

def check_security_headers(url):
    try:
        res = requests.get(url, stream=True, timeout=5, allow_redirects=True)
        content_type = res.headers.get('Content-Type', 'unknown')
        content_length = res.headers.get('Content-Length', 'unknown')
        size_mb = round(int(content_length) / (1024 * 1024), 2) if content_length != 'unknown' else "Unknown"
        return content_type, size_mb, res.url
    except: return "error", "error", url

def analyze_risk(vt_malicious, ssl_ok, age, content_type, url):
    score = 0
    if vt_malicious > 0: score += 100
    if not ssl_ok: score += 40
    if age and age < 30: score += 50
    if any(dt in content_type for dt in ['application/x-msdownload', 'application/zip']): score += 60
    return score

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/scan', methods=['POST'])
def scan_link():
    raw_url = request.json.get('url', '').strip()
    if not raw_url.startswith(('http://', 'https://')): url = 'http://' + raw_url
    else: url = raw_url

    # 1. Capture Visual Evidence (Screenshot)
    screenshot_file = take_screenshot(url)
    
    # 2. Deep Intelligence Scan
    c_type, c_size, final_url = check_security_headers(url)
    if c_type == "error": return jsonify({"status": "not_found"})

    domain = get_domain(final_url)
    
    # VirusTotal
    url_id = base64.urlsafe_b64encode(final_url.encode()).decode().strip("=")
    vt_res = requests.get(f"https://www.virustotal.com/api/v3/urls/{url_id}", headers={"x-apikey": VT_API_KEY})
    vt_stats = vt_res.json().get('data', {}).get('attributes', {}).get('last_analysis_stats', {"malicious": 0})

    # SSL & Age
    ssl_ok = False
    try:
        with socket.create_connection((domain, 443), timeout=3) as sock:
            ssl_ok = True
    except: ssl_ok = False
    
    try:
        w = whois.whois(domain)
        creation = w.creation_date
        if isinstance(creation, list): creation = creation[0]
        age = (datetime.now() - creation).days if creation else None
    except: age = None

    risk_score = analyze_risk(vt_stats.get('malicious', 0), ssl_ok, age, c_type, final_url)

    return jsonify({
        "status": "success",
        "screenshot": url_for('static', filename=f'screenshots/{screenshot_file}') if screenshot_file else None,
        "risk_score": risk_score,
        "file_type": c_type,
        "file_size": c_size,
        "ssl_ok": ssl_ok,
        "age": age if age else "New"
    })

if __name__ == '__main__':
    app.run(debug=True)