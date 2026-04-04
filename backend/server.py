from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
import os
import sys

backend_dir = os.path.dirname(os.path.abspath(__file__))


sys.path.insert(0, backend_dir)

try:
    from backend.artemis import fetch_artemis_data
    print("Imported fetch_artemis_data from nasa.py")
except ImportError as e:
    print(f"Failed to import from nasa.py: {e}")
    sys.exit(1)


frontend_dir = os.path.abspath(os.path.join(backend_dir, '..', 'frontend'))
print(f"Static folder path: {frontend_dir}")


app = Flask(__name__,
            static_folder=frontend_dir,
            static_url_path='')
CORS(app)


@app.route('/')
def serve_frontend():
    try:
        return send_from_directory(app.static_folder, 'index.html')
    except FileNotFoundError:
        return "<h1>Frontend not found</h1><p>Create frontend/index.html</p>", 404

@app.route('/<path:path>')
def serve_static(path):
    return send_from_directory(app.static_folder, path)

@app.route('/api/artemis')
def get_artemis_data():
    print(" /api/artemis endpoint called!")
    try:
        data = fetch_artemis_data()
        if data:
            return jsonify(data)
        else:
            return jsonify({"error": "Failed to fetch Artemis data"}), 500
    except Exception as e:
        print(f"API error: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/health')
def health_check():
    return jsonify({"status": "ok", "message": "running"})


print("\n Registered routes:")
for rule in app.url_map.iter_rules():
    print(f"   {rule.rule}")
print()

if __name__ == '__main__':
    print("API endpoint: http://localhost:5000/api/artemis")
    print("Frontend: http://localhost:5000")
    print("Press Ctrl+C to stop\n")
    
    app.run(host='0.0.0.0', port=5000, debug=True)