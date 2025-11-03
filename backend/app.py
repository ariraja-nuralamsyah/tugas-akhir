from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from config import Config

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)

# Initialize extensions
CORS(app, origins=Config.CORS_ORIGINS)
jwt = JWTManager(app)

# Validate configuration
try:
    Config.validate()
    print("✓ Configuration validated successfully")
except ValueError as e:
    print(f"✗ Configuration error: {e}")

# Health check endpoint
@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'ok',
        'message': 'UMKM Finance API is running',
        'version': '1.0.0',
        'environment': Config.FLASK_ENV
    }), 200

# Test MongoDB connection endpoint
@app.route('/api/test/mongodb', methods=['GET'])
def test_mongodb():
    """Test MongoDB connection"""
    try:
        from utils.db import get_db
        db = get_db()
        # Ping the database
        db.command('ping')
        return jsonify({
            'status': 'ok',
            'message': 'MongoDB connection successful',
            'database': Config.MONGODB_DB_NAME
        }), 200
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'MongoDB connection failed: {str(e)}'
        }), 500

# Test Solr connection endpoint
@app.route('/api/test/solr', methods=['GET'])
def test_solr():
    """Test Solr connection"""
    try:
        from utils.solr_client import get_solr_client
        solr = get_solr_client()
        # Ping Solr
        results = solr.search('*:*', rows=0)
        return jsonify({
            'status': 'ok',
            'message': 'Solr connection successful',
            'core': Config.SOLR_CORE,
            'num_docs': results.hits
        }), 200
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Solr connection failed: {str(e)}'
        }), 500

# Test Gemini API endpoint
@app.route('/api/test/gemini', methods=['GET'])
def test_gemini():
    """Test Gemini API connection"""
    try:
        from utils.gemini_client import test_gemini_connection
        result = test_gemini_connection()
        return jsonify({
            'status': 'ok',
            'message': 'Gemini API connection successful',
            'response': result
        }), 200
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Gemini API connection failed: {str(e)}'
        }), 500

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'status': 'error',
        'message': 'Endpoint not found'
    }), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        'status': 'error',
        'message': 'Internal server error'
    }), 500

if __name__ == '__main__':
    print("=" * 50)
    print("UMKM Financial Companion API")
    print("=" * 50)
    print(f"Environment: {Config.FLASK_ENV}")
    print(f"MongoDB: {Config.MONGODB_URI}")
    print(f"Solr: {Config.SOLR_URL}/{Config.SOLR_CORE}")
    print(f"CORS Origins: {Config.CORS_ORIGINS}")
    print("=" * 50)
    print("Starting server on http://localhost:5000")
    print("=" * 50)
    
    app.run(debug=True, port=5000, host='0.0.0.0')
