import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

models_to_test = [
    "gemini-2.5-flash",
    "gemini-2.5-pro",
    "gemini-2.5-flash-lite",
    "gemini-pro-latest",
    "gemini-flash-latest"
]

for m in models_to_test:

    print(f"Testing {m}...")
    try:
        model = genai.GenerativeModel(m)
        response = model.generate_content("Hello! Can you hear me?")
        print(f"SUCCESS with {m}: {response.text.strip()[:50]}")
    except Exception as e:
        print(f"FAILED with {m}: {e}")
    print("-" * 40)
