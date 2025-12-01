import os
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).resolve().parent

# API Configuration
GROK_API_KEY = os.getenv('GROK_API_KEY', '')
DEFAULT_MODEL = os.getenv('GROK_MODEL', 'grok-2-1212')

# Available models
GROK_MODELS = ['grok-2-1212', 'grok-4-latest', 'grok-vision-beta']

# Folders
UPLOAD_FOLDER = os.getenv('UPLOAD_FOLDER', str(BASE_DIR / 'uploads'))
OUTPUT_FOLDER = os.getenv('OUTPUT_FOLDER', str(BASE_DIR / 'outputs'))
TEMP_FOLDER = os.getenv('TEMP_FOLDER', str(BASE_DIR / 'temp'))

# Files
PROMPT_FILE = 'current_prompt.txt'
CONFIG_FILE = 'config.json'

# Processing limits optimized for high volume
MAX_CONTENT_LENGTH = 200 * 1024 * 1024  # 200MB
MAX_CHARS_PER_BATCH = int(os.getenv('MAX_CHARS_PER_BATCH', '80000'))
FILES_PER_BATCH_DIVISOR = int(os.getenv('FILES_PER_BATCH_DIVISOR', '4'))

# Server configuration
DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'
HOST = os.getenv('HOST', '0.0.0.0')
PORT = int(os.getenv('PORT', '5001'))

# API Timeout (seconds)
API_TIMEOUT = int(os.getenv('API_TIMEOUT', '300'))

# Validate configuration
if not GROK_API_KEY:
    print("WARNING: GROK_API_KEY not set. Please configure environment variables.")