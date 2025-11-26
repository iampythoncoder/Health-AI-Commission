# HealthifyAI — Food Photo Analyzer (Node.js + Python)

**What this is**
- A small hybrid app: a Node.js frontend/server that accepts image uploads and forwards them to a Python (Flask) backend for analysis.
- The Python backend can use **Google Vision API** (if you provide an API key) OR run a lightweight image classifier using TensorFlow's MobileNet to guess food items and provide rough calorie estimates (VERY rough — for demo only).

**What's included**
- `node_server/` — Express app + static frontend (`index.html`) with upload form.
- `python_backend/` — Flask app that accepts uploads, analyzes images, and returns JSON results.
- `example_images/` — placeholder folder for sample images.
- `HealthifyAI.zip` — this archive (created for you).

**Quick start (Linux / macOS)**
1. Install Python dependencies:
   ```bash
   cd python_backend
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```
2. Start Python backend (default port 5000):
   ```bash
   export FLASK_APP=app.py
   export FLASK_ENV=development
   # Optional: set GOOGLE_APPLICATION_CREDENTIALS or GOOGLE_VISION_API_KEY to enable Vision API path
   flask run --host=0.0.0.0 --port=5000
   ```
3. Install Node server dependencies and start (port 3000):
   ```bash
   cd ../node_server
   npm install
   node server.js
   ```
4. Open `http://localhost:3000` and upload an image.

**Notes**
- If you want the Google Vision API to be used: set the environment variable `GOOGLE_VISION_API_KEY` (or configure `GOOGLE_APPLICATION_CREDENTIALS` with a service account JSON and uncomment usage in `app.py`).
- The included TensorFlow path uses Keras MobileNetV2 and `decode_predictions` (ImageNet labels). It's a demo — food detection accuracy will vary.

**Files of interest**
- `python_backend/app.py` — main analyzer
- `node_server/server.js` — frontend + forwarder
- `node_server/public/index.html` — simple UI

Have fun — tell me if you want a GitHub-ready README badge, CI, or a demo video GIF added.
