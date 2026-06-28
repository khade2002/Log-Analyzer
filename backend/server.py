from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

app = Flask(__name__, static_folder='../frontend', static_url_path='')
CORS(app)

# Configuration
UPLOAD_FOLDER = '/tmp/uploads'
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
ALLOWED_EXTENSIONS = {'txt', 'log'}

ERROR_PATTERNS = ['EXCEPTION', 'CRITICAL', 'WARNING', 'ERROR', 'FAIL']

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def parse_log_file(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            lines = f.readlines()

        total_lines = len(lines)
        errors = []
        warnings = []

        for line_num, line in enumerate(lines, start=1):
            line_upper = line.upper()

            for pattern in ERROR_PATTERNS:
                if pattern in line_upper:
                    entry = {
                        'line_number': line_num,
                        'content': line.strip(),
                        'type': pattern
                    }

                    if pattern in ['ERROR', 'FAIL', 'CRITICAL', 'EXCEPTION']:
                        errors.append(entry)
                    elif pattern == 'WARNING':
                        warnings.append(entry)

                    break

        return {
            'total_lines': total_lines,
            'error_count': len(errors),
            'warning_count': len(warnings),
            'errors': errors,
            'warnings': warnings
        }

    except Exception as e:
        raise Exception(f"Error parsing log file: {str(e)}")


def simple_ai_analysis(errors, warnings):
    if not errors and not warnings:
        return None

    summary = f"Found {len(errors)} errors and {len(warnings)} warnings in logs."

    root_causes = []
    fixes = []

    if errors:
        root_causes.append("Application or service failures detected")
        fixes.append("Check application logs and restart services")

    if warnings:
        root_causes.append("Potential resource or configuration issues")
        fixes.append("Review warnings and monitor system health")

    return {
        "summary": summary,
        "root_causes": root_causes[:3],
        "suggested_fixes": fixes[:3]
    }


# 🔥 SERVE FRONTEND
@app.route('/')
def serve_frontend():
    return send_from_directory(app.static_folder, 'index.html')


# 🔥 API ROUTES
@app.route('/api/upload', methods=['POST'])
def upload_file():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400

        file = request.files['file']

        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400

        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type'}), 400

        filename = secure_filename(file.filename)
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)

        result = parse_log_file(file_path)
        os.remove(file_path)

        ai_analysis = simple_ai_analysis(result['errors'], result['warnings'])

        return jsonify({
            'success': True,
            'filename': filename,
            'data': result,
            'ai_analysis': ai_analysis
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/', methods=['GET'])
def health():
    return jsonify({
        'message': 'API running',
        'status': 'ok'
    })


@app.errorhandler(413)
def file_too_large(e):
    return jsonify({'error': 'File too large (max 10MB)'}), 413


# 🔥 RUN APP
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
