import httpx
from dotenv import load_dotenv
import os

load_dotenv()

BEARER_KEY = os.getenv("sber-salute-speech-bearer-key")

url = "https://smartspeech.sber.ru/rest/v1/text:synthesize"

payload = "Раз, раз, 1, 2, 3, 4, 5, 6, 7, 8. Тест искусственного интеллекта."
headers = {
    "Content-Type": "application/text",
    "Accept": "audio/x-wav",
    "Authorization": f"Bearer {BEARER_KEY}",
}

response = httpx.request("POST", url, headers=headers, data=payload, verify=False)

with open("synthesized_audio.wav", "wb") as audio_file:
    audio_file.write(response.content)
