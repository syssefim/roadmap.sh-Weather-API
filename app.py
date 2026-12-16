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
r = redis.Redis(host="localhost", port=6379, decode_responses=True)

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








@app.route('/')
@limiter.limit("5 per minute")
def home():
    data = fetch_weather_data(LOCATION)

    if data:            
        return jsonify({
            "location": f"{data['address']}",
            "time": f"{data['currentConditions']['datetime']}",
            "weather": f"{data['currentConditions']['conditions']}"
            }), 200

    else:
        return jsonify({"message": "Could not retreive weather data at this time..."}), 400
    


@app.route('/<location>')
@limiter.limit("5 per minute")
def city(location):
    data = fetch_weather_data(location)

    if data:
        return jsonify({
            "location": f"{data['resolvedAddress']}",
            "time": f"{data['currentConditions']['datetime']}",
            "weather": f"{data['currentConditions']['conditions']}"
            }), 200
    else:
        return jsonify({"message": "Could not retreive weather data at this time..."}), 400












# Helper function to get weather data from API

def fetch_weather_data(location):
    url = f"{BASE_URL}{quote(location, safe='')}"
    params = {"unitGroup": UNIT_GROUP, "contentType": CONTENT_TYPE, "key": API_KEY}

    weather_data = r.get(location)
    #weather_data = None

    if weather_data is None:
        try:
            # 1. Wrap the network call in a try/except block
            response = requests.get(url, params=params, timeout=10)
                        
            # 2. Check for HTTP errors
            response.raise_for_status() 
            
            weather_data = response.json()
            
            # Store in cache
            r.set(weather_data['resolvedAddress'], json.dumps(weather_data), ex=CACHE_TTL)
            print("Data received from API...")
            
            return weather_data
            
        except requests.exceptions.RequestException as e:
            print(f"Network error: {type(e).__name__}")
            return None
            
        except json.JSONDecodeError:
            print("Error parsing data from API")
            return None
    else:
        print('Data retreived from redis cache...')
        return json.loads(weather_data)






if __name__ == "__main__":
    app.run(port=6767)
