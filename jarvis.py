import sounddevice as sd
import numpy as np
import speech_recognition as sr
import pyttsx3
import webbrowser
import os
import subprocess
import requests
import json
import time

# ------------------- API CONFIG -------------------
API_KEY = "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"
API_URL = "https://openrouter.ai/api/v1/chat/completions"  # OpenRouter LLM endpoint

# ------------------- TEXT TO SPEECH -------------------
def speak(text):
    # Initialize engine every time to avoid conflicts
    engine = pyttsx3.init('sapi5')  # Use Windows speech engine
    voices = engine.getProperty('voices')
    engine.setProperty('voice', voices[0].id)  # male voice
    engine.setProperty('rate', 150)  # normal speed

    # Clean text and split into chunks
    text = text.replace('\n', ' ').replace('\r', '')
    chunks = text.split('. ')
    for chunk in chunks:
        if chunk.strip() != "":
            engine.stop()
            engine.say(chunk.strip())
            engine.runAndWait()
    engine.stop()

# ------------------- AUDIO RECORDING -------------------
def record_audio(duration=4, fs=16000):
    print("Listening...")
    audio = sd.rec(int(duration * fs), samplerate=fs, channels=1, dtype='int16')
    sd.wait()
    return np.squeeze(audio)

def take_command():
    recognizer = sr.Recognizer()
    audio_data = record_audio()
    audio = sr.AudioData(audio_data.tobytes(), 16000, 2)  # 2 channels

    try:
        print("Recognizing...")
        text = recognizer.recognize_google(audio, language='en-IN')
        print("You said:", text)
        return text.lower()
    except:
        print("Sorry, say again...")
        return ""

# ------------------- OPEN CHROME -------------------
def open_chrome():
    possible_paths = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"
    ]
    for path in possible_paths:
        if os.path.exists(path):
            subprocess.Popen([path])
            return True
    return False

# ------------------- QUERY LLM -------------------
def ask_llm(prompt):
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    data = {
        "model": "gpt-4o-mini",
        "messages": [{"role": "user", "content": prompt}]
    }

    try:
        response = requests.post(API_URL, headers=headers, json=data)
        response.raise_for_status()
        result = response.json()
        answer = result['choices'][0]['message']['content']
        return answer
    except Exception as e:
        print("API Error:", e)
        return "Sorry sir, I can't answer that right now."

# ------------------- MAIN FUNCTION -------------------
def main():
    speak("Hello sir, Jarvis activated.")

    while True:
        query = take_command()

        if query == "":
            continue

        # ------------------- OPEN WEBSITES -------------------
        if "open youtube" in query:
            speak("Opening YouTube")
            webbrowser.open("https://youtube.com")

        elif "open chat gpt" in query:
            speak("Opening ChatGPT")
            webbrowser.open("https://chat.openai.com")

        elif "open github" in query:
            speak("Opening GitHub")
            webbrowser.open("https://github.com")

        elif "open chrome" in query:
            speak("Opening Chrome")
            if not open_chrome():
                speak("Chrome is not installed sir")

        # ------------------- SYSTEM CONTROL -------------------
        elif "shutdown" in query:
            speak("Shutting down your PC")
            os.system("shutdown /s /t 1")

        elif "sleep" in query or "go to sleep" in query:
            speak("Putting your PC to sleep")
            os.system("rundll32.exe powrprof.dll,SetSuspendState Sleep")

        elif "close window" in query or "close this" in query:
            speak("Closing active window")
            os.system("taskkill /f /fi \"status eq running\"")

        elif "main window" in query or "show desktop" in query:
            speak("Going to main window")
            os.system("powershell -command \"(New-Object -ComObject Shell.Application).MinimizeAll()\"")

        # ------------------- EXIT -------------------
        elif "exit" in query or "stop" in query or "quit" in query:
            speak("Goodbye sir")
            break

        # ------------------- LLM QUESTIONS -------------------
        else:
            speak("Searching the answer...")
            answer = ask_llm(query)
            print("Jarvis:", answer)
            speak(answer)
            time.sleep(0.5)  # small pause to avoid overlap

if __name__ == "__main__":
    main()
