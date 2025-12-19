import os
import google.generativeai as genai
from openai import OpenAI
from abc import ABC, abstractmethod
from dotenv import load_dotenv

load_dotenv()

class ModelInterface(ABC):
    @abstractmethod
    def generate_content(self, prompt: str) -> str:
        """Generates content based on the prompt."""
        pass

class GeminiHandler(ModelInterface):
    def __init__(self, api_key: str, model_name: str):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(model_name)

    def generate_content(self, prompt: str) -> str:
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            print(f"Error generating content with Gemini: {e}")
            return ""

class OpenAIHandler(ModelInterface):
    """
    Handler for OpenAI API.
    """
    def __init__(self, api_key: str, model_name: str):
        self.client = OpenAI(api_key=api_key)
        self.model_name = model_name

    def generate_content(self, prompt: str) -> str:
        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[{"role": "user", "content": prompt}],
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"Error generating content with OpenAI: {e}")
            return ""

def get_model_handler() -> ModelInterface:
    api_type = os.getenv("API_TYPE", "gemini").lower()
    model_name = os.getenv("MODEL_NAME", "gemini-1.5-flash")

    if api_type == "gemini":
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found in .env")
        return GeminiHandler(api_key, model_name)
    elif api_type == "openai":
        api_key = os.getenv("OPENAI_API_KEY")
        model_name = os.getenv("OPENAI_MODEL_NAME", "gpt-4o")
        if not api_key:
            raise ValueError("OPENAI_API_KEY not found in .env")
        return OpenAIHandler(api_key, model_name)
    else:
        raise ValueError(f"Unsupported API_TYPE: {api_type}. Use 'gemini' or 'openai'.")
