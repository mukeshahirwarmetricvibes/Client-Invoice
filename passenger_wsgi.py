import sys
import os
from a2wsgi import ASGIMiddleware

# Add your app directory to the system path
sys.path.insert(0, os.path.dirname(__file__))

# Import your FastAPI app
from app.main import app as fastapi_app

# Convert ASGI app to WSGI so Hostinger's Passenger can run it
application = ASGIMiddleware(fastapi_app)
