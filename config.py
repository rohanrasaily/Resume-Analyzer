import os

class Config:
    # Folder paths
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
    DATABASE_FOLDER = os.path.join(BASE_DIR, 'database')
    DATABASE_PATH = os.path.join(DATABASE_FOLDER, 'history.db')

    # Upload limitations
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB
    ALLOWED_EXTENSIONS = {'pdf'}

    # Flask settings
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev_secret_key_resume_analyzer_2026')
