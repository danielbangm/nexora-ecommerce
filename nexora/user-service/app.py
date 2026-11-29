from flask import Flask, jsonify, request
from flask_cors import CORS
import os

app = Flask(__name__)
CORS(app)

@app.get('/health')
def health():
    return jsonify(status='ok')

@app.get('/api/users/<int:user_id>')
def user(user_id):
    if user_id != 1:
        return jsonify(error='User not found'), 404
    return jsonify(id=1, name='Demo Customer')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.getenv('PORT', '5002')))
