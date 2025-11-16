import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
model_name = os.getenv("GEMINI_MODEL", "gemini-2.0-flash-exp")

print(f"Testing with API key: {api_key[:20]}...")
print(f"Model: {model_name}")

try:
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(model_name)
    response = model.generate_content("Say hello in one sentence")
    print(f"\n✅ SUCCESS! Response: {response.text}")
except Exception as e:
    print(f"\n❌ ERROR: {e}")
