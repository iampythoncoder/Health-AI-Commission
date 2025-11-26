# Utilities: either call Google Vision API (if key provided) or run a lightweight MobileNet classifier.
import os, io, base64
from PIL import Image
import numpy as np

def analyze_image(pil_image, use_vision_api=False):
    '''
    Returns a dict: {
      'predictions': [ {'label':..., 'score':...}, ... ],
      'ingredients': [...],
      'calorie_estimate_kcal': int,
      'debug': {...}
    }
    '''
    if use_vision_api:
        return call_google_vision(pil_image)
    else:
        return classify_with_mobilenet(pil_image)

def call_google_vision(pil_image):
    # This function uses the REST Vision API (requires GOOGLE_VISION_API_KEY env var).
    # It's provided for completeness; you'll need to supply the API key in env var GOOGLE_VISION_API_KEY.
    import os, json, requests, base64
    key = os.getenv('GOOGLE_VISION_API_KEY')
    if not key:
        raise RuntimeError('GOOGLE_VISION_API_KEY not set')
    buffered = io.BytesIO()
    pil_image.save(buffered, format='JPEG')
    img_b64 = base64.b64encode(buffered.getvalue()).decode('utf-8')
    body = {
        'requests': [{
            'image': {'content': img_b64},
            'features': [{'type': 'LABEL_DETECTION', 'maxResults': 10},
                         {'type': 'WEB_DETECTION', 'maxResults': 5}]
        }]
    }
    url = f'https://vision.googleapis.com/v1/images:annotate?key={key}'
    resp = requests.post(url, json=body, timeout=20)
    data = resp.json()
    labels = []
    try:
        annotations = data['responses'][0].get('labelAnnotations', [])
        for a in annotations:
            labels.append({'label': a['description'], 'score': a.get('score', 0)})
    except Exception:
        pass
    ingredients = [l['label'] for l in labels][:5]
    calories = rough_calorie_estimate(ingredients)
    return {'predictions': labels, 'ingredients': ingredients, 'calorie_estimate_kcal': calories, 'source': 'google_vision'}

def classify_with_mobilenet(pil_image):
    # Lazy-load heavy imports only when used
    from tensorflow.keras.applications.mobilenet_v2 import MobileNetV2, preprocess_input, decode_predictions
    from tensorflow.keras.preprocessing import image as kimage
    import numpy as np
    model = MobileNetV2(weights='imagenet')
    # Resize to 224x224 and run prediction
    img = pil_image.resize((224,224))
    x = kimage.img_to_array(img)
    x = np.expand_dims(x, axis=0)
    x = preprocess_input(x)
    preds = model.predict(x)
    decoded = decode_predictions(preds, top=5)[0]
    predictions = [{'label': d[1], 'score': float(d[2])} for d in decoded]
    # heuristically extract "food-like" labels as ingredients
    ingredients = [p['label'] for p in predictions if p['label'].lower() in common_food_terms()]
    if not ingredients:
        # fallback to top labels
        ingredients = [p['label'] for p in predictions][:3]
    calories = rough_calorie_estimate(ingredients)
    return {'predictions': predictions, 'ingredients': ingredients, 'calorie_estimate_kcal': calories, 'source': 'mobilenet_imagenet'}

def rough_calorie_estimate(ingredients):
    # VERY rough estimates per common-food item (demo only)
    lookup = {
        'pizza': 285, 'cheeseburger': 300, 'burger': 300, 'banana': 105,
        'apple': 95, 'sandwich': 250, 'hotdog': 150, 'sushi': 50, 'salad': 80,
        'ice_cream': 207, 'spaghetti': 220, 'burrito': 300
    }
    total = 0
    for ing in ingredients:
        key = ing.lower().replace(' ', '_')
        total += lookup.get(key, 120)  # default per-item guess
    return int(total or 120)

def common_food_terms():
    return set([
        'pizza','cheeseburger','burger','banana','apple','sandwich','hotdog','sushi',
        'salad','ice_cream','spaghetti','burrito','coffee','tea','eggs','omelette','steak'
    ])
