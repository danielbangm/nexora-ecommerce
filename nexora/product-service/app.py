from flask import Flask, jsonify, request
from flask_cors import CORS
import os

app = Flask(__name__)
CORS(app)

@app.get('/health')
def health():
    return jsonify(status='ok')

PRODUCTS = [
    {'id': 1, 'name': 'Studio Headphones', 'price': 79.99, 'icon': '🎧'},
    {'id': 2, 'name': 'Mechanical Keyboard', 'price': 89.99, 'icon': '⌨️'},
    {'id': 3, 'name': 'Smart Watch', 'price': 129.99, 'icon': '⌚'},
    {'id': 4, 'name': 'Travel Backpack', 'price': 49.99, 'icon': '🎒'},
]

@app.get('/api/products')
def products():
    return jsonify(PRODUCTS)

@app.get('/api/products/<int:product_id>')
def product(product_id):
    item = next((p for p in PRODUCTS if p['id'] == product_id), None)
    return (jsonify(item), 200) if item else (jsonify(error='Product not found'), 404)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.getenv('PORT', '5001')))
