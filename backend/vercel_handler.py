"""
Vercel serverless function entry point.
Wraps the FastAPI app with Mangum for AWS Lambda compatibility.
"""
import sys
import os

# Add the project root to Python path so src.* imports work
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mangum import Mangum
from src.main import app

handler = Mangum(app, lifespan="off")
