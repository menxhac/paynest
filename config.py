import os
import secrets

class Config:
    """Flask configuration settings"""
    
    # Secret key for sessions
    SECRET_KEY = os.environ.get('SECRET_KEY') or secrets.token_hex(32)
    
    # JSON settings
    JSON_AS_ASCII = False
    JSON_SORT_KEYS = False
    
    # File paths
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    JOBS_FILE = os.path.join(BASE_DIR, 'jobs.json')
    PENDING_FILE = os.path.join(BASE_DIR, 'pending_jobs.json')
    USERS_FILE = os.path.join(BASE_DIR, 'users.json')
    TASKS_FILE = os.path.join(BASE_DIR, 'tasks.json')
    
    # Upload settings (for future use)
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
    
    # Pagination
    ITEMS_PER_PAGE = 20


class DevelopmentConfig(Config):
    """Development settings"""
    DEBUG = True
    TESTING = False


class ProductionConfig(Config):
    """Production settings"""
    DEBUG = False
    TESTING = False


# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}