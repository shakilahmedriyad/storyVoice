from settings.settings import AppConfig
from google import genai



client = genai.Client(api_key=AppConfig.GOOGLE_API_KEY)
