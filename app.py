import os
import pickle
import pandas as pd
from flask import Flask, request, jsonify, render_template_string
from features import extract_features

app = Flask(__name__)

# Train model if it doesn't exist
if not os.path.exists("model.pkl"):
    print("Model not found, training now...")
    import subprocess
    subprocess.run(["python", "build.py"])

print("Loading model...")
with open("model.pkl", "rb") as f:
    model = pickle.load(f)
print("Model loaded!")

# ── HTML Page ─────────────────────────────────────────────
HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Phishing URL Detector</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }

        body {
            font-family: 'Segoe UI', sans-serif;
            background: #0f172a;
            color: #e2e8f0;
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
        }

        .container {
            background: #1e293b;
            padding: 40px;
            border-radius: 16px;
            width: 620px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.5);
        }

        h1 {
            font-size: 26px;
            margin-bottom: 8px;
            color: #f1f5f9;
        }

        .subtitle {
            color: #94a3b8;
            font-size: 14px;
            margin-bottom: 30px;
        }

        input {
            width: 100%;
            padding: 14px 16px;
            border-radius: 10px;
            border: 2px solid #334155;
            background: #0f172a;
            color: #e2e8f0;
            font-size: 15px;
            outline: none;
            transition: border 0.2s;
        }

        input:focus { border-color: #6366f1; }

        button {
            width: 100%;
            margin-top: 12px;
            padding: 14px;
            background: #6366f1;
            color: white;
            border: none;
            border-radius: 10px;
            font-size: 16px;
            font-weight: 600;
            cursor: pointer;
            transition: background 0.2s;
        }

        button:hover { background: #4f46e5; }
        button:disabled { background: #334155; cursor: not-allowed; }

        .result {
            margin-top: 24px;
            padding: 20px;
            border-radius: 12px;
            display: none;
        }

        .result.phishing {
            background: #450a0a;
            border: 1px solid #dc2626;
        }

        .result.legitimate {
            background: #052e16;
            border: 1px solid #16a34a;
        }

        .result-icon { font-size: 36px; margin-bottom: 8px; }

        .result-label {
            font-size: 22px;
            font-weight: 700;
            margin-bottom: 4px;
        }

        .phishing .result-label { color: #f87171; }
        .legitimate .result-label { color: #4ade80; }

        .result-confidence {
            font-size: 14px;
            color: #94a3b8;
            margin-bottom: 16px;
        }

        .progress-bar {
            height: 8px;
            border-radius: 4px;
            background: #1e293b;
            overflow: hidden;
            margin-bottom: 16px;
        }

        .progress-fill {
            height: 100%;
            border-radius: 4px;
            transition: width 0.6s ease;
        }

        .phishing .progress-fill { background: #dc2626; }
        .legitimate .progress-fill { background: #16a34a; }

        .features-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 8px;
            margin-top: 12px;
        }

        .feature-item {
            background: #0f172a;
            padding: 8px 12px;
            border-radius: 8px;
            font-size: 12px;
            color: #94a3b8;
        }

        .feature-item span {
            color: #e2e8f0;
            font-weight: 600;
        }

        .loading {
            text-align: center;
            padding: 20px;
            color: #94a3b8;
            display: none;
        }

        .history {
            margin-top: 24px;
        }

        .history h3 {
            font-size: 14px;
            color: #64748b;
            margin-bottom: 10px;
        }

        .history-item {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 10px 14px;
            background: #0f172a;
            border-radius: 8px;
            margin-bottom: 6px;
            font-size: 13px;
        }

        .badge {
            padding: 3px 10px;
            border-radius: 20px;
            font-size: 11px;
            font-weight: 700;
        }

        .badge.bad  { background: #450a0a; color: #f87171; }
        .badge.good { background: #052e16; color: #4ade80; }
    </style>
</head>
<body>
<div class="container">
    <h1>🛡️ Phishing URL Detector</h1>
    <p class="subtitle">Paste any URL below to check if it's safe or malicious</p>

    <input type="text" id="urlInput"
           placeholder="https://example.com/login"
           onkeypress="if(event.key==='Enter') checkURL()"/>
    <button id="checkBtn" onclick="checkURL()">🔍 Analyze URL</button>

    <div class="loading" id="loading">⏳ Analyzing URL...</div>

    <div class="result" id="result">
        <div class="result-icon" id="resultIcon"></div>
        <div class="result-label" id="resultLabel"></div>
        <div class="result-confidence" id="resultConfidence"></div>
        <div class="progress-bar">
            <div class="progress-fill" id="progressFill" style="width:0%"></div>
        </div>
        <div class="features-grid" id="featuresGrid"></div>
    </div>

    <div class="history" id="historySection" style="display:none">
        <h3>📋 Recent Checks</h3>
        <div id="historyList"></div>
    </div>
</div>

<script>
    const history = [];

    async function checkURL() {
        const url = document.getElementById('urlInput').value.trim();
        if (!url) { alert('Please enter a URL!'); return; }

        // Show loading
        document.getElementById('loading').style.display = 'block';
        document.getElementById('result').style.display = 'none';
        document.getElementById('checkBtn').disabled = true;

        try {
            const res = await fetch('/predict', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ url })
            });

            const data = await res.json();

            // Hide loading
            document.getElementById('loading').style.display = 'none';
            document.getElementById('checkBtn').disabled = false;

            // Show result
            const resultDiv = document.getElementById('result');
            const isPhishing = data.prediction === 'PHISHING';

            resultDiv.className = 'result ' + (isPhishing ? 'phishing' : 'legitimate');
            resultDiv.style.display = 'block';

            document.getElementById('resultIcon').textContent =
                isPhishing ? '🚨' : '✅';
            document.getElementById('resultLabel').textContent =
                isPhishing ? 'PHISHING DETECTED' : 'LEGITIMATE URL';
            document.getElementById('resultConfidence').textContent =
                `Confidence: ${data.confidence}`;

            const pct = parseFloat(data.confidence);
            document.getElementById('progressFill').style.width = pct + '%';

            // Show key features
            const grid = document.getElementById('featuresGrid');
            grid.innerHTML = '';
            for (const [key, val] of Object.entries(data.features)) {
                grid.innerHTML += `
                    <div class="feature-item">
                        ${key.replace(/_/g,' ')}:
                        <span>${val}</span>
                    </div>`;
            }

            // Add to history
            history.unshift({ url, prediction: data.prediction,
                               confidence: data.confidence });
            if (history.length > 5) history.pop();
            updateHistory();

        } catch (err) {
            document.getElementById('loading').style.display = 'none';
            document.getElementById('checkBtn').disabled = false;
            alert('Error: ' + err.message);
        }
    }

    function updateHistory() {
        const section = document.getElementById('historySection');
        const list = document.getElementById('historyList');
        section.style.display = 'block';
        list.innerHTML = history.map(h => `
            <div class="history-item">
                <span style="color:#94a3b8;max-width:400px;
                             overflow:hidden;text-overflow:ellipsis;
                             white-space:nowrap">${h.url}</span>
                <span class="badge ${h.prediction==='PHISHING'?'bad':'good'}">
                    ${h.prediction}
                </span>
            </div>
        `).join('');
    }
</script>
</body>
</html>
"""

# ── Routes ────────────────────────────────────────────────
@app.route('/')
def home():
    return render_template_string(HTML)


@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.json
        url = data.get('url', '').strip()

        if not url:
            return jsonify({'error': 'No URL provided'}), 400

        # Add http:// if missing
        if not url.startswith(('http://', 'https://')):
            url = 'http://' + url

        # Extract features
        features = extract_features(url)
        df = pd.DataFrame([features])

        # Predict
        prediction = model.predict(df)[0]
        confidence = model.predict_proba(df)[0][prediction]

        # Key features to show in UI
        key_features = {
            'URL Length'       : features['url_length'],
            'Has HTTPS'        : '✅ Yes' if features['has_https'] else '❌ No',
            'Has IP Address'   : '⚠️ Yes' if features['has_ip'] else '✅ No',
            'Suspicious Words' : features['suspicious_words'],
            'Num Hyphens'      : features['num_hyphens'],
            'Num Subdomains'   : features['num_subdomains'],
            'Is Shortened'     : '⚠️ Yes' if features['is_shortened'] else '✅ No',
            'Has @ Symbol'     : '⚠️ Yes' if features['has_at_symbol'] else '✅ No',
        }

        return jsonify({
            'url'        : url,
            'prediction' : 'PHISHING' if prediction == 1 else 'LEGITIMATE',
            'confidence' : f"{confidence * 100:.1f}%",
            'features'   : key_features
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ── Run the App ───────────────────────────────────────────
if __name__ == '__main__':
    print("\n🛡️  Phishing URL Detector is running!")
    print("👉  Open your browser and go to: http://127.0.0.1:5000\n")
    app.run(debug=True)