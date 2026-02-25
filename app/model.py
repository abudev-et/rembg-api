from rembg import new_session
from .config import settings
import os

# Set model cache directory
os.environ["U2NET_HOME"] = settings.MODEL_CACHE_DIR

# Load model based on configuration
session = new_session(settings.MODEL_NAME)

def get_session():
    return session
