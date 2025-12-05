import os
import jwt
import datetime
from functools import wraps
from flask import request, jsonify
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configuration
SECRET_KEY = os.getenv('SECRET_KEY', 'super-secret-key')
API_KEY = os.getenv('API_KEY', 'my-secure-api-key')
JWT_EXPIRATION_MINUTES = int(os.getenv('JWT_EXPIRATION_MINUTES', 10))

# Mock user database (in production, use a real database)
USERS = {
    "admin": {
        "password": "admin",  # In production, store hashed passwords
        "role": "admin"
    }
}

def create_token(username):
    """Generate JWT token for the specified user"""
    payload = {
        'exp': datetime.datetime.utcnow() + datetime.timedelta(minutes=JWT_EXPIRATION_MINUTES),
        'iat': datetime.datetime.utcnow(),
        'sub': username,
        'role': USERS.get(username, {}).get('role', 'user')
    }
    return jwt.encode(payload, SECRET_KEY, algorithm='HS256')

def verify_token(token):
    """Verify JWT token and return the payload if valid"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        return payload
    except jwt.ExpiredSignatureError:
        return {'error': 'Token expired'}
    except jwt.InvalidTokenError:
        return {'error': 'Invalid token'}

def login_required(f):
    """Decorator to verify JWT token and API key"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Check API Key
        api_key = request.headers.get('X-API-Key')
        if not api_key or api_key != API_KEY:
            return jsonify({
                'status': 'error',
                'message': 'Invalid or missing API key'
            }), 401

        # Check JWT Token
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({
                'status': 'error',
                'message': 'Missing or invalid authorization token'
            }), 401

        token = auth_header.split(' ')[1]
        payload = verify_token(token)
        
        if 'error' in payload:
            return jsonify({
                'status': 'error',
                'message': payload['error']
            }), 401

        # Add user info to request
        request.user = payload
        return f(*args, **kwargs)
    
    return decorated_function
