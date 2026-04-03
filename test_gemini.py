"""List available Gemini models and test one."""
import os, sys
from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))

import google.generativeai as genai
genai.configure(api_key=os.getenv("GEMINI_API_KEY", ""))

print("=== Available Models ===", flush=True)
for m in genai.list_models():
    if "generateContent" in [x.name for x in m.supported_generation_methods]:
        print(f"  {m.name}", flush=True)

print("\n=== Trying each model ===", flush=True)
import time
for name in ["gemini-1.5-flash", "gemini-2.0-flash-lite", "gemini-2.0-flash", "gemini-pro"]:
    print(f"\n> {name}...", end=" ", flush=True)
    try:
        model = genai.GenerativeModel(name)
        r = model.generate_content("Say hi", generation_config={"max_output_tokens": 20})
        print(f"OK: {r.text.strip()}", flush=True)
        break
    except Exception as e:
        err = str(e)[:120]
        print(f"FAIL: {err}", flush=True)
        if "quota" in err.lower() or "resource" in err.lower():
            print("  (Rate limited - waiting 65s...)", flush=True)
            time.sleep(65)
