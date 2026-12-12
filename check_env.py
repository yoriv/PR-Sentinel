import os
from dotenv import load_dotenv

load_dotenv()

print("GitHub token:", bool(os.getenv("GITHUB_TOKEN")))
print("GitHub repo:", os.getenv("GITHUB_REPO"))
print("Gemini key:", bool(os.getenv("GEMINI_API_KEY")))