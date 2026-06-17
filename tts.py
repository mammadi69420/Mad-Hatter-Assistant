import asyncio
import re
import io
import os
import tempfile
import concurrent.futures
from gtts import gTTS

def _map_voice_to_gtts(voice_name: str):
    """
    Maps an Edge TTS voice name to a gTTS language and TLD accent.
    """
    voice_lower = voice_name.lower()
    if "en-gb" in voice_lower:
        return "en", "co.uk"
    elif "en-au" in voice_lower:
        return "en", "com.au"
    elif "en-in" in voice_lower:
        return "en", "co.in"
    elif "en-ca" in voice_lower:
        return "en", "ca"
    elif "en-ie" in voice_lower:
        return "en", "ie"
    else:
        return "en", "com"

async def _generate_edge_tts_async(text: str, voice: str, rate: str, pitch: str) -> bytes:
    """
    Generates TTS using edge-tts asynchronously, utilizing a temp file to store output.
    """
    import edge_tts
    # We close the temp file handle immediately to avoid write locks on Windows
    temp_fd, temp_path = tempfile.mkstemp(suffix=".mp3")
    os.close(temp_fd)
    
    try:
        communicate = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
        await communicate.save(temp_path)
        with open(temp_path, "rb") as f:
            data = f.read()
        return data
    finally:
        try:
            if os.path.exists(temp_path):
                os.remove(temp_path)
        except Exception:
            pass

def clean_text_for_tts(text: str) -> str:
    """
    Cleans the response text by removing stage actions in asterisks or parentheses
    and other formatting symbols so they are not read out loud by the TTS.
    """
    # Remove actions inside parentheses (e.g. (sighs) or (adjusts hat))
    text = re.sub(r'\(.*?\)', '', text)
    
    # Remove stage actions inside asterisks (verbs like chuckles, giggles, sighs, etc.)
    # but keep emphasized words (like *harvest*, *cultivate*) intact.
    action_pattern = re.compile(
        r'\*(?:chuckles?|giggles?|sighs?|laughs?|adjusts?|wrings?|mumbles?|whispers?|coughs?|'
        r'clears?|screams?|shouts?|smiles?|grins?|frowns?|winks?|shrugs?|nods?|gasps?|yawns?|'
        r'adjusting|wringing|whispering|muttering|mutters?|shrugging|nodding|gasping|yawning)'
        r'(?:\s+[a-zA-Z\s]+)?\*', 
        re.IGNORECASE
    )
    text = action_pattern.sub('', text)
    
    # Remove any remaining asterisks/markdown indicators, but KEEP the text inside them
    text = text.replace('*', '').replace('_', '').replace('`', '')
    
    # Clean up spaces
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def generate_tts_bytes(text: str, voice_settings: dict) -> bytes:
    """
    Generates speech audio bytes from text based on voice settings.
    Falls back to gTTS if edge-tts fails.
    """
    voice = voice_settings.get("voice", "en-US-AvaNeural")
    rate = voice_settings.get("rate", "+0%")
    pitch = voice_settings.get("pitch", "+0Hz")
    
    # Clean text to prevent TTS failures on very long/empty strings and strip asterisks
    text = clean_text_for_tts(text)
    if not text:
        return b""
        
    try:
        # Check if an event loop is running in the current thread (common in Streamlit)
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            loop = None
            
        if loop and loop.is_running():
            # If a loop is already running, run the async work in a separate thread/executor
            with concurrent.futures.ThreadPoolExecutor() as pool:
                return pool.submit(asyncio.run, _generate_edge_tts_async(text, voice, rate, pitch)).result()
        else:
            return asyncio.run(_generate_edge_tts_async(text, voice, rate, pitch))
            
    except Exception as e:
        print(f"[TTS] Edge-TTS failed ({e}). Falling back to gTTS...")
        try:
            lang, tld = _map_voice_to_gtts(voice)
            # Synthesize with gTTS
            tts = gTTS(text=text, lang=lang, tld=tld)
            fp = io.BytesIO()
            tts.write_to_fp(fp)
            fp.seek(0)
            return fp.read()
        except Exception as gtts_err:
            print(f"[TTS] gTTS Fallback failed: {gtts_err}")
            # Raise exception so app.py can display user-friendly in-character error message
            raise gtts_err
