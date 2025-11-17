from flask import Flask, render_template, request
from textblob import TextBlob
import requests
import json
import os

app = Flask(__name__)

HISTORY_FILE = 'history.json'

def get_weather(city):
    url = f"https://wttr.in/{city}?format=j1"
    response = requests.get(url)
    if response.status_code != 200:
        return None
    data = response.json()
    weather_desc = data['current_condition'][0]['weatherDesc'][0]['value'].lower()
    temp_c = data['current_condition'][0]['temp_C']
    return weather_desc, temp_c

def analyze_mood(text):
    polarity = TextBlob(text).sentiment.polarity
    if polarity > 0.3:
        return "positive"
    elif polarity < -0.3:
        return "negative"
    else:
        return "neutral"

def mood_emoji(mood):
    return {
        "positive": "😊",
        "neutral": "😐",
        "negative": "☹️"
    }.get(mood, "🙂")

def weather_icon(desc):
    if "rain" in desc:
        return "🌧️"
    elif "snow" in desc:
        return "❄️"
    elif "clear" in desc or "sun" in desc:
        return "☀️"
    elif "cloud" in desc:
        return "☁️"
    else:
        return "🌡️"

def suggest_activity(weather, mood):
    suggestions = {
        "positive": {
            "clear": {
                "activity": ("Go for a picnic or walk in the park!", "https://www.alltrails.com/"),
                "music": ("Play something upbeat!", "https://open.spotify.com/playlist/37i9dQZF1DXdPec7aLTmlC"),
                "exercise": ("Try outdoor yoga!", "https://www.youtube.com/results?search_query=outdoor+yoga"),
                "cafe": ("Visit a cute outdoor café.", "https://www.google.com/maps/search/outdoor+cafe+near+me"),
                "movie": ("Watch a feel-good movie", "https://www.imdb.com/chart/moviemeter/?ref_=nv_mv_mpm")
            },
            "rain": {
                "activity": ("Read a book or bake something sweet.", "https://sallysbakingaddiction.com/"),
                "music": ("Lo-fi chill beats", "https://www.youtube.com/results?search_query=lofi+rain+music"),
                "exercise": ("Try light stretching at home.", "https://www.youtube.com/results?search_query=indoor+stretching"),
                "cafe": ("Find a cozy indoor café.", "https://www.google.com/maps/search/cozy+cafe+near+me"),
                "movie": ("Watch a cozy movie indoors", "https://www.netflix.com/browse/genre/7687")
            }
        },
        "neutral": {
            "clear": {
                "activity": ("Visit a library or coffee shop.", "https://www.google.com/maps/search/library+near+me"),
                "music": ("Soft instrumental music", "https://open.spotify.com/playlist/37i9dQZF1DX3Ogo9pFvBkY"),
                "exercise": ("Go for a relaxing walk", "https://www.youtube.com/results?search_query=relaxing+walk+music"),
                "cafe": ("Try a new café around you", "https://www.google.com/maps/search/cafe+near+me"),
                "movie": ("Watch a documentary", "https://www.netflix.com/browse/genre/6839")
            }
        },
        "negative": {
            "clear": {
                "activity": ("Take care of yourself today.", "https://www.betterhelp.com/"),
                "music": ("Uplifting tracks to lift your mood", "https://open.spotify.com/playlist/37i9dQZF1DX3rxVfibe1L0"),
                "exercise": ("Gentle breathing exercises", "https://www.youtube.com/results?search_query=breathing+exercises"),
                "cafe": ("Treat yourself to something warm.", "https://www.google.com/maps/search/cafe+near+me"),
                "movie": ("Watch a comforting movie", "https://www.imdb.com/list/ls055592025/")
            },
            "rain": {
                "activity": ("Sketch or write something creative.", "https://www.canva.com/"),
                "music": ("Calm piano music", "https://www.youtube.com/results?search_query=calm+piano+music"),
                "exercise": ("Meditation and mindfulness", "https://www.youtube.com/results?search_query=guided+meditation"),
                "cafe": ("Find a cozy indoor café.", "https://www.google.com/maps/search/cozy+cafe+near+me"),
                "movie": ("Watch a soothing movie", "https://www.netflix.com/browse/genre/10749")
            }
        }
    }

    mood_suggestions = suggestions.get(mood, {})
    for key in mood_suggestions:
        if key in weather:
            return mood_suggestions[key]

    # fallback default
    return {
        "activity": ("Take care of yourself today.", "https://www.betterhelp.com/"),
        "music": ("Uplifting tracks to lift your mood", "https://open.spotify.com/playlist/37i9dQZF1DX3rxVfibe1L0"),
        "exercise": ("Gentle breathing exercises", "https://www.youtube.com/results?search_query=breathing+exercises"),
        "cafe": ("Treat yourself to something warm.", "https://www.google.com/maps/search/cafe+near+me"),
        "movie": ("Watch something you love", "https://www.imdb.com/chart/moviemeter/?ref_=nv_mv_mpm")
    }

def save_history(entry):
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, 'r') as f:
            history = json.load(f)
    else:
        history = []
    history.insert(0, entry)
    history = history[:5]
    with open(HISTORY_FILE, 'w') as f:
        json.dump(history, f)

def load_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, 'r') as f:
            return json.load(f)
    return []

@app.route('/', methods=['GET', 'POST'])
def home():
    result = None
    history = load_history()
    if request.method == 'POST':
        mood_text = request.form['mood']
        city = request.form['city']
        mood = analyze_mood(mood_text)
        weather_data = get_weather(city)
        if not weather_data:
            result = "Could not fetch weather. Please check the city name."
        else:
            weather, temp = weather_data
            suggestions = suggest_activity(weather, mood)
            result = {
                'city': city.title(),
                'weather': weather.title(),
                'temp': temp,
                'mood': mood,
                'emoji': mood_emoji(mood),
                'icon': weather_icon(weather),
                'suggestion': suggestions["activity"][0],
                'link': suggestions["activity"][1],
                'music': suggestions["music"],
                'movie': suggestions["movie"],
                'exercise': suggestions["exercise"],
                'cafe': suggestions["cafe"]
            }
            save_history(result)
            history = load_history()
    return render_template('index.html', result=result, history=history)

if __name__ == '__main__':
    app.run(debug=True)
