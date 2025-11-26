# Flask backend for HealthifyAI
# Accepts image uploads at /analyze and returns JSON analysis.
import os
import io
from PIL import Image
from flask import Flask, request, jsonify
from model_utils import analyze_image

app = Flask(__name__)

@app.route('/analyze', methods=['POST'])
def analyze():
    if 'photo' not in request.files:
        return jsonify({'error': 'no file part'}), 400
    file = request.files['photo']
    if file.filename == '':
        return jsonify({'error': 'no selected file'}), 400
    try:
        img_bytes = file.read()
        img = Image.open(io.BytesIO(img_bytes)).convert('RGB')
        result = analyze_image(img, use_vision_api=os.getenv('GOOGLE_VISION_API_KEY') is not None)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': 'processing failed', 'details': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.getenv('PORT', '5000')))
