import os
from pathlib import Path

class Config:
    BASE_DIR = Path(__file__).resolve().parent
    DATABASE_PATH = os.getenv('DATABASE_PATH', str(BASE_DIR / 'sentinel.db'))
    SECRET_KEY = os.getenv('SECRET_KEY', 'change-this-sentinel-demo-secret')
    ADAPTION_API_KEY = os.getenv('ADAPTION_API_KEY', '')
    ADAPTION_API_URL = os.getenv('ADAPTION_API_URL', 'https://api.prod.adaptionlabs.ai/api/v1/responses')
    ADAPTION_MODEL = os.getenv('ADAPTION_MODEL', 'qwen3.5-397b')
    AI_PROVIDER = os.getenv('AI_PROVIDER', 'adaption')
    DEMO_MODE = os.getenv('DEMO_MODE', 'true').lower() == 'true'
    REQUEST_TIMEOUT = int(os.getenv('AI_REQUEST_TIMEOUT', '25'))
