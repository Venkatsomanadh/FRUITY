"""
Authentication routes for login and signup.
"""
import logging
from flask import Blueprint, request, jsonify
from werkzeug.exceptions import BadRequest

from ..services.auth_service import auth_service

logger = logging.getLogger(__name__)

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')


@auth_bp.route('/register', methods=['POST'])
def register():
    """
    Register a new user.
    
    Expected request body (JSON):
        {
            "username": "string",
            "password": "string",
            "email": "string" (optional)
        }
    
    Returns:
        JSON response with success status and message
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'Request body is required'}), 400
        
        username = data.get('username', '').strip()
        password = data.get('password', '')
        email = data.get('email', '').strip() or None
        
        if not username or not password:
            return jsonify({'error': 'Username and password are required'}), 400
        
        result = auth_service.register_user(username, password, email)
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': result['message']
            }), 201
        else:
            return jsonify({
                'success': False,
                'error': result['message']
            }), 400
            
    except Exception as e:
        logger.error(f"Error during registration: {e}", exc_info=True)
        return jsonify({
            'error': 'Internal server error',
            'message': 'An error occurred during registration'
        }), 500


@auth_bp.route('/login', methods=['POST'])
def login():
    """
    Authenticate a user and return a session token.
    
    Expected request body (JSON):
        {
            "username": "string",
            "password": "string"
        }
    
    Returns:
        JSON response with token and user info
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'Request body is required'}), 400
        
        username = data.get('username', '').strip()
        password = data.get('password', '')
        
        if not username or not password:
            return jsonify({'error': 'Username and password are required'}), 400
        
        user = auth_service.authenticate_user(username, password)
        
        if not user:
            return jsonify({
                'error': 'Invalid username or password'
            }), 401
        
        # Generate session token
        token = auth_service.generate_token(user['username'])
        
        logger.info(f"User logged in: {user['username']}")
        
        return jsonify({
            'success': True,
            'token': token,
            'user': {
                'username': user['username'],
                'email': user.get('email')
            }
        }), 200
        
    except Exception as e:
        logger.error(f"Error during login: {e}", exc_info=True)
        return jsonify({
            'error': 'Internal server error',
            'message': 'An error occurred during login'
        }), 500


@auth_bp.route('/logout', methods=['POST'])
def logout():
    """
    Logout a user by revoking their token.
    
    Expected request header:
        Authorization: Bearer <token>
    
    Returns:
        JSON response with success status
    """
    try:
        auth_header = request.headers.get('Authorization', '')
        
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({'error': 'Authorization token required'}), 401
        
        token = auth_header.split(' ')[1]
        auth_service.revoke_token(token)
        
        return jsonify({
            'success': True,
            'message': 'Logged out successfully'
        }), 200
        
    except Exception as e:
        logger.error(f"Error during logout: {e}", exc_info=True)
        return jsonify({
            'error': 'Internal server error',
            'message': 'An error occurred during logout'
        }), 500


@auth_bp.route('/verify', methods=['GET'])
def verify_token():
    """
    Verify if a token is valid.
    
    Expected request header:
        Authorization: Bearer <token>
    
    Returns:
        JSON response with user info if token is valid
    """
    try:
        auth_header = request.headers.get('Authorization', '')
        
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({'error': 'Authorization token required'}), 401
        
        token = auth_header.split(' ')[1]
        username = auth_service.validate_token(token)
        
        if not username:
            return jsonify({
                'error': 'Invalid or expired token'
            }), 401
        
        return jsonify({
            'success': True,
            'username': username
        }), 200
        
    except Exception as e:
        logger.error(f"Error verifying token: {e}", exc_info=True)
        return jsonify({
            'error': 'Internal server error',
            'message': 'An error occurred during token verification'
        }), 500

