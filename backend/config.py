import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Application configuration class"""
    
    # Flask Configuration
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key')
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    
    # MongoDB Configuration
    # Use separate database for testing to protect production data
    if os.getenv('TESTING') == 'True':
        MONGODB_URI = os.getenv('TEST_MONGODB_URI', 'mongodb://localhost:27017/')
        MONGODB_DB_NAME = os.getenv('TEST_MONGODB_DB_NAME', 'umkm_finance_test')
    else:
        MONGODB_URI = os.getenv('MONGODB_URI', 'mongodb://localhost:27017/')
        MONGODB_DB_NAME = os.getenv('MONGODB_DB_NAME', 'umkm_finance')
    
    # JWT Configuration
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'jwt-secret-key')
    JWT_ACCESS_TOKEN_EXPIRES = int(os.getenv('JWT_ACCESS_TOKEN_EXPIRES', 86400))
    
    # Gemini API Configuration
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
    
    # Solr Configuration (Optional for deployment)
    SOLR_URL = os.getenv('SOLR_URL', 'http://localhost:8983/solr')
    SOLR_CORE = os.getenv('SOLR_CORE', 'financial_knowledge')
    SOLR_ENABLED = os.getenv('SOLR_ENABLED', 'False') == 'True'
    
    # CORS Configuration
    CORS_ORIGINS = os.getenv('CORS_ORIGINS', 'http://localhost:5173').split(',')
    
    # Flask-Mail Configuration
    MAIL_SERVER = os.getenv('MAIL_SERVER', 'smtp.gmail.com')
    MAIL_PORT = int(os.getenv('MAIL_PORT', 587))
    MAIL_USE_TLS = os.getenv('MAIL_USE_TLS', 'True') == 'True'
    MAIL_USE_SSL = os.getenv('MAIL_USE_SSL', 'False') == 'True'
    MAIL_USERNAME = os.getenv('MAIL_USERNAME')
    MAIL_PASSWORD = os.getenv('MAIL_PASSWORD')
    MAIL_DEFAULT_SENDER = os.getenv('MAIL_DEFAULT_SENDER', os.getenv('MAIL_USERNAME'))
    
    @staticmethod
    def validate():
        """Validate required configuration"""
        required_vars = ['GEMINI_API_KEY']
        missing = [var for var in required_vars if not os.getenv(var)]
        
        if missing:
            raise ValueError(f"Missing required environment variables: {', '.join(missing)}")
        
        return True
