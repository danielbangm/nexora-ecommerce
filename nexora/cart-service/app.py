from flask import Flask, jsonify, request
from flask_cors import CORS
import os

app = Flask(__name__)
CORS(app)

@app.get('/health')
def health():
    return jsonify(status='ok')

from threading import Lock

carts = {}
lock = Lock()

@app.get('/api/cart/<int:user_id>')
def get_cart(user_id):
    with lock:
        return jsonify(dict(carts.get(user_id, {})))

@app.post('/api/cart/<int:user_id>')
def add_item(user_id):
    data = request.get_json(silent=True) or {}
    pid = data.get('product_id')
    quantity = data.get('quantity', 1)
    if type(pid) is not int or pid < 1 or type(quantity) is not int or quantity < 1:
        return jsonify(error='Positive integer product_id and quantity required'), 400
    with lock:
        cart = carts.setdefault(user_id, {})
        cart[pid] = cart.get(pid, 0) + quantity
        return jsonify(dict(cart)), 201

@app.delete('/api/cart/<int:user_id>')
def clear_cart(user_id):
    with lock:
        carts.pop(user_id, None)
    return jsonify(status='cleared')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.getenv('PORT', '5003')))
