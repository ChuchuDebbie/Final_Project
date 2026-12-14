# Effortless Menu

A Python app that turns this week's groceries and your preferences into a personalized weekly menu with recipes, using the Gemini API, SQLite and tkinter.


## How to run

1. `pip install google-genai`
2. Set your Gemini API key: `export GEMINI_API_KEY="your-key-here"`
3. `python3 main.py`

## Files

- `main.py`: tkinter GUI
- `gemini_client.py`: Gemini API calls
- `preferences.py`: turns preferences into prompt text
- `database.py`: SQLite save and read
