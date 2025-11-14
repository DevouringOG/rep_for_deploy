from gigachat import GigaChat
from dotenv import load_dotenv
import os

load_dotenv()

giga = GigaChat(
   credentials=os.getenv("gigachat-auth-key"),
   verify_ssl_certs=False
)

response = giga.chat("Привет! Как дела?")

print(response.choices[0].message.content)