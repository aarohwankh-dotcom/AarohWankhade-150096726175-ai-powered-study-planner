"""Gemini API client handling BYOK (Bring Your Own Key) in session memory."""
import json
import logging
from typing import Dict, Any, Optional
from config import GEMINI_DEFAULT_MODEL

logger = logging.getLogger(__name__)

class GeminiAPIError(Exception):
    """Exception raised for Gemini API integration failures."""
    pass

class GeminiClient:
    """Ephemeral Gemini client that operates in session memory without DB persistence."""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key.strip() if api_key else None
        self._client = None
        if self.api_key:
            self._init_sdk_client()

    def _init_sdk_client(self):
        """Initializes the google-genai client."""
        try:
            from google import genai
            self._client = genai.Client(api_key=self.api_key)
        except Exception as e:
            logger.error("Failed to initialize google-genai client: %s", e)
            self._client = None

    @property
    def is_configured(self) -> bool:
        """Checks if a valid API key has been supplied."""
        return bool(self.api_key and len(self.api_key) > 10)

    def generate_json_response(self, prompt: str, system_instruction: Optional[str] = None) -> Dict[str, Any]:
        """Calls Gemini with instructions for structured JSON response."""
        if not self.is_configured:
            raise GeminiAPIError("Gemini API key is not configured. Please enter your API key in Settings.")

        try:
            from google import genai
            from google.genai import types

            client = self._client or genai.Client(api_key=self.api_key)

            config = types.GenerateContentConfig(
                temperature=0.3,
                response_mime_type="application/json",
            )
            if system_instruction:
                config.system_instruction = system_instruction

            response = client.models.generate_content(
                model=GEMINI_DEFAULT_MODEL,
                contents=prompt,
                config=config,
            )

            text_output = response.text.strip()
            # Clean possible markdown fence if present
            if text_output.startswith("```json"):
                text_output = text_output[7:]
            if text_output.endswith("```"):
                text_output = text_output[:-3]

            return json.loads(text_output.strip())

        except json.JSONDecodeError as jde:
            logger.error("Failed to parse Gemini JSON response: %s", jde)
            raise GeminiAPIError("Received malformed JSON from Gemini model.")
        except Exception as e:
            error_str = str(e).lower()
            logger.error("Gemini API request failed: %s", e)
            if "api key" in error_str or "unauthenticated" in error_str or "permission_denied" in error_str:
                raise GeminiAPIError("Invalid Gemini API key or authentication failure. Please check your key in Settings.")
            elif "quota" in error_str or "rate" in error_str or "resource_exhausted" in error_str:
                raise GeminiAPIError("Gemini API rate limit or quota exceeded. Please try again in a few moments.")
            else:
                raise GeminiAPIError(f"Gemini API request failed: {str(e)}")
