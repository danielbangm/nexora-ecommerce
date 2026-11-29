from flask import Flask, jsonify, request
from flask_cors import CORS
import os

app = Flask(__name__)
CORS(app)

@app.get('/health')
def health():
    return jsonify(status='ok')

import requests
from uuid import uuid4
from decimal import Decimal

PRODUCT_URL = os.getenv('PRODUCT_URL', 'http://localhost:5001')
CART_URL = os.getenv('CART_URL', 'http://localhost:5003')
USER_URL = os.getenv('USER_URL', 'http://localhost:5002')
orders = {}

@app.post('/api/orders')
def create_order():
    data = request.get_json(silent=True) or {}
    uid = data.get('user_id')
    if type(uid) is not int or uid < 1:
        return jsonify(error='Valid user_id required'), 400
    try:
        user = requests.get(f'{USER_URL}/api/users/{uid}', timeout=3)
        if user.status_code == 404:
            return jsonify(error='User not found'), 404
        user.raise_for_status()
        cart = requests.get(f'{CART_URL}/api/cart/{uid}', timeout=3)
        cart.raise_for_status()
        items = cart.json()
        if not items:
            return jsonify(error='Cart is empty'), 400
        total = Decimal('0')
        lines = []
        for pid, qty in items.items():
            response = requests.get(f'{PRODUCT_URL}/api/products/{pid}', timeout=3)
            if response.status_code == 404:
                return jsonify(error='Unknown product in cart'), 400
            response.raise_for_status()
            product = response.json()
            total += Decimal(str(product['price'])) * qty
            lines.append({'product_id': int(pid), 'quantity': qty, 'name': product['name']})
        order = {'id': str(uuid4()), 'user_id': uid, 'items': lines, 'total': str(total.quantize(Decimal('0.01'))), 'status': 'created'}
        cleared = requests.delete(f'{CART_URL}/api/cart/{uid}', timeout=3)
        cleared.raise_for_status()
        orders[order['id']] = order
        return jsonify(order), 201
    except requests.RequestException:
        return jsonify(error='Dependency unavailable'), 503

@app.get('/api/orders/<order_id>')
def get_order(order_id):
    order = orders.get(order_id)
    return (jsonify(order), 200) if order else (jsonify(error='Order not found'), 404)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.getenv('PORT', '5004')))
