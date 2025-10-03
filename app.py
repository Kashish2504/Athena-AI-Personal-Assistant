"""
Athena Web Assistant - Backend

This Flask application serves the web interface and handles the voice command logic.
It uses the computer's microphone where this script is running.
"""
from flask import Flask, render_template, jsonify
import speech_recognition as sr
import wikipedia
import pyjokes
import pywhatkit
import datetime

# --- Flask App Setup ---
app = Flask(__name__)

# --- Core Voice Assistant Logic ---

def take_command():
    """Listens for a command from the server's microphone and returns it as text."""
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        r.pause_threshold = 1
        r.energy_threshold = 300
        try:
            audio = r.listen(source, timeout=5, phrase_time_limit=5)
        except sr.WaitTimeoutError:
            print("Timeout: No speech detected.")
            return "none", "Timeout: No speech detected."

    try:
        print("Recognizing...")
        query = r.recognize_google(audio, language='en-in')
        print(f"User said: {query}")
        return "success", query.lower()
    except sr.UnknownValueError:
        return "error", "Sorry, I didn't catch that. Could you please say it again?"
    except sr.RequestError:
        return "error", "Could not request results; check your internet connection."
    except Exception as e:
        return "error", f"An unexpected error occurred: {e}"

def process_query(query):
    """Processes the user's query and returns a response and an optional action."""
    response_text = ""
    action = None
    url = None

    if 'wikipedia' in query:
        query = query.replace("wikipedia", "").strip()
        try:
            results = wikipedia.summary(query, sentences=2)
            response_text = f"According to Wikipedia... {results}"
        except wikipedia.exceptions.PageError:
            response_text = f"Sorry, I could not find any Wikipedia page for {query}."
        except wikipedia.exceptions.DisambiguationError:
            response_text = f"There are multiple results for {query}. Please be more specific."
    
    elif 'open google' in query:
        response_text = "Opening Google in your browser."
        action = "open_url"
        url = "https://www.google.com"

    elif 'open youtube' in query:
        response_text = "Opening YouTube in your browser."
        action = "open_url"
        url = "https://www.youtube.com"

    elif 'search for' in query:
        search_term = query.replace("search for", "").strip()
        response_text = f"Searching for {search_term}."
        action = "open_url"
        # Using pywhatkit's search functionality to generate the search URL
        url = f"https://www.google.com/search?q={search_term.replace(' ', '+')}"

    elif 'play' in query:
        song = query.replace('play', '').strip()
        response_text = f"Playing {song} on YouTube."
        action = "open_url"
        # pywhatkit.playonyt opens a new tab, we just need the URL
        url = f"https://www.youtube.com/results?search_query={song.replace(' ', '+')}"

    elif 'the time' in query:
        str_time = datetime.datetime.now().strftime("%I:%M %p")
        response_text = f"The time is {str_time}"

    elif 'tell me a joke' in query:
        response_text = pyjokes.get_joke(language='en', category='neutral')

    elif 'how are you' in query:
        response_text = "I am doing great, thank you for asking! Ready for your next command."
        
    elif any(word in query for word in ['hi', 'hello', 'hey athena']):
        response_text = "Hello! What can I do for you?"

    else:
        response_text = "I'm sorry, I don't know how to handle that command yet."
    
    return {"text": response_text, "action": action, "url": url}

# --- API Endpoints ---

@app.route('/')
def index():
    """Serves the main HTML page."""
    return render_template('index.html')

@app.route('/listen', methods=['POST'])
def listen():
    """Endpoint to trigger the listening process."""
    status, result = take_command()
    
    if status == "success":
        user_speech = result
        athena_response_data = process_query(user_speech)
        return jsonify({
            "user_speech": user_speech.capitalize(),
            "athena_response": athena_response_data["text"],
            "action": athena_response_data["action"],
            "url": athena_response_data["url"]
        })
    else:
        # Handle errors from take_command
        return jsonify({
            "user_speech": "Could not hear.",
            "athena_response": result,
            "action": None,
            "url": None
        })

# --- Main Execution ---


if __name__ == '__main__':
    # Using host='0.0.0.0' makes it accessible on your local network
    app.run(debug=True, host='0.0.0.0', port=5000)
