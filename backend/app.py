import os
from flask import Flask, request, jsonify, make_response
from flask_cors import CORS
from dotenv import load_dotenv
from functools import wraps
from datetime import datetime
from auth import login_required, create_token, USERS
from validator import validate_json, validate_xml

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Configure CORS to allow credentials and specific origins
# Replace the existing CORS configuration with this:
CORS(app, 
     resources={
         r"/*": {
             "origins": "*",  # Allow all origins for development
             "methods": ["GET", "POST", "OPTIONS", "PUT", "DELETE"],
             "allow_headers": ["Content-Type", "Authorization", "X-API-Key"],
             "supports_credentials": True
         }
     },
     supports_credentials=True)
@app.route('/test-cors', methods=['GET', 'OPTIONS'])
def test_cors():
    if request.method == 'OPTIONS':
        response = make_response()
        response.headers.add('Access-Control-Allow-Origin', '*')
        response.headers.add('Access-Control-Allow-Headers', '*')
        response.headers.add('Access-Control-Allow-Methods', '*')
        return response
    return jsonify({"message": "CORS test successful"})
# Configuration
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'super-secret-key')

@app.route('/health', methods=['GET', 'OPTIONS'])
def health_check():
    if request.method == 'OPTIONS':
        # Handle preflight request
        response = make_response()
        response.headers.add('Access-Control-Allow-Origin', request.headers.get('Origin', '*'))
        response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization,X-API-Key')
        response.headers.add('Access-Control-Allow-Methods', 'GET,OPTIONS')
        response.headers.add('Access-Control-Allow-Credentials', 'true')
        return response
        
    response = jsonify({
        "status": "healthy", 
        "service": "Secure API Gateway Validator",
        "version": "1.0.0",
        "timestamp": datetime.utcnow().isoformat()
    })
    
    # Add CORS headers to the actual response
    response.headers.add('Access-Control-Allow-Origin', request.headers.get('Origin', '*'))
    response.headers.add('Access-Control-Allow-Credentials', 'true')
    return response

@app.route('/login', methods=['POST', 'OPTIONS'])
def login():
    if request.method == 'OPTIONS':
        # Handle preflight request
        response = make_response()
        response.headers.add('Access-Control-Allow-Origin', request.headers.get('Origin', '*'))
        response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization,X-API-Key')
        response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
        response.headers.add('Access-Control-Allow-Credentials', 'true')
        return response
    
    try:
        # Log request basics
        app.logger.info('[/login] Headers: %s', dict(request.headers))
        app.logger.info('[/login] Content-Type: %s', request.headers.get('Content-Type'))

        # Get JSON data from request (safe)
        auth = request.get_json(silent=True)
        app.logger.info('[/login] Body parsed: %s', auth)
        
        if not auth or not auth.get('username') or not auth.get('password'):
            return jsonify({
                'status': 'error',
                'message': 'Username and password are required'
            }), 400
        
        username = auth['username']
        password = auth['password']
        
        # In production, use proper password hashing
        if username not in USERS or USERS[username]['password'] != password:
            app.logger.warning('[/login] Invalid credentials for user: %s', username)
            return jsonify({
                'status': 'error',
                'message': 'Invalid credentials'
            }), 401
        
        # Generate token
        token = create_token(username)
        app.logger.info('[/login] Token created for user: %s', username)
        
        response = jsonify({
            'status': 'success',
            'token': token,
            'message': 'Login successful'
        })
        
        # Set CORS headers
        response.headers.add('Access-Control-Allow-Origin', request.headers.get('Origin', '*'))
        response.headers.add('Access-Control-Allow-Credentials', 'true')
        
        return response
        
    except Exception as e:
        app.logger.error('[/login] Exception: %s', str(e), exc_info=True)
        # Temporary: surface error for faster debugging
        return jsonify({
            'status': 'error',
            'message': f'An error occurred during login: {str(e)}'
        }), 500

@app.route('/validate', methods=['POST'])
@login_required
def validate():
    """Validate JSON/XML payload with authentication"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({
                "status": "error",
                "message": "No data provided in request body"
            }), 400

        payload = data.get('payload')
        payload_type = data.get('type', '').lower()

        if not payload:
            return jsonify({
                "status": "error",
                "message": "No payload provided"
            }), 400

        if payload_type == 'json':
            result = validate_json(payload)
        elif payload_type == 'xml':
            result = validate_xml(payload)
        else:
            return jsonify({
                "status": "error",
                "message": "Invalid payload type. Must be 'json' or 'xml'"
            }), 400

        # Add authentication info to response
        result['authenticated'] = True
        result['user'] = request.user.get('sub')
        result['role'] = request.user.get('role')
        
        return jsonify(result)

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": f"An error occurred: {str(e)}"
        }), 500

# Error handlers
@app.errorhandler(400)
def bad_request(error):
    return jsonify({
        'status': 'error',
        'message': 'Bad request: ' + str(error)
    }), 400

@app.errorhandler(401)
def unauthorized(error):
    return jsonify({
        'status': 'error',
        'message': 'Unauthorized: ' + str(error)
    }), 401

@app.errorhandler(500)
def server_error(error):
    return jsonify({
        'status': 'error',
        'message': 'Internal server error: ' + str(error)
    }), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
