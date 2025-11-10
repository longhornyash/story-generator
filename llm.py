# llm.py (new-SDK compatible)
from openai import OpenAI
import os, time

MODEL_NAME = "gpt-3.5-turbo"
_client = None

def get_client() -> OpenAI:
    global _client
    if _client is None:
        key = os.getenv("OPENAI_API_KEY")
        if not key:
            raise RuntimeError("Set OPENAI_API_KEY")
        _client = OpenAI(api_key=key)
    return _client


def call_model(messages, *, max_tokens=900, temperature=0.1, retries=3):
    client = get_client()
    last_err = None
    for attempt in range(retries):
        try:
            resp = client.chat.completions.create(
                model=MODEL_NAME,
                messages=messages,
                max_tokens=max_tokens,
                temperature=temperature,
            )
            return resp.choices[0].message.content
        except Exception as e:
            last_err = e
            if attempt < retries - 1:
                time.sleep(2 ** attempt)
            else:
                raise RuntimeError(f"OpenAI call failed after {retries} tries: {e}") from e
    raise RuntimeError(last_err)