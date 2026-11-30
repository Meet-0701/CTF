import os
import hashlib
import requests
import re
from flask import Flask, render_template, request, jsonify
from google_play_scraper import app as get_app_info

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# IMPORTANT: Apni VirusTotal API Key yahan dalein
VT_API_KEY = "e3685bb6ac5117c31aeb28f3e155f2c41b6ce68171347e3272feb699afddaa29"
HEADERS = {"x-apikey": VT_API_KEY}

def get_hash(file_path):
    sha256_hash = hashlib.sha256()
    with open(file_path, "rb") as f:
        for byte_block in iter(lambda: f.read(4096), b""):
            sha256_hash.update(byte_block)
    return sha256_hash.hexdigest()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/scan', methods=['POST'])
def scan_logic():
    # --- CASE 1: FILE UPLOAD ---
    if 'file' in request.files:
        file = request.files['file']
        if file.filename == '': return jsonify({"error": "No file selected"}), 400
        
        file_path = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(file_path)
        file_hash = get_hash(file_path)
        os.remove(file_path) # Security: Scan ke baad delete
        
        vt_url = f"https://www.virustotal.com/api/v3/files/{file_hash}"
        vt_res = requests.get(vt_url, headers=HEADERS)
        
        if vt_res.status_code == 200:
            return jsonify({"type": "file", "report": vt_res.json()})
        else:
            return jsonify({"error": "Ye nayi file hai. Ise VirusTotal par pehle kisi ne scan nahi kiya."}), 404

    # --- CASE 2: URL / PLAY STORE ---
    data = request.json
    user_input = data.get('url', '').strip()
    
    if "play.google.com" in user_input:
        match = re.search(r'id=([a-zA-Z0-9._]+)', user_input)
        if not match: return jsonify({"error": "Invalid Play Store URL"}), 400
        package_id = match.group(1)
        
        try:
            info = get_app_info(package_id)
            vt_url = f"https://www.virustotal.com/api/v3/search?query={package_id}"
            vt_res = requests.get(vt_url, headers=HEADERS).json()
            
            if "data" not in vt_res or len(vt_res["data"]) == 0:
                return jsonify({"type": "playstore", "info": info, "error": "Database mein record nahi mila."})
            
            return jsonify({"type": "playstore", "info": info, "report": vt_res["data"][0]})
        except:
            return jsonify({"error": "App details not found"}), 404

    return jsonify({"error": "Invalid Input"}), 400

if __name__ == '__main__':
    app.run(debug=True)