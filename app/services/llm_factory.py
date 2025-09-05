from app.services.openai_service import OpenAIService
from app import settings


class LLMServiceFactory:
    """
    Factory class to create LLM service instances
    """

    @staticmethod
    def create_llm_service():
        """
        Create and return an LLM service instance based on configuration
        """
        if not settings.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY is required but not configured")

        return OpenAIService()
