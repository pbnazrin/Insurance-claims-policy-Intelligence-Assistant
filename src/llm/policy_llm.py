import requests
from src.config.settings import (
    OLLAMA_MODEL,
    OLLAMA_BASE_URL
)

class PolicyLLM:

    def __init__(
        self,
        model: str = OLLAMA_MODEL,
        base_url: str = OLLAMA_BASE_URL,
    ):
        self.model = model
        self.base_url = base_url.rstrip("/")

    def generate(self, prompt: str) -> str:

        print(f"Sending request to Ollama: {self.model}")
        print(f"Prompt length: {len(prompt)} characters")

        response = requests.post(
            f"{self.base_url}/api/generate",
            json={
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.1,
                    "num_predict": 256,
                    "num_ctx": 2048,
                },
            },
            timeout=(10, 300),
        )

        response.raise_for_status()

        data = response.json()
        print("new+poli")
        print("Ollama generation completed.")
        print(repr(data["response"]))

        return data["response"]