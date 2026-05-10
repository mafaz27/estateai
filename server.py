from flask import Flask, send_from_directory, request, jsonify
from flask_cors import CORS
import sqlite3
import os
import joblib
import pandas as pd

PORT = int(os.environ.get("PORT", 8080))

app = Flask(__name__, static_folder='frontend', static_url_path='')
CORS(app) # Enable CORS for all domains so Netlify can communicate with it

def get_db_connection():
    conn = sqlite3.connect('estateai.db')
    conn.row_factory = sqlite3.Row
    return conn

# Load ML Models
try:
    model = joblib.load("rf_model.joblib")
    model_features = joblib.load("model_columnn.joblib")
    ml_locations = [col.replace("location_", "") for col in model_features if col.startswith("location_")]
except Exception as e:
    print(f"Warning: ML models could not be loaded. Prediction API will not work. Error: {e}")
    model = None
    model_features = []
    ml_locations = []

# Serve frontend files
@app.route('/')
def index():
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    if os.path.exists(os.path.join(app.static_folder, path)):
        return send_from_directory(app.static_folder, path)
    return "Not Found", 404

# API Endpoint for properties
@app.route('/api/properties')
def get_properties():
    conn = get_db_connection()
    
    # Get query params
    category = request.args.get('category')
    listing_type = request.args.get('listing_type')
    location = request.args.get('location')
    price_min = request.args.get('price_min', type=int)
    price_max = request.args.get('price_max', type=int)
    prop_type = request.args.get('type')
    sort_by = request.args.get('sort', 'recommended')
    page = request.args.get('page', 1, type=int)
    limit = 6
    offset = (page - 1) * limit

    # Build query
    query = "SELECT * FROM properties WHERE 1=1"
    params = []

    if category and category != 'all':
        query += " AND category = ?"
        params.append(category)
    if listing_type:
        query += " AND listing_type = ?"
        params.append(listing_type)
    if location and location != 'All Locations':
        query += " AND location = ?"
        params.append(location)
    if price_min:
        query += " AND price >= ?"
        params.append(price_min)
    if price_max:
        query += " AND price <= ?"
        params.append(price_max)
    if prop_type and prop_type != 'All Types':
        query += " AND type = ?"
        params.append(prop_type)

    # Sorting
    if sort_by == 'price_low':
        query += " ORDER BY price ASC"
    elif sort_by == 'price_high':
        query += " ORDER BY price DESC"
    else:
        query += " ORDER BY id DESC" # Recommended / Newest

    # Get total count before pagination
    count_query = query.replace("SELECT *", "SELECT COUNT(*)")
    total_count = conn.execute(count_query, params).fetchone()[0]

    # Add pagination
    query += " LIMIT ? OFFSET ?"
    params.extend([limit, offset])

    properties = conn.execute(query, params).fetchall()
    conn.close()

    # Convert to dict
    results = [dict(ix) for ix in properties]
    
    return jsonify({
        'data': results,
        'total': total_count,
        'page': page,
        'limit': limit,
        'total_pages': (total_count + limit - 1) // limit
    })

# API Endpoint for Locations
@app.route('/api/locations')
def get_locations():
    return jsonify(sorted(ml_locations))

# API Endpoint for Price Prediction
@app.route('/api/predict', methods=['POST'])
def predict_price():
    if not model:
        return jsonify({'error': 'ML model not available'}), 503
        
    try:
        data = request.json
        location = data.get('location')
        sqft = float(data.get('sqft'))
        bath = int(data.get('bath'))
        bhk = int(data.get('bhk'))
        
        # Prepare input
        input_dict = {col: 0 for col in model_features}
        input_dict['total_sqft'] = sqft
        input_dict['bath'] = bath
        input_dict['bhk'] = bhk
        
        loc_col = f"location_{location}"
        if loc_col in input_dict:
            input_dict[loc_col] = 1
            
        input_df = pd.DataFrame([input_dict])
        prediction = model.predict(input_df)
        price = float(f"{prediction[0]:.2f}")
        
        # Price is in Lakhs, return both lakhs and absolute format
        return jsonify({
            'estimated_price_lakhs': price,
            'estimated_price_inr': price * 100000
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 400

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=PORT, debug=False)
