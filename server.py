from flask import Flask, send_from_directory, request, jsonify
import sqlite3
import os

PORT = int(os.environ.get("PORT", 8080))

app = Flask(__name__, static_folder='frontend', static_url_path='')

def get_db_connection():
    conn = sqlite3.connect('estateai.db')
    conn.row_factory = sqlite3.Row
    return conn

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

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=PORT, debug=False)
