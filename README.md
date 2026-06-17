# 🎩 Mad Hatter — Multi-Personality AI Assistant

Mad Hatter is a polished, production-ready Streamlit application that provides a responsive AI virtual assistant with multiple selectable personalities. Each personality features a distinct conversational style, custom voice settings, dynamic SVG-rendered faces (incorporating browser-driven blinking and talking animations), and shifting UI color accents.

The application leverages the new `google-genai` Python SDK for LLM generation, vision analysis, and audio understanding, alongside `edge-tts` for high-quality, neural voice synthesis.

---

## 🛠️ Features

*   **6 Distinct Personalities**:
    *   **Classic Hatter**: Whimsical, riddling tea-party energy (British accent).
    *   **Mad Scientist**: Frenetic, fact-dense, and exclamation-heavy (High speed, cyan accents).
    *   **Sarcastic Detective**: Dry wit, deductive logic, and Victorian vocabulary (Slow rate, monocle).
    *   **Wise Sage**: Calm, metaphor-driven, and ancient (Long beard, peaceful deep blue accent).
    *   **Grumpy Pirate**: Gruff, blunt, and full of nautical slang (Growly voice, eyepatch).
    *   **Cheerful Jester**: Playful, pun-heavy, and upbeat (High pitch, jester bells).
*   **Multimodal Input**: Supports text typing, microphone recording (processed using Gemini's native audio transcription), and vision inputs (live camera snapshots or local file uploads).
*   **Text-to-Speech (TTS) Autoplay**: Synthesizes and autoplays vocal responses matching the active persona's voice settings using Edge TTS, with automatic fallback to standard Google TTS (gTTS).
*   **Dynamic SVG Avatars**: 100% programmatically generated responsive SVG faces that react instantly to personality changes, featuring continuous blinking and synchronized talking mouth movements.
*   **Export Chats**: Download full session logs formatted in Markdown.
*   **Configurable Models**: Toggle between the high-efficiency `gemini-2.5-flash` model and the advanced reasoning `gemini-2.5-pro` model dynamically.

---

## 📁 File Structure

```
mad-hatter/
├── app.py                  # Main Streamlit application entrypoint & frontend
├── personalities.py        # Personality configurations & programmatic SVG generator
├── gemini_client.py        # Wraps the google-genai SDK (text, vision, audio transcription)
├── tts.py                  # Handles edge-tts voice synthesis with gTTS fallback
├── requirements.txt        # Package dependencies pinned for Streamlit Cloud
├── .streamlit/
│   ├── config.toml         # Streamlit UI configuration (custom dark styling)
│   └── secrets.toml.example# Example secrets configuration template
└── README.md               # Setup and deployment instructions
```

---

## 🚀 Setup & Local Installation

### 1. Clone the repository and navigate to the directory
```bash
cd mad-hatter
```

### 2. Set up a Virtual Environment
Create a local Python virtual environment to manage dependencies securely:
```bash
python -m venv venv
# On Windows (PowerShell/CMD)
.\venv\Scripts\activate
# On macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure your API Key
You will need a Gemini API Key. Get one for free from [Google AI Studio](https://aistudio.google.com/).
1. Navigate to the `.streamlit/` folder inside the project.
2. Copy `secrets.toml.example` to `secrets.toml`:
   ```bash
   cp .streamlit/secrets.toml.example .streamlit/secrets.toml
   ```
3. Open `secrets.toml` and insert your API key:
   ```toml
   GEMINI_API_KEY = "AIzaSy..."
   ```

### 5. Run the Application
Start the Streamlit development server locally:
```bash
streamlit run app.py
```
A browser tab will automatically open at `http://localhost:8501`.

---

## ☁️ Deployment on Streamlit Community Cloud

Deploying to **Streamlit Community Cloud** is straightforward and free:

1. **Host on GitHub**: Push your local repository to a public/private GitHub repository. Ensure `.streamlit/secrets.toml` is ignored by git (it is covered in the provided `.gitignore`).
2. **Deploy via Streamlit**:
    *   Sign in to [Streamlit Community Cloud](https://share.streamlit.io/).
    *   Click **New App**, select your GitHub repository, branch, and specify the main file path as `app.py` (or `mad-hatter/app.py` if kept in a subfolder).
3. **Configure Secrets**:
    *   Before deploying, go to the app's advanced settings and locate the **Secrets** textbox.
    *   Add your Gemini API key in the following format:
        ```toml
        GEMINI_API_KEY = "YOUR_REAL_API_KEY_HERE"
        ```
    *   Save settings and deploy. Streamlit Cloud will securely inject this secret into the environment.

> [!IMPORTANT]
> **Browser Permissions**: The voice recorder (microphone) and camera widget depend on browser permissions. When using the app via `localhost` or an HTTPS-secured deployed URL, ensure your browser has granted microphone and camera access. If blocked, these input widgets will display browser security notices.
