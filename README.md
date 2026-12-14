# Weather App

A city weather app built with Flask and OpenWeather. The entered city name is shown in the results.

## Run locally

1. Install dependencies: `pip install -r requirements.txt`
2. Put your OpenWeather key in `.env` as `API_KEY=your_key`.
3. Start the server: `python app.py`
4. Open `http://localhost:5000`.

The API key is read from the environment and must not be committed.

## Deploy to Render

Connect this repository to Render and create a Blueprint from `render.yaml`. Set `API_KEY` to your OpenWeather key when prompted, or configure it in the service's environment settings. The app uses `gunicorn` in production.

## Deploy to Vercel

Import this repository into Vercel. Vercel detects the Flask application in `app.py` and installs dependencies from `requirements.txt`. Add `API_KEY` in the project's environment variables, then redeploy. The weather image is in `public/static/` so Vercel serves it as a static asset.
