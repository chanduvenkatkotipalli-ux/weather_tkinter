import tkinter
import requests
import os
from dotenv import load_dotenv
from PIL import Image, ImageTk


# Load API key
base_dir = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(base_dir, ".env"))
api_key = os.getenv("API_KEY")


def show_output(message):
    output_label.config(text=message)
    if not output_frame.winfo_ismapped():
        output_frame.pack(pady=20)


# Function to get weather
def func_get_weather():

    city = city_entry.get().strip()

    if not city:
        show_output("Please enter a city name!")
        return

    if not api_key:
        show_output("API key not found in .env file!")
        return

    try:

        # Step 1: Get city coordinates

        geo_url = "https://api.openweathermap.org/geo/1.0/direct"

        geo_params = {
            "q": city,
            "limit": 1,
            "appid": api_key
        }

        geo_response = requests.get(
            geo_url,
            params=geo_params,
            timeout=10
        )

        geo_response.raise_for_status()

        geo_data = geo_response.json()

        if not geo_data:
            show_output("City not found!")
            return

        lat = geo_data[0]["lat"]
        lon = geo_data[0]["lon"]

        # Step 2: Get weather information

        weather_url = "https://api.openweathermap.org/data/2.5/weather"

        weather_params = {
            "lat": lat,
            "lon": lon,
            "appid": api_key,
            "units": "metric"
        }

        weather_response = requests.get(
            weather_url,
            params=weather_params,
            timeout=10
        )

        weather_response.raise_for_status()

        data = weather_response.json()

        # Step 3: Extract weather data

        temp = data["main"]["temp"]
        feels = data["main"]["feels_like"]
        temp_min = data["main"]["temp_min"]
        temp_max = data["main"]["temp_max"]
        press = data["main"]["pressure"]
        hum = data["main"]["humidity"]

        description = data["weather"][0]["description"]
        country = data["sys"]["country"]

        # Step 4: Display results

        output_label.config(
            text=f"City: {city}, {country}\n\n"
                 f"Weather: {description.title()}\n"
                 f"Temperature: {temp}°C\n"
                 f"Feels Like: {feels}°C\n"
                 f"Minimum: {temp_min}°C\n"
                 f"Maximum: {temp_max}°C\n"
                 f"Pressure: {press} hPa\n"
                 f"Humidity: {hum}%"
        )

        output_frame.pack(pady=20)

    except requests.exceptions.Timeout:
        show_output("Request timed out. Try again!")

    except requests.exceptions.HTTPError as e:
        status_code = getattr(e.response, "status_code", None)
        if status_code == 401:
            show_output("Invalid API key.")
        elif status_code == 429:
            show_output("API rate limit reached. Try again later.")
        else:
            show_output(f"API HTTP Error: {e}")

    except requests.exceptions.RequestException as e:
        show_output(f"Network Error: {e}")

    except (KeyError, IndexError, ValueError):
        show_output("Unable to process weather data!")


# Main window

root = tkinter.Tk()

root.title("MY WEATHER APP")
root.geometry("500x600")
root.resizable(False, False)


# Background image

image_path = os.path.join(base_dir, "weather.jpg")

try:
    bg_image_original = Image.open(image_path)
    bg_image_original = bg_image_original.resize((500, 600), Image.Resampling.LANCZOS)
    bg_image = ImageTk.PhotoImage(bg_image_original)
except (OSError, FileNotFoundError):
    bg_image = None
    if not os.path.exists(image_path):
        print(f"Background image not found: {image_path}")

if bg_image is not None:
    set_bg_image = tkinter.Label(root, image=bg_image)
    set_bg_image.place(relheight=1, relwidth=1)


# App header

app_header = tkinter.Label(
    root,
    text="Weather App",
    font=("Georgia", 24),
    bg="White",
    fg="Blue",
    bd=2,
    highlightbackground="pink"
)

app_header.pack(pady=20)



select_city_label = tkinter.Label(
    root,
    text="Enter City Name",
    font=("Georgia", 15)
)

select_city_label.pack(pady=20)


# City search input

city_entry = tkinter.Entry(
    root,
    font=("Georgia", 14),
    width=25
)

city_entry.pack(pady=20)


# Get weather button

get_weather_button = tkinter.Button(
    root,
    text="Get Weather",
    font=("Georgia", 12),
    command=func_get_weather
)

get_weather_button.pack(pady=10)


# Output frame

output_frame = tkinter.Frame(
    root,
    highlightbackground="#A0522D",
    highlightthickness=3
)


# Output label

output_label = tkinter.Label(
    output_frame,
    text="",
    font=("Georgia", 12),
    justify="left"
)

output_label.pack(pady=10, padx=10)


# Press Enter to search

city_entry.bind(
    "<Return>",
    lambda event: func_get_weather()
)


if __name__ == "__main__":
    root.mainloop()