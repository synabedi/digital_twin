import time
from google import genai
from core.settings import GEMINI_API_KEY, GEMINI_MODEL

_client = genai.Client(api_key=GEMINI_API_KEY)


def ask(prompt: str) -> str:
    delays = [2, 4, 8]
    last_err = None
    for attempt, delay in enumerate(delays):
        try:
            resp = _client.models.generate_content(model=GEMINI_MODEL, contents=prompt)
            return resp.text
        except Exception as e:
            last_err = e
            if attempt < len(delays) - 1:
                time.sleep(delay)
    raise RuntimeError(f"LLM call failed after 3 attempts: {last_err}")
