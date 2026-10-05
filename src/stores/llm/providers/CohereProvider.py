from ..LLMInterface import LLMInterface
from ..LLMEnum import CohereEnums, DocumentTypeEnums
import cohere
import logging


class CohereProvider(LLMInterface):

    def __init__(self, api_key: str, api_url: str = None,
                     default_input_max_characters: int = 1000, default_output_max_tokens: int = 1000,
                     default_temperature: float = 0.1):
            self.client = cohere.ClientV2(api_key=api_key)
            self.generation_model = None
            self.embedding_model = None
            self.embedding_size = None
        
            self.default_input_max_characters = default_input_max_characters
            self.default_output_max_tokens = default_output_max_tokens
            self.default_temperature = default_temperature

            self.logger = logging.getLogger(__name__)

    def set_generation_model(self, model: str):
        self.generation_model = model

    def set_embedding_model(self, model: str, embeding_size: int):
        self.embedding_model = model
        self.embedding_size = embeding_size


    def generate_text(self, prompt: str, chat_history: list=[], max_tokens: int = None, temperature: float = None) -> str:

        if not self.client:
            self.logger.error("Cohere client is not initialized. Please provide a valid API key.")
            return None

        if not self.generation_model:
            self.logger.error("Generation model is not set for Cohere. Please set the generation model before generating text.")
            return None

        chat_history.append(self.construct_prompt(prompt=prompt, role=CohereEnums.USER.value))

        response = self.client.chat(
            model=self.generation_model,
            messages=self.process_text(prompt),
            chat_history= chat_history,
            max_tokens=max_tokens or self.default_output_max_tokens,
            temperature=temperature or self.default_temperature
        )

        if not response or not response.text:
            self.logger.error("The resposne of CoHere is empty")
            self.logger.info(f"The resposne is {response}")
            return None

        return response.text.strip()

    def process_text(self, text: str):
        # return text[:self.default_input_max_characters]
        return text[:10]


    def construct_prompt(self, prompt: str, role: str) -> str:
            return {
                "role":role,
                "text": self.process_text(prompt)
            }

    def generate_embedding(self, text: str, document_type: str) -> list:

        if not self.client:
            self.logger.error("Cohere client is not initialized. Please provide a valid API key.")
            return None

        if not self.embedding_model:
            self.logger.error("Cohere embedding model is not set. Please set the embedding model before generating embeddings.")
            return None
        input_type = CohereEnums.DOCUMENT.value

        if document_type == DocumentTypeEnums.QUERY.value:
             input_type = CohereEnums.QUERY.value 
             
        response = self.client.embed(
            model=self.embedding_model,
            texts=[self.process_text(text)],
            output_dimension=self.embedding_size,
            input_type=input_type,
            max_tokens=self.default_output_max_tokens,
            embedding_types=['float']
        )

        if not response or not response.embeddings or not response.embeddings.float_[0]:
            self.logger.error("Error while embding with Cohere enbding")
            return None

        return response.embeddings.float_[0]

