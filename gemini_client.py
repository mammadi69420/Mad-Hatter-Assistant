import os
import json
from datetime import datetime
import pytz
import streamlit as st
from google import genai
from google.genai import types
from google.genai.errors import APIError

# Configurable model variables. Update these as newer models are released.
MODEL_FLASH = "gemini-2.5-flash"
MODEL_PRO = "gemini-2.5-pro"

# Free tier daily quotas for requests and virtual daily token limits
LIMITS = {
    MODEL_FLASH: {
        "requests": 20,       # Free tier limit for gemini-2.5-flash preview model
        "tokens": 1000000,
        "name": "Gemini 2.5 Flash"
    },
    MODEL_PRO: {
        "requests": 50,
        "tokens": 1000000,
        "name": "Gemini 2.5 Pro"
    }
}

USAGE_FILE = "token_usage.json"

def get_pacific_now():
    utc_now = datetime.now(pytz.utc)
    return utc_now.astimezone(pytz.timezone("US/Pacific"))

def load_usage_data():
    if os.path.exists(USAGE_FILE):
        try:
            with open(USAGE_FILE, "r") as f:
                data = json.load(f)
                # Check that all keys exist
                if "last_reset_date" not in data:
                    data["last_reset_date"] = get_pacific_now().strftime("%Y-%m-%d")
                for m in [MODEL_FLASH, MODEL_PRO]:
                    if m not in data:
                        data[m] = {"daily_requests": 0, "daily_tokens": 0, "total_requests": 0, "total_tokens": 0}
                return data
        except Exception:
            pass
            
    # Default data structure
    pacific_now = get_pacific_now()
    default_data = {
        "last_reset_date": pacific_now.strftime("%Y-%m-%d"),
        MODEL_FLASH: {"daily_requests": 0, "daily_tokens": 0, "total_requests": 0, "total_tokens": 0},
        MODEL_PRO: {"daily_requests": 0, "daily_tokens": 0, "total_requests": 0, "total_tokens": 0}
    }
    return default_data

def save_usage_data(data):
    try:
        with open(USAGE_FILE, "w") as f:
            json.dump(data, f, indent=4)
    except Exception as e:
        print(f"[GeminiClient] Save usage failed: {e}")

def get_model_limit(model_name: str, limit_type: str) -> int:
    """
    Returns the limit for a given model and type, checking dynamic parsed limits first.
    """
    data = load_usage_data()
    if "limits" in data and model_name in data["limits"] and limit_type in data["limits"][model_name]:
        val = data["limits"][model_name][limit_type]
        if val > 0:
            return val
    return LIMITS[model_name][limit_type]

def handle_quota_exceeded(error_msg: str, active_model: str):
    """
    Parses a 429 RESOURCE_EXHAUSTED error to detect custom quota limits and update local tracking.
    """
    import re
    limit_match = re.search(r'limit:\s*(\d+)', error_msg)
    if limit_match:
        parsed_limit = int(limit_match.group(1))
        if parsed_limit <= 0:
            parsed_limit = LIMITS[active_model]["requests"]
            
        is_daily = "requestsperday" in error_msg.lower() or "free_tier_requests" in error_msg.lower()
        
        data = load_usage_data()
        if "limits" not in data:
            data["limits"] = {}
        if active_model not in data["limits"]:
            data["limits"][active_model] = {}
            
        if is_daily:
            data["limits"][active_model]["requests"] = parsed_limit
            pacific_now = get_pacific_now()
            current_date_str = pacific_now.strftime("%Y-%m-%d")
            
            # Reset daily counts if date changed, then apply limit
            if data.get("last_reset_date") != current_date_str:
                data["last_reset_date"] = current_date_str
                for m in [MODEL_FLASH, MODEL_PRO]:
                    data[m]["daily_requests"] = 0
                    data[m]["daily_tokens"] = 0
                    
            data[active_model]["daily_requests"] = parsed_limit
            
        save_usage_data(data)

def update_usage_data(model_name: str, token_count: int):
    data = load_usage_data()
    pacific_now = get_pacific_now()
    current_date_str = pacific_now.strftime("%Y-%m-%d")
    
    # Quota resets at Midnight Pacific Time
    if data.get("last_reset_date") != current_date_str:
        data["last_reset_date"] = current_date_str
        for m in [MODEL_FLASH, MODEL_PRO]:
            data[m]["daily_requests"] = 0
            data[m]["daily_tokens"] = 0
            
    if model_name in data:
        data[model_name]["daily_requests"] += 1
        data[model_name]["daily_tokens"] += token_count
        data[model_name]["total_requests"] += 1
        data[model_name]["total_tokens"] += token_count
        
    save_usage_data(data)
    return data

class GeminiClient:
    def __init__(self, api_key: str = None):
        """
        Initializes the Gemini Client using the API key provided or from Streamlit secrets.
        """
        try:
            self.api_key = api_key or st.secrets.get("GEMINI_API_KEY")
        except Exception:
            self.api_key = api_key or None
            
        if not self.api_key:
            self.client = None
        else:
            try:
                self.client = genai.Client(api_key=self.api_key)
            except Exception as e:
                print(f"[Gemini] Client initialization failed: {e}")
                self.client = None

    def is_configured(self) -> bool:
        return self.client is not None

    def transcribe_audio(self, audio_bytes: bytes, mime_type: str = "audio/wav", use_pro_model: bool = False) -> str:
        """
        Transcribes audio bytes directly using Gemini's native audio understanding.
        """
        if not self.is_configured():
            raise ValueError("Gemini API key is missing. Please set it in your secrets.")

        model = MODEL_PRO if use_pro_model else MODEL_FLASH
        try:
            response = self.client.models.generate_content(
                model=model,
                contents=[
                    types.Part.from_bytes(data=audio_bytes, mime_type=mime_type),
                    "Transcribe this audio recording exactly. Do not add any commentary, explanations, or introductory text. Just output the transcription."
                ]
            )
            if response.usage_metadata:
                total_tokens = response.usage_metadata.total_token_count or 0
                update_usage_data(model, total_tokens)
            return response.text.strip() if response.text else ""
        except APIError as e:
            print(f"[Gemini] Audio transcription API error: {e}")
            try:
                handle_quota_exceeded(str(e), model)
            except Exception as q_err:
                print(f"[Gemini] Quota parse error: {q_err}")
            raise e
        except Exception as e:
            print(f"[Gemini] Audio transcription failed: {e}")
            raise e

    def generate_chat_response(
        self,
        messages: list,
        system_instruction: str,
        use_pro_model: bool = False,
        new_image_bytes: bytes = None,
        new_image_mime: str = None
    ) -> str:
        """
        Generates a response using the Gemini model.
        Supports full history preservation and optional multimodal image attachment on the latest turn.
        """
        if not self.is_configured():
            raise ValueError("Gemini API key is missing. Please set it in your secrets.")

        model = MODEL_PRO if use_pro_model else MODEL_FLASH
        
        # Format the chat history into the types.Content structure
        contents = []
        for i, msg in enumerate(messages):
            if msg["role"] == "system_event":
                continue
                
            role = "user" if msg["role"] == "user" else "model"
            parts = []
            
            # Add text if present
            if msg.get("content"):
                parts.append(types.Part.from_text(text=msg["content"]))
                
            # If this is the last message in history and we have an image attachment for it
            if i == len(messages) - 1 and msg["role"] == "user" and new_image_bytes:
                parts.append(types.Part.from_bytes(data=new_image_bytes, mime_type=new_image_mime))
                
            if parts:
                if contents and contents[-1].role == role:
                    contents[-1].parts.extend(parts)
                else:
                    contents.append(types.Content(role=role, parts=parts))

        try:
            try:
                # Enable Google Search grounding tool
                grounding_tool = types.Tool(
                    google_search=types.GoogleSearch()
                )
                config = types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=0.7,
                    tools=[grounding_tool]
                )
                response = self.client.models.generate_content(
                    model=model,
                    contents=contents,
                    config=config
                )
            except Exception as tool_err:
                print(f"[Gemini] Search grounding failed: {tool_err}. Falling back to standard call...")
                # Fallback standard call without search tools
                config = types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=0.7,
                )
                response = self.client.models.generate_content(
                    model=model,
                    contents=contents,
                    config=config
                )

            if response.usage_metadata:
                total_tokens = response.usage_metadata.total_token_count or 0
                update_usage_data(model, total_tokens)
            return response.text if response.text else "*(The Hatter remains silent...)*"
        except APIError as e:
            print(f"[Gemini] API Error: {e}")
            try:
                handle_quota_exceeded(str(e), model)
            except Exception as q_err:
                print(f"[Gemini] Quota parse error: {q_err}")
            raise e
        except Exception as e:
            print(f"[Gemini] Unexpected error during reply generation: {e}")
            raise e

    def generate_image(self, prompt: str) -> bytes:
        """
        Generates an image from a text prompt.
        Attempts to use the official Google Imagen 4 model (requires a paid plan on AI Studio),
        and automatically falls back to Pollinations AI on free plan/quota exhaustion.
        Returns the raw image bytes (JPEG).
        """
        # 1. Attempt Imagen 4
        if self.is_configured():
            try:
                response = self.client.models.generate_images(
                    model='imagen-4.0-generate-001',
                    prompt=prompt,
                    config=types.GenerateImagesConfig(
                        number_of_images=1,
                        output_mime_type='image/jpeg',
                        aspect_ratio="1:1"
                    )
                )
                if response.generated_images:
                    print("[GeminiClient] Image generated successfully using Imagen 4.")
                    return response.generated_images[0].image.image_bytes
            except Exception as e:
                print(f"[GeminiClient] Official Imagen 4 failed ({e}). Attempting free fallback...")
                
        # 2. Free Fallback via Pollinations AI
        try:
            import urllib.request
            import urllib.parse
            encoded_prompt = urllib.parse.quote(prompt)
            url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=512&height=512&nologo=true"
            req = urllib.request.Request(
                url, 
                headers={'User-Agent': 'Mozilla/5.0'}
            )
            with urllib.request.urlopen(req, timeout=15) as url_response:
                data = url_response.read()
                if data:
                    print("[GeminiClient] Image generated successfully using Pollinations AI fallback.")
                    return data
        except Exception as fallback_err:
            print(f"[GeminiClient] Fallback image generation failed: {fallback_err}")
            raise fallback_err
            
        return b""
