"""
Authentication service for user management.
"""
import json
import logging
import os
from pathlib import Path
from typing import Optional, Dict
from werkzeug.security import generate_password_hash, check_password_hash
import secrets
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

# Path to users database (JSON file)
BASE_DIR = Path(__file__).parent.parent.parent
USERS_DB_PATH = BASE_DIR / "data" / "users.json"
TOKENS_DB_PATH = BASE_DIR / "data" / "tokens.json"

# Create data directory if it doesn't exist
USERS_DB_PATH.parent.mkdir(exist_ok=True)


class AuthService:
    """Service for managing user authentication."""
    
    def __init__(self):
        self.users_db = self._load_users()
        self.tokens_db = self._load_tokens()
    
    def _load_users(self) -> Dict:
        """Load users from JSON file."""
        if USERS_DB_PATH.exists():
            try:
                with open(USERS_DB_PATH, 'r') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"Error loading users database: {e}")
                return {}
        return {}
    
    def _save_users(self):
        """Save users to JSON file."""
        try:
            with open(USERS_DB_PATH, 'w') as f:
                json.dump(self.users_db, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving users database: {e}")
            raise
    
    def _load_tokens(self) -> Dict:
        """Load active tokens from JSON file."""
        if TOKENS_DB_PATH.exists():
            try:
                with open(TOKENS_DB_PATH, 'r') as f:
                    tokens = json.load(f)
                    # Clean expired tokens
                    now = datetime.now().isoformat()
                    return {k: v for k, v in tokens.items() if v.get('expires_at', '') > now}
            except Exception as e:
                logger.error(f"Error loading tokens database: {e}")
                return {}
        return {}
    
    def _save_tokens(self):
        """Save tokens to JSON file."""
        try:
            with open(TOKENS_DB_PATH, 'w') as f:
                json.dump(self.tokens_db, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving tokens database: {e}")
            raise
    
    def register_user(self, username: str, password: str, email: Optional[str] = None) -> Dict:
        """
        Register a new user.
        
        Args:
            username: Username (must be unique)
            password: Plain text password
            email: Optional email address
            
        Returns:
            Dict with success status and message
        """
        # Validate input
        if not username or len(username) < 3:
            return {'success': False, 'message': 'Username must be at least 3 characters long'}
        
        if not password or len(password) < 6:
            return {'success': False, 'message': 'Password must be at least 6 characters long'}
        
        # Check if user already exists
        if username.lower() in {u.lower() for u in self.users_db.keys()}:
            return {'success': False, 'message': 'Username already exists'}
        
        # Create user
        self.users_db[username] = {
            'username': username,
            'password_hash': generate_password_hash(password),
            'email': email,
            'created_at': datetime.now().isoformat()
        }
        
        self._save_users()
        logger.info(f"User registered: {username}")
        
        return {'success': True, 'message': 'User registered successfully'}
    
    def authenticate_user(self, username: str, password: str) -> Optional[Dict]:
        """
        Authenticate a user.
        
        Args:
            username: Username
            password: Plain text password
            
        Returns:
            User dict if authenticated, None otherwise
        """
        # Find user (case-insensitive)
        user_key = None
        for key in self.users_db.keys():
            if key.lower() == username.lower():
                user_key = key
                break
        
        if not user_key:
            logger.warning(f"Authentication failed: User not found - {username}")
            return None
        
        user = self.users_db[user_key]
        
        # Check password
        if not check_password_hash(user['password_hash'], password):
            logger.warning(f"Authentication failed: Invalid password for {username}")
            return None
        
        logger.info(f"User authenticated: {username}")
        return {
            'username': user['username'],
            'email': user.get('email')
        }
    
    def generate_token(self, username: str) -> str:
        """
        Generate a session token for a user.
        
        Args:
            username: Username
            
        Returns:
            Session token string
        """
        token = secrets.token_urlsafe(32)
        expires_at = (datetime.now() + timedelta(days=7)).isoformat()
        
        self.tokens_db[token] = {
            'username': username,
            'created_at': datetime.now().isoformat(),
            'expires_at': expires_at
        }
        
        self._save_tokens()
        return token
    
    def validate_token(self, token: str) -> Optional[str]:
        """
        Validate a session token.
        
        Args:
            token: Session token
            
        Returns:
            Username if token is valid, None otherwise
        """
        if not token or token not in self.tokens_db:
            return None
        
        token_data = self.tokens_db[token]
        
        # Check expiration
        if datetime.now().isoformat() > token_data.get('expires_at', ''):
            # Remove expired token
            del self.tokens_db[token]
            self._save_tokens()
            return None
        
        return token_data.get('username')
    
    def revoke_token(self, token: str):
        """Revoke a session token."""
        if token in self.tokens_db:
            del self.tokens_db[token]
            self._save_tokens()
            logger.info(f"Token revoked: {token[:10]}...")


# Global auth service instance
auth_service = AuthService()

