import requests
import os
from dotenv import load_dotenv
import redis
import json
from flask import Flask, jsonify
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from urllib.parse import quote


load_dotenv()

API_KEY = os.getenv("WEATHER_API_KEY")
if not API_KEY:
    raise RuntimeError("WEATHER_API_KEY is not set")


LOCATION = 'Berkeley, CA 94720'
BASE_URL = 'https://weather.visualcrossing.com/VisualCrossingWebServices/rest/services/timeline/'
UNIT_GROUP = 'metric'
CONTENT_TYPE = 'json'




# Connect to Redis
REDIS_CONN = os.getenv("REDIS_CONNECTION_STRING", "redis://localhost:6379/0")
r = redis.Redis.from_url(REDIS_CONN, decode_responses=True)

#Time to live value for redis cache
CACHE_TTL = 1800

#flask
app = Flask(__name__)

#flask limiter
limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["50 per day", "5 per hour"]
)



class WeatherError(Exception):
    def __init__(self, message, status):
        super().__init__(message)
        self.message = message
        self.status = status

@app.errorhandler(WeatherError)
def handle_weather_error(e):
    return jsonify({"error": e.message}), e.status







@app.route('/')
@limiter.limit("5 per minute")
def home():
    data = fetch_weather_data(LOCATION)

    return jsonify({
        "location": f"{data['address']}",
        "time": f"{data['currentConditions']['datetime']}",
        "weather": f"{data['currentConditions']['conditions']}"
        }), 200
    



@app.route('/<location>')
@limiter.limit("5 per minute")
def city(location):
    data = fetch_weather_data(location)
    
    return jsonify({
        "location": f"{data['resolvedAddress']}",
        "time": f"{data['currentConditions']['datetime']}",
        "weather": f"{data['currentConditions']['conditions']}"
        }), 200
    










# Helper function to get weather data from API

def fetch_weather_data(location):
    url = f"{BASE_URL}{quote(location, safe='')}"
    params = {"unitGroup": UNIT_GROUP, "contentType": CONTENT_TYPE, "key": API_KEY}

    # Check cache (skip it if Redis is down)
    try:
        cached = r.get(location)
    except redis.exceptions.RedisError:
        cached = None
    if cached is not None:
        print("Data retrieved from redis cache...")
        return json.loads(cached)

    # Call the API
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        weather_data = response.json()
    except requests.exceptions.Timeout:
        raise WeatherError("Weather service timed out", 504)
    except requests.exceptions.ConnectionError:
        raise WeatherError("Weather service unavailable", 503)
    except requests.exceptions.HTTPError as e:
        code = e.response.status_code
        if code == 400:
            raise WeatherError(f"Invalid location: {location}", 404)
        if code in (401, 403):
            print("Visual Crossing rejected the API key")
            raise WeatherError("Internal server error", 500)
        if code == 429:
            raise WeatherError("Weather service quota exceeded, try later", 503)
        raise WeatherError("Weather service error", 502)
    except ValueError:
        raise WeatherError("Bad response from weather service", 502)

    # Save to cache (don't fail if Redis is down)
    try:
        r.set(location, json.dumps(weather_data), ex=CACHE_TTL)
    except redis.exceptions.RedisError:
        pass
    print("Data received from API...")

    return weather_data





if __name__ == "__main__":
    app.run(port=6767)
