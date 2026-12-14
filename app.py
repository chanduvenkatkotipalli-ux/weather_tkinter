import os
from pathlib import Path

import requests
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request


load_dotenv(Path(__file__).with_name(".env"))
app = Flask(__name__, static_folder="public/static", static_url_path="/static")
api_key = os.getenv("API_KEY")


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/weather")
def get_weather():
    city = request.args.get("city", "").strip()
    if not city:
        return jsonify(error="Please enter a city name."), 400
    if not api_key:
        return jsonify(error="API key not found. Configure API_KEY in the environment."), 503

    try:
        geo_response = requests.get(
            "https://api.openweathermap.org/geo/1.0/direct",
            params={"q": city, "limit": 1, "appid": api_key},
            timeout=10,
        )
        geo_response.raise_for_status()
        geo_data = geo_response.json()
        if not geo_data:
            return jsonify(error="City not found."), 404

        weather_response = requests.get(
            "https://api.openweathermap.org/data/2.5/weather",
            params={
                "lat": geo_data[0]["lat"],
                "lon": geo_data[0]["lon"],
                "appid": api_key,
                "units": "metric",
            },
            timeout=10,
        )
        weather_response.raise_for_status()
        data = weather_response.json()
        current = data["main"]

        return jsonify(
            city=city,
            country=data["sys"]["country"],
            description=data["weather"][0]["description"].title(),
            temperature=current["temp"],
            feels_like=current["feels_like"],
            minimum=current["temp_min"],
            maximum=current["temp_max"],
            pressure=current["pressure"],
            humidity=current["humidity"],
        )
    except requests.Timeout:
        return jsonify(error="Weather request timed out. Try again."), 504
    except requests.HTTPError as error:
        status_code = error.response.status_code if error.response is not None else None
        if status_code == 401:
            message = "Invalid API key. Check that your OpenWeather key is active."
        elif status_code == 429:
            message = "OpenWeather API rate limit reached. Try again later."
        else:
            message = "OpenWeather could not complete the request."
        return jsonify(error=message), 502
    except requests.RequestException:
        return jsonify(error="Could not connect to the weather service."), 502
    except (KeyError, IndexError, TypeError, ValueError):
        return jsonify(error="Unable to process weather data."), 502


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")))
