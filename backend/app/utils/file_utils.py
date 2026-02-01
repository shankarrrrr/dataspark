"""
File handling utilities
"""
import os
import hashlib
from typing import BinaryIO

def calculate_file_hash(file_content: bytes) -> str:
    """Calculate SHA256 hash of file content"""
    return hashlib.sha256(file_content).hexdigest()

def ensure_directory_exists(directory_path: str) -> None:
    """Ensure directory exists, create if it doesn't"""
    os.makedirs(directory_path, exist_ok=True)

def get_file_extension(filename: str) -> str:
    """Get file extension from filename"""
    return os.path.splitext(filename)[1].lower()

def is_allowed_file_type(filename: str, allowed_extensions: list) -> bool:
    """Check if file type is allowed"""
    return get_file_extension(filename) in allowed_extensions