from llm.LLMInterface import LLMInterface
from openai import OpenAI
import logging
from LLMEnum import OpenAIEnums



class OpenAIProvider(LLMInterface):
    def __init__(self, api_key: str, api_url: str = None,
                 default_input_max_characters: int = 1000, default_output_max_tokens: int = 1000,
                 default_temperature: float = 0.1):
        self.client = OpenAI(api_key=api_key)
        self.generation_model = None
        self.embedding_model = None
        self.embedding_size = None
        self.api_url = api_url
        self.default_input_max_characters = default_input_max_characters
        self.default_output_max_tokens = default_output_max_tokens
        self.default_temperature = default_temperature
        self.client = OpenAI(api_key=api_key, api_base=api_url)

        self.logger = logging.getLogger(__name__)

    def set_generation_model(self, model: str):
        self.generation_model = model

    def set_embedding_model(self, model: str, embeding_size: int):
        self.embedding_model = model
        self.embedding_size = embeding_size

    def generate_text(self, prompt: str, chat_history: list=[], max_tokens: int = None, temperature: float = None) -> str:

        if not self.client:
            self.logger.error("OpenAI client is not initialized. Please provide a valid API key.")
            return None

        if not self.generation_model:
            self.logger.error("Generation model is not set. Please set the generation model before generating text.")
            return None

        chat_history.append(self.construct_prompt(prompt=prompt, role=OpenAIEnums.USER.value))

        response = self.client.chat.completions.create(
            model=self.generation_model,
            messages=chat_history,
            max_tokens=max_tokens or self.default_output_max_tokens,
            temperature=temperature or self.default_temperature
        )

        if not response or not response.choices or not len(response.choices[0]) or not response.choices[0].message.content:
            self.logger.error("The resposne of OpenAI is empty")
            self.logger.info(f"The resposne is {response}")
            return None

        return response.choices[0].message.content.strip()

    def process_text(self, text: str):
        return text[:self.default_input_max_characters].strip()

    def generate_embedding(self, text: str, document_type: str) -> list:

        if not self.client:
            self.logger.error("OpenAI client is not initialized. Please provide a valid API key.")
            return None

        if not self.embedding_model:
            self.logger.error("Embedding model is not set. Please set the embedding model before generating embeddings.")
            return None

        response = self.client.embeddings.create(
            model=self.embedding_model,
            input=text,
            dimensions=self.embedding_size
        )

        if not response or not response.data or not len(response.data[0]) or not response.data[0].embedding:
            self.logger.error("Error while embding with OpenAI enbding")
            return None

        return response.data[0].embedding

    def construct_prompt(self, prompt: str, role: str) -> str:
        return {
            "role":role,
            "content": self.process_text(prompt)
        }