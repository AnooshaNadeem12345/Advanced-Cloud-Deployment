"""
Vercel serverless function entry point.
Wraps the FastAPI app with Mangum for AWS Lambda compatibility.
"""
from mangum import Mangum
from src.main import app

handler = Mangum(app, lifespan="off")
