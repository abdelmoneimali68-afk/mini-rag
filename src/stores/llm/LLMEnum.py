from enum import Enum


class LLMEnum(Enum):
    OPENAI = "OPENAI"
    ANTHROPIC = "anthropic"
    COHERE = "COHERE"
    HUGGINGFACE = "huggingface"
    OLLAMA = "ollama"

class OpenAIEnums(Enum):
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"

class CohereEnums(Enum):
    SYSTEM = "SYSTEM"
    USER = "USER"
    ASSISTANT = "CHATBOT"

    DOCUMENT = "search_document"
    QUERY ="search_query"

class DocumentTypeEnums(Enum):
    DOCUMENT = "document"
    QUERY = "query"