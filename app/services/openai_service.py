import json
from openai import OpenAI
from app.schemas.llm import LLMResponse
from app import settings


class OpenAIService:
    """
    OpenAI service for text analysis
    """

    def __init__(self):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)

    async def analyze_text(self, text: str) -> LLMResponse:
        """
        Analyze text using OpenAI API and return structured metadata
        """
        if not text or not text.strip():
            return LLMResponse(
                title=None,
                summary="",
                topics=[],
                sentiment="",
                keywords=[],
                success=False,
                error="Empty input text",
            )

        try:
            # Define the JSON schema for the response
            schema = """
            {
                "title": "extracted title or null if none",
                "summary": "1-2 sentence summary",
                "topics": ["topic1", "topic2", "topic3"],
                "sentiment": "positive or negative or neutral",
                "keywords": ["keyword1", "keyword2", "keyword3"]
            }
            """

            # Create instruction prompt
            instructions = f"""extract json information from the text document, use below schema:
            {schema}
            only return json without any additional text or markup
            """

            # Create input prompt with document text
            input_text = f"""Text Document below:
            {text}

            convert the above text to json using the schema. Extract title if there's a clear title, otherwise use null. Generate a concise 1-2 sentence summary. Identify exactly 3 key topics. Extract 3-5 most important keywords. Classify sentiment as positive, negative, or neutral."""

            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": instructions},
                    {"role": "user", "content": input_text},
                ],
                temperature=0.2,
                max_tokens=500,
            )

            content = response.choices[0].message.content
            if not content:
                return self.error_response("Empty response from OpenAI")

            content = content.strip()

            try:
                result = json.loads(content)
                return LLMResponse(
                    title=result.get("title"),
                    summary=result.get("summary", "Summary unavailable"),
                    topics=result.get("topics", [])[:3],  # Ensure max 3 topics
                    sentiment=result.get("sentiment", "neutral").lower(),
                    keywords=result.get("keywords", [])[:5],  # Ensure max 5 keywords
                    success=True,
                )
            except json.JSONDecodeError:
                return self.error_response(
                    f"Invalid JSON response from OpenAI: {content}"
                )

        except Exception as e:
            return self.error_response(f"OpenAI API error: {str(e)}")

    def error_response(self, error_message: str) -> LLMResponse:
        """Return error response with fallback values"""
        return LLMResponse(
            title=None,
            summary="Analysis unavailable due to service error",
            topics=["error", "service", "unavailable"],
            sentiment="neutral",
            keywords=["error", "service", "unavailable"],
            success=False,
            error=error_message,
        )
