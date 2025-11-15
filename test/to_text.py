import httpx
from dotenv import load_dotenv
import os

load_dotenv()

BEARER_KEY = os.getenv("sber-salute-speech-bearer-key")

import httpx

url = "https://smartspeech.sber.ru/rest/v1/speech:recognize"

with open("audio_2025-11-14_21-11-30.ogg", "rb") as f:
    payload = f.read()

headers = {
    "Content-Type": "audio/ogg;codecs=opus",
    "Accept": "application/json",
    "Authorization": f"Bearer {BEARER_KEY}",
}

response = httpx.request("POST", url, headers=headers, data=payload, verify=False)

print(response.text)
