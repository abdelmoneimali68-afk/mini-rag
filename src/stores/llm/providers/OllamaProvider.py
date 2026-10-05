import logging
import ollama
from ..LLMInterface import LLMInterface
from ..LLMEnum import DocumentTypeEnums  # Kept for signature compatibility


class OllamaProvider(LLMInterface):

    def __init__(
        self,
        api_key: str = None,  # Kept for interface compatibility
        api_url: str = "http://127.0.0.1:11434/v1/",
        default_input_max_characters: int = 4000,
        default_output_max_tokens: int = 1000,
        default_temperature: float = 0.1,
    ):
        self.api_url = api_url or "http://127.0.0.1:11434/v1/"
        self.client = ollama.Client(host=self.api_url)

        self.generation_model = "qwen2.5:3b"
        self.embedding_model = "bge-m3:latest"
        self.embedding_size = 1024  # bge-m3 output dimension

        self.default_input_max_characters = default_input_max_characters
        self.default_output_max_tokens = default_output_max_tokens
        self.default_temperature = default_temperature

        self.logger = logging.getLogger(__name__)

    def set_generation_model(self, model: str):
        self.generation_model = model

    def set_embedding_model(self, model: str, embeding_size: int = 1024):
        self.embedding_model = model
        self.embedding_size = embeding_size

    def process_text(self, text: str) -> str:
        if not text:
            return ""
        return text[: self.default_input_max_characters]

    def construct_prompt(self, prompt: str, role: str = "user") -> dict:
        return [{
            "role": role,
            "content": self.process_text(prompt)
        }]

    def generate_text(
        self,
        prompt: str,
        chat_history: list = None,
        max_tokens: int = None,
        temperature: float = None
    ) -> str:
        if not self.client:
            self.logger.error("Ollama client is not initialized.")
            return None

        if not self.generation_model:
            self.logger.error("Generation model is not set for Ollama.")
            return None

        # messages = chat_history.copy() if chat_history else []
        # messages.extend(self.construct_prompt(prompt, role="user"))

        try:
            response = self.client.chat(
                model=self.generation_model,
                messages=prompt,
                options={
                    "num_predict": max_tokens or self.default_output_max_tokens,
                    "temperature": temperature or self.default_temperature,
                }
            )

            if not response or "message" not in response or not response["message"]["content"]:
                self.logger.error("Empty response received from Ollama.")
                return None

            return response["message"]["content"].strip()

        except Exception as e:
            self.logger.error(f"Error during Ollama text generation: {e}")
            return None

    def generate_embedding(self, text: str, document_type: str = None) -> list:
        if not self.client:
            self.logger.error("Ollama client is not initialized.")
            return None

        if not self.embedding_model:
            self.logger.error("Ollama embedding model is not set.")
            return None

        try:
            processed_text = self.process_text(text)

            # Primary: Ollama SDK v0.3+ embed method
            response = self.client.embed(
                model=self.embedding_model,
                input=processed_text
            )
 
            if response and "embeddings" in response and len(response["embeddings"]) > 0:
                print("Embedding response received from Ollama.")
                return response["embeddings"][0]

            # Fallback: Ollama SDK embeddings legacy call
            elif hasattr(self.client, "embeddings"):
                response = self.client.embeddings(
                    model=self.embedding_model,
                    prompt=processed_text
                )
                if response and "embedding" in response:
                    print("Fallback: Ollama SDK embeddings legacy call")
                    return response["embedding"]

            self.logger.error("Empty embedding response returned by Ollama.")
            return None

        except Exception as e:
            self.logger.error(f"Error while generating embedding with Ollama ({self.embedding_model}): {e}")
            return None