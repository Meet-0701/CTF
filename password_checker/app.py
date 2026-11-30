from flask import Flask, render_template, request, jsonify
from zxcvbn import zxcvbn

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.json
    password = data.get("password", "")
    
    # Industry standard analysis
    results = zxcvbn(password)
    
    # Score 0 to 4 ko 0 to 100 mein convert karenge
    score_map = {0: 10, 1: 25, 2: 50, 3: 75, 4: 100}
    
    response = {
        "score": score_map[results['score']],
        "feedback": results['feedback']['warning'] or "Good password!",
        "suggestions": results['feedback']['suggestions'],
        "crack_time": results['crack_times_display']['offline_fast_hashing_1e10_per_second']
    }
    return jsonify(response)

if __name__ == "__main__":
    app.run(debug=True)