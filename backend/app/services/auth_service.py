"""
Authentication service with JWT tokens
"""
from datetime import datetime, timedelta
from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy import or_

from ..models.user import User, UserPreferences
from ..core.security import hash_password, verify_password, create_access_token, create_refresh_token, verify_token
from ..core.config import settings

class AuthService:
    
    @staticmethod
    def create_user(db: Session, username: str, email: str, password: str,
                   first_name: Optional[str] = None, last_name: Optional[str] = None) -> User:
        """Create a new user account"""
        # Check if user already exists
        existing_user = db.query(User).filter(
            or_(User.username == username, User.email == email)
        ).first()
        
        if existing_user:
            if existing_user.username == username:
                raise ValueError("Username already exists")
            if existing_user.email == email:
                raise ValueError("Email already exists")
        
        # Hash password
        password_hash = hash_password(password)
        
        # Create user
        user = User(
            username=username,
            email=email,
            password_hash=password_hash,
            first_name=first_name,
            last_name=last_name
        )
        
        db.add(user)
        db.flush()  # Get user ID
        
        # Create default preferences
        preferences = UserPreferences(
            user_id=user.id,
            theme="dark",
            notifications_enabled=True,
            auto_save_analyses=True
        )
        db.add(preferences)
        
        db.commit()
        db.refresh(user)
        
        return user
    
    @staticmethod
    def authenticate_user(db: Session, username_or_email: str, password: str) -> Optional[User]:
        """Authenticate user with username/email and password"""
        # Find user by username or email
        user = db.query(User).filter(
            or_(User.username == username_or_email, User.email == username_or_email)
        ).first()
        
        if not user or not user.is_active:
            return None
        
        # Verify password
        if not verify_password(password, user.password_hash):
            return None
        
        # Update last login
        user.last_login = datetime.utcnow()
        db.commit()
        
        return user
    
    @staticmethod
    def create_tokens(user: User) -> dict:
        """Create access and refresh tokens for user"""
        access_token = create_access_token(
            data={"sub": str(user.id), "username": user.username}
        )
        refresh_token = create_refresh_token(
            data={"sub": str(user.id)}
        )
        
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
        }
    
    @staticmethod
    def get_user_from_token(db: Session, token: str) -> Optional[User]:
        """Get user from access token"""
        payload = verify_token(token, "access")
        if not payload:
            return None
        
        user_id = payload.get("sub")
        if not user_id:
            return None
        
        return db.query(User).filter(User.id == int(user_id), User.is_active == True).first()
    
    @staticmethod
    def refresh_access_token(db: Session, refresh_token: str) -> Optional[dict]:
        """Create new access token from refresh token"""
        payload = verify_token(refresh_token, "refresh")
        if not payload:
            return None
        
        user_id = payload.get("sub")
        if not user_id:
            return None
        
        user = db.query(User).filter(User.id == int(user_id), User.is_active == True).first()
        if not user:
            return None
        
        return AuthService.create_tokens(user)