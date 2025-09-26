from flask import Flask, request, jsonify
from flask_cors import CORS  # <-- import
from dotenv import load_dotenv
from werkzeug.utils import secure_filename
import os
import uuid

from extractor import extract_coordinates_from_image

# Charger .env
dotenv_path = os.path.join(os.path.dirname(__file__), ".env")
load_dotenv(dotenv_path)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

app = Flask(__name__)
CORS(app)  # <-- active CORS pour toutes les origines

app.config['UPLOAD_FOLDER'] = 'uploads'

@app.route('/extract', methods=['POST'])
def extract_api():
    if 'file' not in request.files:
        return jsonify({"error": "No file submitted"}), 400

    file = request.files['file']
    
    file_extension = file.filename.split('.')[-1]
    unique_filename = f"{uuid.uuid4()}.{file_extension}"
    temp_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)

    if not os.path.exists(app.config['UPLOAD_FOLDER']):
        os.makedirs(app.config['UPLOAD_FOLDER'])
        
    try:
        file.save(temp_path)
        result_data = extract_coordinates_from_image(temp_path, GEMINI_API_KEY)
        os.remove(temp_path)

        if "error" in result_data:
            return jsonify(result_data), 500
        else:
            return jsonify(result_data), 200

    except Exception as e:
        if os.path.exists(temp_path):
            os.remove(temp_path)
        return jsonify({"error": f"An unexpected server error occurred: {str(e)}"}), 500

if __name__ == '__main__':
    if not GEMINI_API_KEY:
        print("FATAL ERROR: GEMINI_API_KEY not found. Please check your .env file.")
    else:
        print("Starting Flask server on http://127.0.0.1:5000/extract")
        app.run(debug=True)
