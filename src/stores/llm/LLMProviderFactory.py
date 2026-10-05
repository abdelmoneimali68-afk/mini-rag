from .LLMEnum import LLMEnum
from .providers import OpenAIProvider, CohereProvider


class LLMProviderFactory:

    def __init__(self, config: dict):
        self.config = config


    def create(self, provider_type: str):

        if provider_type == LLMEnum.OPENAI.value:
            return OpenAIProvider(
                api_key=self.config.OPENAI_API_KEY,
                api_url=self.config.OPENAI_API_URL,
                default_output_max_tokens=self.config.GENERATION_DEFAULT_MAX_TOKENS,
                default_input_max_characters=self.config.INPUT_DEFAULT_MAX_CHARACTERS,
                default_temperature=self.config.GENERATION_DEFAULT_TEMPERATURE
            )

        if provider_type == LLMEnum.COHERE.value:
            return CohereProvider(
                api_key=self.config.COHERE_API_key,
                default_output_max_tokens=self.config.GENERATION_DEFAULT_MAX_TOKENS,
                default_input_max_characters=self.config.INPUT_DEFAULT_MAX_CHARACTERS,
                default_temperature=self.config.GENERATION_DEFAULT_TEMPERATURE
            )

        if provider_type == LLMEnum.OLLAMA.value:
            from .providers.OllamaProvider import OllamaProvider
            return OllamaProvider(
                api_url=self.config.OPENAI_API_URL,
                default_output_max_tokens=self.config.GENERATION_DEFAULT_MAX_TOKENS,
                default_input_max_characters=self.config.INPUT_DEFAULT_MAX_CHARACTERS,
                default_temperature=self.config.GENERATION_DEFAULT_TEMPERATURE
            )

        return None
