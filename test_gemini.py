
import os
from dotenv import load_dotenv
from google import genai

# Load environment variables from .env
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
model = os.getenv("GEMINI_MODEL")

if not api_key:
    raise ValueError("API key not found. Check your .env file.")

# Connect to Gemini
client = genai.Client(api_key=api_key)

# Send a test request
response = client.models.generate_content(
    model=model,
    contents="""
    A veteran has experience in team leadership,
    logistics coordination and resource management.

    Suggest three suitable civilian careers.
    Explain why each career matches their experience.
    """
)

print("\n===== SECONDMISSION AI =====\n")
print(response.text)

client.close()
