# Start the web server on all interfaces.
# Heroku assigns the port via the PORT environment variable, defaulting to 5000.
web: uvicorn app.main:app --host=0.0.0.0 --port=${PORT:-5000} 
