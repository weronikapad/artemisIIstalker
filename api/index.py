from flask import Flask, jsonify
from flask_cors import CORS
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from backend.nasa import fetch_artemis_data

app = Flask(__name__)
CORS(app)

@app.route('/api/artemis')
def get_artemis_data():
    data = fetch_artemis_data()
    if data:
        return jsonify(data)
    return jsonify({"error": "failed"}), 500

@app.route('/api/health')
def health():
    return jsonify({"status": "ok"})