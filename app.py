import streamlit as st
import base64
import urllib.parse
from personalities import PERSONALITIES, generate_avatar_svg, get_random_personality
from gemini_client import GeminiClient
from tts import generate_tts_bytes
from streamlit_mic_recorder import mic_recorder

# Set page config first
st.set_page_config(
    page_title="Mad Hatter — AI Virtual Assistant",
    page_icon="🎩",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Helper to convert hex to rgb for CSS transparency
def hex_to_rgb(hex_str):
    hex_str = hex_str.lstrip('#')
    return f"{int(hex_str[0:2], 16)}, {int(hex_str[2:4], 16)}, {int(hex_str[4:6], 16)}"

import streamlit.components.v1 as components

# Render the avatar sidebar card inside a components.html iframe to ensure the audio player, SVG,
# and JS sync code are hosted in the same DOM context (bypassing cross-origin security and script stripping).
def render_avatar_card_iframe(active_personality, accent_color, accent_rgb):
    # Check if there is audio to autoplay
    audio_html = ""
    if st.session_state.get("latest_audio"):
        b64 = base64.b64encode(st.session_state.latest_audio).decode()
        audio_html = f'<audio id="autoplay-audio" autoplay src="data:audio/mp3;base64,{b64}" style="display:none;"></audio>'
        # Clear the state trigger so it doesn't replay on subsequent actions
        st.session_state.latest_audio = None
        
    svg_content = generate_avatar_svg(active_personality["traits"])
    
    html_code = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&family=Space+Grotesk:wght@400;500;700&display=swap" rel="stylesheet">
        <style>
            body {{
                margin: 0;
                padding: 12px;
                background: transparent;
                overflow: hidden;
                font-family: 'Outfit', sans-serif;
                color: #f1f2f6;
                box-sizing: border-box;
            }}
            .avatar-sidebar-card {{
                border: 2px solid {accent_color};
                border-radius: 24px;
                padding: 28px 20px 20px 20px;
                background: rgba(20, 15, 35, 0.75);
                backdrop-filter: blur(16px);
                box-shadow: 0 12px 40px rgba(0, 0, 0, 0.6), 0 0 30px rgba({accent_rgb}, 0.3);
                text-align: center;
                height: 330px;
                box-sizing: border-box;
                display: flex;
                flex-direction: column;
                align-items: center;
                justify-content: center;
                gap: 10px;
            }}
            .avatar-svg-container {{
                width: 170px;
                height: 170px;
                margin: 0 auto 4px auto;
                flex-shrink: 0;
            }}
            .avatar-svg-container svg {{
                width: 170px;
                height: 170px;
            }}
            .avatar-info-container {{
                width: 100%;
            }}
            h2 {{
                font-family: 'Space Grotesk', sans-serif;
                color: {accent_color};
                font-weight: 700;
                margin: 0 0 4px 0;
                font-size: 1.35em;
                white-space: nowrap;
                overflow: hidden;
                text-overflow: ellipsis;
                text-shadow: 0 0 12px rgba({accent_rgb}, 0.6);
            }}
            p {{
                margin: 0;
                font-size: 0.82em;
                color: #b0b0c8;
                font-style: italic;
                white-space: nowrap;
                overflow: hidden;
                text-overflow: ellipsis;
                letter-spacing: 0.3px;
            }}
            /* Only apply tiny-bubble styles when iframe is actually inside the 72px mobile clipping box */
            @media (max-width: 90px) {{
                body {{
                    padding: 0;
                    margin: 0;
                    overflow: hidden;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    background: transparent;
                }}
                .avatar-sidebar-card {{
                    width: 72px;
                    height: 72px;
                    padding: 0;
                    margin: 0;
                    background: transparent;
                    border: none;
                    box-shadow: none;
                    backdrop-filter: none;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    overflow: hidden;
                }}
                .avatar-svg-container {{
                    width: 64px;
                    height: 64px;
                    margin: 0;
                    flex-shrink: 0;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                }}
                .avatar-svg-container svg {{
                    width: 64px;
                    height: 64px;
                }}
                .avatar-info-container {{
                    display: none;
                }}
            }}
        </style>
    </head>
    <body>
        <div class="avatar-sidebar-card">
            <div class="avatar-svg-container">
                {svg_content}
            </div>
            <div class="avatar-info-container">
                <h2>{active_personality["name"]}</h2>
                <p>{active_personality["tagline"]}</p>
            </div>
            {audio_html}
        </div>
        
        <script>
            (function() {{
                const audio = document.getElementById('autoplay-audio');
                const mouths = document.querySelectorAll('.avatar-container .mouth-anim');
                if (audio && mouths.length > 0) {{
                    const syncMouth = () => {{
                        const state = (!audio.paused && !audio.ended) ? 'running' : 'paused';
                        mouths.forEach(m => {{
                            m.style.animationPlayState = state;
                        }});
                    }};
                    
                    audio.addEventListener('play', syncMouth);
                    audio.addEventListener('pause', syncMouth);
                    audio.addEventListener('ended', syncMouth);
                    
                    // Periodic polling safeguard to catch playback status changes
                    const checkInterval = setInterval(syncMouth, 100);
                    audio.addEventListener('ended', () => clearInterval(checkInterval));
                    audio.addEventListener('pause', () => clearInterval(checkInterval));
                    
                    // Force play in case of browser autoplay policies
                    audio.play().catch(e => console.log("Autoplay waiting for user gesture:", e));
                    
                    syncMouth();
                }}
            }})();
        </script>
    </body>
    </html>
    """
    components.html(html_code, height=360, scrolling=False)

# Initialize session state variables
if "gemini_api_key" not in st.session_state:
    st.session_state.gemini_api_key = ""

if "messages" not in st.session_state:
    st.session_state.messages = []
    # Add initial greeting from the Classic Hatter
    st.session_state.messages.append({
        "role": "assistant",
        "content": PERSONALITIES["classic_hatter"]["greeting"],
        "personality": "classic_hatter",
        "autoplay_tts": True
    })

if "current_personality_key" not in st.session_state:
    st.session_state.current_personality_key = "classic_hatter"

if "camera_key" not in st.session_state:
    st.session_state.camera_key = 100

if "uploader_key" not in st.session_state:
    st.session_state.uploader_key = 200

if "mic_key" not in st.session_state:
    st.session_state.mic_key = 300

if "last_mic_result" not in st.session_state:
    st.session_state.last_mic_result = None

if "latest_audio" not in st.session_state:
    st.session_state.latest_audio = None

if "avatar_cycles" not in st.session_state:
    st.session_state.avatar_cycles = 0

if "use_pro_model" not in st.session_state:
    st.session_state.use_pro_model = False

if "mute_voice" not in st.session_state:
    st.session_state.mute_voice = False

# Initialize Gemini Client
# Priority: manually-entered session key OVERRIDES secrets.toml
# This lets the user swap keys mid-session without touching secrets.toml
try:
    secrets_key = st.secrets.get("GEMINI_API_KEY", "")
except Exception:
    secrets_key = ""
# Session key takes priority — if user entered one manually, use it
api_key = st.session_state.gemini_api_key or secrets_key
client = GeminiClient(api_key=api_key)

# ── Auto-detect API key changes and reset token quota ──────────────────────────
# Hash only the last 12 chars so we don't store the actual key in session state.
import hashlib, os as _os
_key_fingerprint = hashlib.sha256(api_key.encode()).hexdigest()[:16] if api_key else ""
if "api_key_fingerprint" not in st.session_state:
    st.session_state.api_key_fingerprint = _key_fingerprint
elif _key_fingerprint and st.session_state.api_key_fingerprint != _key_fingerprint:
    # Key has changed — wipe the local quota tracker so the new key starts fresh
    if _os.path.exists("token_usage.json"):
        try:
            _os.remove("token_usage.json")
        except Exception:
            pass
    st.session_state.api_key_fingerprint = _key_fingerprint
    st.toast("🔑 New API key detected — quota counter reset!", icon="✅")

# Fetch active personality details
active_key = st.session_state.current_personality_key
active_personality = PERSONALITIES[active_key]
accent_color = active_personality["traits"]["accent_color"]
accent_rgb = hex_to_rgb(accent_color)

# Emojis mapping for chat bubbles
EMOJI_MAPPING = {
    "classic_hatter": "🎩",
    "mad_scientist": "🧪",
    "sarcastic_detective": "🕵️",
    "wise_sage": "🧘",
    "grumpy_pirate": "🏴‍☠️",
    "cheerful_jester": "🃏"
}

# Custom CSS Injection for a premium, theme-shifting look
css_template = f"""
<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&family=Space+Grotesk:wght@400;500;700&display=swap" rel="stylesheet">
<style>
    /* Theme configuration */
    :root {{
        --accent-color: {accent_color};
        --accent-color-rgb: {accent_rgb};
    }}
    
    html, body, [class*="css"] {{
        font-family: 'Outfit', sans-serif;
    }}
    
    h1, h2, h3, h4, h5, h6 {{
        font-family: 'Space Grotesk', sans-serif;
        color: var(--accent-color) !important;
        font-weight: 700;
    }}

    .stApp {{
        background: radial-gradient(circle at 50% 50%, rgba({accent_rgb}, 0.08) 0%, #0d0a1b 100%);
        transition: background 1.5s ease-in-out;
    }}
    
    /* Sidebar styling overrides */
    section[data-testid="stSidebar"] {{
        background-color: #0d0a18 !important;
        border-right: 1px solid rgba({accent_rgb}, 0.2);
    }}
    
    /* Make the first column in the main layout sticky */
    div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:first-child {{
        align-self: flex-start !important;
        position: -webkit-sticky !important;
        position: sticky !important;
        top: 100px !important;
        z-index: 99 !important;
    }}
    
    div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:first-child > div {{
        overflow: visible !important;
    }}
    
    /* ── Mobile: Float avatar as a fixed circular bubble, give chat full width ── */
    @media (max-width: 768px) {{

        /* Remove avatar column from document flow entirely */
        div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:first-child {{
            position: fixed !important;
            top: 78px !important;
            right: 12px !important;
            width: 72px !important;
            height: 72px !important;
            min-width: 72px !important;
            max-width: 72px !important;
            z-index: 1000 !important;
            background: transparent !important;
            border: none !important;
            box-shadow: none !important;
            padding: 0 !important;
            margin: 0 !important;
            overflow: hidden !important;    /* Clips the 270px iframe to 72px */
        }}
        
        /* Clip every inner wrapper div inside the avatar column */
        div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:first-child > div,
        div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:first-child > div > div,
        div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:first-child > div > div > div {{
            width: 72px !important;
            height: 72px !important;
            max-height: 72px !important;
            overflow: hidden !important;
            padding: 0 !important;
            margin: 0 !important;
        }}

        /* Circular glowing bubble for the avatar iframe */
        div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:first-child iframe {{
            width: 72px !important;
            height: 72px !important;
            border-radius: 50% !important;
            box-shadow:
                0 4px 20px rgba(0, 0, 0, 0.6),
                0 0 14px rgba({accent_rgb}, 0.5) !important;
            border: 2.5px solid var(--accent-color) !important;
            overflow: hidden !important;
            display: block !important;
        }}

        /* Chat column takes the full width */
        div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:last-child {{
            width: 100% !important;
            flex: 1 1 100% !important;
            min-width: 100% !important;
            padding: 0 !important;
            margin: 0 !important;
        }}

        /* Push chat content left so it's not hidden behind the avatar bubble */
        div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:last-child > div {{
            padding-right: 88px !important;
        }}

        /* Compact chat bubbles on mobile */
        .chat-bubble-user, .chat-bubble-assistant {{
            max-width: 90% !important;
            padding: 10px 14px !important;
            font-size: 0.88em !important;
        }}

        /* Wider sidebar on mobile */
        section[data-testid="stSidebar"] {{
            width: 88vw !important;
            max-width: 320px !important;
        }}
    }}
    
    /* Avatar sidebar glowing card */
    .avatar-sidebar-card {{
        border: 2px solid var(--accent-color);
        border-radius: 24px;
        padding: 24px;
        background: rgba(20, 15, 35, 0.7);
        backdrop-filter: blur(12px);
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.5), 0 0 20px rgba({accent_rgb}, 0.25);
        transition: border 1.5s ease-in-out, box-shadow 1.5s ease-in-out;
    }}
    
    /* Custom Chat Bubble Styles */
    .chat-bubble-user {{
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 20px 20px 2px 20px;
        padding: 14px 20px;
        color: #f1f2f6;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.15);
        margin: 5px 0 15px auto;
        max-width: 80%;
        width: fit-content;
    }}
    
    .chat-bubble-assistant {{
        background: rgba({accent_rgb}, 0.08);
        border: 1px solid var(--accent-color);
        border-radius: 20px 20px 20px 2px;
        padding: 14px 20px;
        color: #f1f2f6;
        box-shadow: 0 4px 20px rgba({accent_rgb}, 0.1);
        margin: 5px auto 15px 0;
        max-width: 80%;
        width: fit-content;
    }}
    
    /* Styling Streamlit UI elements */
    .stChatInputContainer {{
        border: 1.5px solid var(--accent-color) !important;
        border-radius: 16px !important;
        background-color: rgba(20, 15, 35, 0.8) !important;
        box-shadow: 0 4px 15px rgba({accent_rgb}, 0.15) !important;
    }}
    
    /* Hide default elements, preserving header toggle button */
    header[data-testid="stHeader"] {{
        visibility: visible !important;
        background: transparent !important;
    }}
    [data-testid="stAppDeployButton"] {{
        visibility: hidden !important;
    }}
    #MainMenu {{
        visibility: hidden !important;
    }}
    footer {{
        visibility: hidden !important;
    }}
</style>
"""
st.markdown(css_template, unsafe_allow_html=True)

# Helper function to process new user messages
def send_user_message(text, img_bytes, img_mime):
    if not text.strip() and not img_bytes:
        return
        
    # Append user message
    user_msg = {"role": "user", "content": text}
    if img_bytes:
        user_msg["has_image"] = True
        
    st.session_state.messages.append(user_msg)
    
    # Reset vision inputs to avoid sending the same image twice
    if img_bytes:
        st.session_state.camera_key += 1
        st.session_state.uploader_key += 1
        
    # (Mouth cycles will be computed once response text is generated below)
    pass
    
    # Generate assistant response
    p_key = st.session_state.current_personality_key
    pers = PERSONALITIES[p_key]
    
    loading_messages = [
        f"*{pers['name']} is adjusting their headwear...*",
        f"*{pers['name']} is consulting the tea leaves...*",
        f"*{pers['name']} is synthesizing a reply...*",
        f"*{pers['name']} is muttering to themselves...*"
    ]
    import random
    loading_text = random.choice(loading_messages)
    
    with st.spinner(loading_text):
        try:
            # Dynamic system instruction modification for image generation capability
            system_inst = pers["system_prompt"] + (
                "\n\nIMAGE GENERATION CAPABILITY: If the user explicitly asks you to generate, draw, paint, or create "
                "an image, picture, illustration, or painting, you MUST include the exact tag "
                "'[GENERATE_IMAGE: descriptive prompt]' in your response (where 'descriptive prompt' is a highly descriptive, "
                "detailed English prompt for an image generation model, e.g., '[GENERATE_IMAGE: a majestic lion sitting on "
                "a golden throne, digital art, high resolution]'). Put this tag at the very beginning of your response. "
                "You can then write your standard in-character response after the tag."
            )
            
            # Query LLM
            response_text = client.generate_chat_response(
                messages=st.session_state.messages,
                system_instruction=system_inst,
                use_pro_model=st.session_state.use_pro_model,
                new_image_bytes=img_bytes,
                new_image_mime=img_mime
            )
        except Exception as e:
            response_text = f"*(Wrings hands nervously)* Oh dear! A tear in the fabric of space-time (or just a minor connection issue) has disrupted my thoughts! (Details: {e})"
            
    # Parse image generation tag
    import re
    image_prompt_match = re.search(r'\[GENERATE_IMAGE:\s*(.*?)\]', response_text)
    generated_image_bytes = None
    if image_prompt_match:
        image_prompt = image_prompt_match.group(1).strip()
        response_text = re.sub(r'\[GENERATE_IMAGE:\s*.*?\]', '', response_text).strip()
        
        with st.spinner(f"Creating image: '{image_prompt}'... 🎨"):
            try:
                generated_image_bytes = client.generate_image(image_prompt)
            except Exception as img_err:
                st.error(f"Image generation failed: {img_err}")
                
    # Calculate cycle duration for mouth animation based on cleaned response text (if not muted)
    if not st.session_state.get("mute_voice", False):
        words = len(response_text.split())
        duration = max(1.2, words / 3.4)  # RyanNeural rate is +28%, about 3.4 words per second
        cycles = int(duration / 0.28)
        st.session_state.avatar_cycles = cycles
    else:
        st.session_state.avatar_cycles = 0

    # Synthesize TTS voice output based on cleaned response text (if not muted and not empty)
    audio_bytes = None
    if response_text and not st.session_state.get("mute_voice", False):
        with st.spinner("Synthesizing voice response... 🎙️"):
            try:
                audio_bytes = generate_tts_bytes(response_text, pers["voice_settings"])
            except Exception as e:
                print(f"[TTS Error] Synthesis failed: {e}")
            
    # Append assistant reply
    assistant_msg = {
        "role": "assistant",
        "content": response_text,
        "personality": p_key
    }
    
    if audio_bytes:
        st.session_state.latest_audio = audio_bytes
        assistant_msg["audio_bytes"] = audio_bytes
        
    if generated_image_bytes:
        assistant_msg["generated_image"] = generated_image_bytes
        
    st.session_state.messages.append(assistant_msg)
    st.rerun()

# Layout: Left Sidebar & Main Panel
# 1. Left Sidebar
with st.sidebar:
    st.markdown(f"<h1 style='text-align: center;'>🎩 Mad Hatter</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; font-style: italic;'>Multi-Personality AI Assistant</p>", unsafe_allow_html=True)
    st.markdown("---")

    # Personality selector
    st.markdown("### Choose Persona")
    p_keys = list(PERSONALITIES.keys())
    p_names = [PERSONALITIES[k]["name"] for k in p_keys]
    current_index = p_keys.index(st.session_state.current_personality_key)
    
    selected_name = st.selectbox(
        "Active Persona",
        p_names,
        index=current_index,
        label_visibility="collapsed"
    )
    
    # Handle selectbox switches
    new_key = p_keys[p_names.index(selected_name)]
    if new_key != st.session_state.current_personality_key:
        st.session_state.current_personality_key = new_key
        st.session_state.messages.append({
            "role": "system_event",
            "content": f"Switched to {PERSONALITIES[new_key]['name']}"
        })
        st.session_state.messages.append({
            "role": "assistant",
            "content": PERSONALITIES[new_key]["greeting"],
            "personality": new_key,
            "autoplay_tts": True
        })
        if not st.session_state.get("mute_voice", False):
            st.session_state.latest_audio = generate_tts_bytes(
                PERSONALITIES[new_key]["greeting"],
                PERSONALITIES[new_key]["voice_settings"]
            )
            greeting_text = PERSONALITIES[new_key]["greeting"]
            words = len(greeting_text.split())
            st.session_state.avatar_cycles = int(max(1.2, words / 3.0) / 0.28)
        else:
            st.session_state.avatar_cycles = 0
        st.rerun()
        
    # Surprise Me Button
    if st.button("Surprise Me 🎲", use_container_width=True):
        rand_key, rand_pers = get_random_personality(exclude_name=st.session_state.current_personality_key)
        st.session_state.current_personality_key = rand_key
        st.session_state.messages.append({
            "role": "system_event",
            "content": f"Switched to {rand_pers['name']}"
        })
        st.session_state.messages.append({
            "role": "assistant",
            "content": rand_pers["greeting"],
            "personality": rand_key,
            "autoplay_tts": True
        })
        if not st.session_state.get("mute_voice", False):
            st.session_state.latest_audio = generate_tts_bytes(
                rand_pers["greeting"],
                rand_pers["voice_settings"]
            )
            greeting_text = rand_pers["greeting"]
            words = len(greeting_text.split())
            st.session_state.avatar_cycles = int(max(1.2, words / 3.0) / 0.28)
        else:
            st.session_state.avatar_cycles = 0
        st.rerun()
        
    st.markdown("---")
    
    # Model configuration toggle
    st.markdown("### Settings")
    st.session_state.use_pro_model = st.toggle(
        "🧠 Toggle Pro Mode (Gemini 2.5 Pro)",
        value=st.session_state.use_pro_model,
        help="Switch between standard Flash model (fastest) and Pro model (maximum reasoning)."
    )
    st.session_state.mute_voice = st.toggle(
        "🔇 Mute Voice Output",
        value=st.session_state.mute_voice,
        help="When enabled, the assistant will not synthesize or autoplay voice lines."
    )
    
    st.markdown("---")
    
    # Multimodal Vision Inputs
    st.markdown("### Vision Input (Camera/Upload)")
    camera_photo = st.camera_input("Snapshot", key=f"cam_{st.session_state.camera_key}", label_visibility="collapsed")
    uploaded_file = st.file_uploader("Image Upload", type=["png", "jpg", "jpeg", "webp"], key=f"up_{st.session_state.uploader_key}", label_visibility="collapsed")
    
    # Store vision variables
    active_img_bytes = None
    active_img_mime = None
    if camera_photo:
        active_img_bytes = camera_photo.getvalue()
        active_img_mime = camera_photo.type
        st.image(camera_photo, caption="Captured Snapshot", width=120)
    elif uploaded_file:
        active_img_bytes = uploaded_file.getvalue()
        active_img_mime = uploaded_file.type
        st.image(uploaded_file, caption="Uploaded Image", width=120)
        
    if (camera_photo or uploaded_file) and st.button("Clear Attached Image ❌"):
        st.session_state.camera_key += 1
        st.session_state.uploader_key += 1
        st.rerun()
        
    st.markdown("---")
    
    # Voice Input via Recording
    st.markdown("### Voice Input (Microphone)")
    mic_result = mic_recorder(
        start_prompt="🎙️ Record Speech",
        stop_prompt="⏹️ Stop & Send",
        key=f"mic_{st.session_state.mic_key}",
        format="wav"
    )
    
    if mic_result and mic_result != st.session_state.last_mic_result:
        st.session_state.last_mic_result = mic_result
        audio_data = mic_result["bytes"]
        
        # Check API key first
        if not client.is_configured():
            st.error("API Key is missing! Set GEMINI_API_KEY in secrets.toml.")
        else:
            with st.spinner("Transcribing speech... 👂"):
                try:
                    transcribed_text = client.transcribe_audio(
                        audio_data, 
                        mime_type="audio/wav", 
                        use_pro_model=st.session_state.use_pro_model
                    )
                    if transcribed_text:
                        send_user_message(transcribed_text, active_img_bytes, active_img_mime)
                    else:
                        st.warning("No speech detected. Try again.")
                except Exception as e:
                    st.error(f"Failed to transcribe audio: {e}")
                    
    st.markdown("---")
    
    # Token counter
    from gemini_client import load_usage_data, get_model_limit, MODEL_FLASH, MODEL_PRO, LIMITS
    usage = load_usage_data()
    
    # Identify which model limits to display based on Pro Mode toggle
    active_model = MODEL_PRO if st.session_state.use_pro_model else MODEL_FLASH
    limits = {
        "requests": get_model_limit(active_model, "requests"),
        "tokens": get_model_limit(active_model, "tokens"),
        "name": LIMITS[active_model]["name"]
    }
    
    # Extract values for the active model
    daily_req = usage[active_model]["daily_requests"]
    daily_tok = usage[active_model]["daily_tokens"]
    total_tok = usage[active_model]["total_tokens"]
    
    # Quota computations
    rem_req = max(0, limits["requests"] - daily_req)
    rem_tok = max(0, limits["tokens"] - daily_tok)
    
    st.markdown("### 📊 API Quota & Usage")
    st.markdown(f"**Model:** `{limits['name']}`")
    
    # Daily requests display
    st.markdown(f"**Requests Consumed:** `{daily_req:,} / {limits['requests']:,}`")
    st.markdown(f"**Requests Remaining:** `{rem_req:,}`")
    req_denom = limits["requests"] if limits["requests"] > 0 else 1
    st.progress(min(1.0, daily_req / req_denom))
    
    # Daily tokens display
    st.markdown(f"**Tokens Consumed:** `{daily_tok:,} / {limits['tokens']:,}`")
    st.markdown(f"**Tokens Remaining:** `{rem_tok:,}`")
    tok_denom = limits["tokens"] if limits["tokens"] > 0 else 1
    st.progress(min(1.0, daily_tok / tok_denom))
    
    # Totals (Do not reset)
    st.markdown(f"**Lifetime Total Tokens:** `{total_tok:,}`")
    st.markdown("<p style='font-size: 0.85em; font-style: italic; color: #a1a1a1; margin-top: 10px;'>Daily limits reset at 12:00 AM Pacific Time (PT) / Midnight PT (Google AI Studio reset time).</p>", unsafe_allow_html=True)
    st.markdown("---")

    # Export and Clear transcripts
    st.markdown("### Actions")
    # Export function
    def get_markdown_transcript():
        transcript = f"# Mad Hatter Assistant — Chat Transcript\n\n"
        for m in st.session_state.messages:
            if m["role"] == "system_event":
                transcript += f"**[System Activity: {m['content']}]**\n\n"
            elif m["role"] == "user":
                transcript += f"**You:** {m['content']}\n\n"
            elif m["role"] == "assistant":
                p_name = PERSONALITIES.get(m.get("personality", ""), {}).get("name", "Assistant")
                transcript += f"**{p_name}:** {m['content']}\n\n"
        return transcript

    st.download_button(
        "Export Transcript 📄",
        data=get_markdown_transcript(),
        file_name="mad_hatter_transcript.md",
        mime="text/markdown",
        use_container_width=True
    )
    
    if st.button("Reset Token Quotas 🔄", use_container_width=True, type="secondary"):
        import os
        if os.path.exists("token_usage.json"):
            try:
                os.remove("token_usage.json")
            except Exception as e:
                st.error(f"Failed to reset token quotas: {e}")
        st.rerun()
        
    if st.button("Reset Chat History 🗑️", use_container_width=True, type="secondary"):
        st.session_state.messages = [{
            "role": "assistant",
            "content": active_personality["greeting"],
            "personality": active_key,
            "autoplay_tts": True
        }]
        if not st.session_state.get("mute_voice", False):
            st.session_state.latest_audio = generate_tts_bytes(
                active_personality["greeting"],
                active_personality["voice_settings"]
            )
            greeting_text = active_personality["greeting"]
            words = len(greeting_text.split())
            st.session_state.avatar_cycles = int(max(1.2, words / 3.0) / 0.28)
        else:
            st.session_state.avatar_cycles = 0
        st.session_state.camera_key += 1
        st.session_state.uploader_key += 1
        st.rerun()

    st.markdown("---")
    # ── Change API Key (at bottom of Actions for easy access when quota is exhausted) ──
    st.markdown("### 🔑 Change API Key")

    # Show which source/key is currently active
    if st.session_state.gemini_api_key:
        _active_display = "Session key"
        _masked = "..." + st.session_state.gemini_api_key[-6:]
    elif secrets_key:
        _active_display = "secrets.toml"
        _masked = "..." + secrets_key[-6:]
    else:
        _active_display = "None set"
        _masked = "—"

    if not client.is_configured():
        st.error("⚠️ No API key configured — enter one below.")
    else:
        st.markdown(
            f"<small style='color:#888'>Active: <b>{_active_display}</b> &nbsp;·&nbsp; "
            f"<code>{_masked}</code></small>",
            unsafe_allow_html=True
        )

    new_key_input = st.text_input(
        "New Gemini API Key",
        value="",
        type="password",
        placeholder="Paste your new key here...",
        key="new_api_key_input",
        label_visibility="collapsed",
        help="Get a key from https://aistudio.google.com/apikey"
    )
    if st.button("✅ Apply Key & Reset Quota", use_container_width=True, type="primary"):
        if new_key_input.strip():
            import os as _key_os
            st.session_state.gemini_api_key = new_key_input.strip()
            if _key_os.path.exists("token_usage.json"):
                try:
                    _key_os.remove("token_usage.json")
                except Exception:
                    pass
            st.toast("✅ New API key applied — quota reset!", icon="🔑")
            st.rerun()
        else:
            st.warning("Please paste a key first.")

    if st.session_state.gemini_api_key:
        if st.button("↩️ Revert to secrets.toml key", use_container_width=True, type="secondary"):
            import os as _rev_os
            st.session_state.gemini_api_key = ""
            if _rev_os.path.exists("token_usage.json"):
                try:
                    _rev_os.remove("token_usage.json")
                except Exception:
                    pass
            st.rerun()

# 2. Main Panel Layout: Split Columns — wider avatar column for desktop
main_col1, main_col2 = st.columns([1.4, 2])

with main_col1:
    # Render avatar sidebar card inside iframe to handle mouth sync dynamically with audio
    render_avatar_card_iframe(active_personality, accent_color, accent_rgb)

with main_col2:
    # Render Chat History
    chat_container = st.container()

    with chat_container:
        for message in st.session_state.messages:
            role = message["role"]
            
            if role == "system_event":
                # Display system activity dividers nicely
                st.markdown(
                    f"<div style='text-align: center; margin: 25px 0; color: #6d6d8d; font-size: 0.9em; letter-spacing: 1.5px; text-transform: uppercase;'>⚡ {message['content']} ⚡</div>",
                    unsafe_allow_html=True
                )
            elif role == "user":
                emoji = "👤"
                with st.chat_message("user", avatar=emoji):
                    st.markdown(
                        f"<div class='chat-bubble-user'>{message['content']}</div>",
                        unsafe_allow_html=True
                    )
            elif role == "assistant":
                p_key = message.get("personality", "classic_hatter")
                p_name = PERSONALITIES.get(p_key, {}).get("name", "Assistant")
                emoji = EMOJI_MAPPING.get(p_key, "🎩")
                
                with st.chat_message("assistant", avatar=emoji):
                    st.markdown(
                        f"<div class='chat-bubble-assistant'>{message['content']}</div>",
                        unsafe_allow_html=True
                    )
                    if message.get("generated_image"):
                        st.image(message["generated_image"], caption="Generated by Imagen 3 🎨", use_container_width=True)



# Chat Input field
user_text_input = st.chat_input("Pour your thoughts here...")

# Process user text input
if user_text_input:
    # Check API key configuration first
    if not client.is_configured():
        st.error("🔑 API Key is missing! Please configure GEMINI_API_KEY in your Streamlit secrets or environment.")
    else:
        send_user_message(user_text_input, active_img_bytes, active_img_mime)

# Reset talking avatar cycles at the end of execution to go idle on next user action
if st.session_state.get("avatar_cycles", 0) > 0:
    st.session_state.avatar_cycles = 0
