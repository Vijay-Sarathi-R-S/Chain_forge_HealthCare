import os
from crewai import LLM
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Get API key from environment
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    print("ERROR: GEMINI_API_KEY not found in environment variables.")
    print("Please create a .env file with your Gemini API key.")
    exit(1)

llm = LLM(
    model="gemini/gemini-1.5-flash",
    api_key=api_key,
)

print("Testing Gemini via CrewAI LLM...")
try:
    resp = llm("Say 'ok' in one word.")
    print("RAW:", resp)
    print("TEXT:", getattr(resp, "raw", resp))
    print("✅ Test passed!")
except Exception as e:
    print(f"❌ Test failed: {e}")
    exit(1)
