"""
Official Google Gen AI SDK Client Wrapper.
Handles API key resolution, secure model calls, and error handling.
"""
from typing import Optional, Dict, Any
import os
from google import genai
from google.genai import types
from config.settings import GEMINI_API_KEY, GEMINI_MODEL
from src.ai.prompts import SYSTEM_ANALYST_PROMPT


def get_gemini_client(api_key: Optional[str] = None) -> Optional[genai.Client]:
    """
    Initialize and return a Google Gen AI Client.
    Prioritizes passed key, then Streamlit Cloud secrets, then environment variable GEMINI_API_KEY.
    """
    key = api_key
    if not key:
        try:
            import streamlit as st
            if hasattr(st, "secrets") and "GEMINI_API_KEY" in st.secrets:
                key = st.secrets["GEMINI_API_KEY"]
        except Exception:
            pass
    if not key:
        key = os.getenv("GEMINI_API_KEY") or GEMINI_API_KEY

    if not key or key.strip() == "" or "your_gemini_api_key" in key.lower():
        return None
    try:
        return genai.Client(api_key=key.strip())
    except Exception as e:
        print(f"Error initializing Gemini client: {e}")
        return None


def generate_analyst_response(
    prompt: str,
    api_key: Optional[str] = None,
    model_name: Optional[str] = None,
    system_instruction: str = SYSTEM_ANALYST_PROMPT,
    temperature: float = 0.2
) -> Dict[str, Any]:
    """
    Generate an analyst response via Gemini using official SDK.
    Returns a dict with 'success', 'content', and optional 'error'.
    """
    client = get_gemini_client(api_key)
    if not client:
        return {
            "success": False,
            "content": "",
            "error": "Gemini API key is not configured. Please enter your GEMINI_API_KEY in the sidebar or add it to the .env file."
        }

    model = model_name or os.getenv("GEMINI_MODEL") or GEMINI_MODEL
    try:
        config = types.GenerateContentConfig(
            system_instruction=system_instruction,
            temperature=temperature,
            max_output_tokens=2048,
        )
        response = client.models.generate_content(
            model=model,
            contents=prompt,
            config=config
        )
        return {
            "success": True,
            "content": response.text if response and response.text else "No response generated.",
            "error": None
        }
    except Exception as e:
        error_msg = str(e)
        if "API_KEY_INVALID" in error_msg or "400" in error_msg:
            user_error = "The provided Gemini API key appears invalid or expired. Please check your credentials in Google AI Studio."
        elif "RESOURCE_EXHAUSTED" in error_msg or "429" in error_msg:
            user_error = "Gemini API rate limit or quota exceeded. Please wait a moment before trying again."
        else:
            user_error = f"Gemini API error: {error_msg}"
        
        return {
            "success": False,
            "content": "",
            "error": user_error
        }

