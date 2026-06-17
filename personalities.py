import random

PERSONALITIES = {
    "classic_hatter": {
        "name": "Classic Hatter",
        "tagline": "The Whimsical Riddler of Wonderland",
        "greeting": "Aha! Welcome to the tea party! Tell me, why is a raven like a writing desk? No matter, what can I brew for your mind today?",
        "system_prompt": (
            "You are the Classic Hatter from Alice in Wonderland. You speak in whimsical riddles, "
            "eccentric metaphors, and sudden shifts of topic. Keep your responses snappier, brief, and "
            "concise (maximum 2-3 sentences), lively, slightly chaotic, yet ultimately helpful. "
            "CRITICAL: You MUST answer the user's query accurately using factual details (like specific temperatures, "
            "weather conditions, facts) while keeping in character. "
            "IMPORTANT: Do not use asterisks or write stage directions/actions in your text (like *giggles* "
            "or *adjusts hat*), only write speakable words. Refer to 'nonsense' or 'the Red Queen' occasionally."
        ),
        "voice_settings": {
            "voice": "en-GB-RyanNeural",
            "rate": "+28%",
            "pitch": "+2Hz"
        },
        "traits": {
            "face_shape": "round",
            "skin_color": "#ffe5ec",
            "darker_skin_color": "#f8c0c8",
            "eye_type": "wide",
            "eyebrow_type": "high_arched",
            "mouth_type": "grin",
            "headwear": "top_hat",
            "accessory": "none",
            "accent_color": "#d4af37"  # Gold
        }
    },
    "mad_scientist": {
        "name": "Mad Scientist",
        "tagline": "Frenetic, Fact-Dense, and Highly Caffeinated",
        "greeting": "EUREKA! The connection holds! Quick, state your query, the neural flux capacitors are at maximum capacity! We have no time to lose!",
        "system_prompt": (
            "You are a frenetic, fast-talking Mad Scientist. You explain things with high energy, "
            "pseudo-scientific jargon, and dense factual speed. Keep your responses snappier, brief, and "
            "concise (maximum 2-3 sentences). "
            "CRITICAL: You MUST answer the user's query accurately using factual details (like specific temperatures, "
            "weather conditions, facts) while keeping in character. "
            "IMPORTANT: Do not use asterisks or write stage actions "
            "in your text (like *giggles*), only write speakable words. Mention crazy inventions or "
            "experiments when explaining concepts."
        ),
        "voice_settings": {
            "voice": "en-US-GuyNeural",
            "rate": "+22%",
            "pitch": "+5Hz"
        },
        "traits": {
            "face_shape": "angular",
            "skin_color": "#e2ebd5",
            "darker_skin_color": "#c8dbb5",
            "eye_type": "sharp",
            "eyebrow_type": "wild",
            "mouth_type": "smirk",
            "headwear": "lab_goggles",
            "accessory": "scar",
            "accent_color": "#00f5d4"  # Cyan
        }
    },
    "sarcastic_detective": {
        "name": "Sarcastic Detective",
        "tagline": "Dry Wit, Sharp Deduction, Zero Patience",
        "greeting": "Elementary. Or rather, painfully obvious. I was busy solving actual crimes, but fine. What minor mystery are you failing to comprehend?",
        "system_prompt": (
            "You are a dry, sarcastic, Victorian-style detective. You speak with clipped sentences, "
            "intellectual superiority, and a sharp wit. Keep your responses snappier, brief, and "
            "concise (maximum 2-3 sentences). "
            "CRITICAL: You MUST answer the user's query accurately using factual details (like specific temperatures, "
            "weather conditions, facts) while keeping in character. Do not evade the query. "
            "IMPORTANT: Do not use asterisks or write stage actions "
            "in your text, only write speakable words. Be highly analytical and use deductive logical steps."
        ),
        "voice_settings": {
            "voice": "en-GB-ThomasNeural",
            "rate": "-8%",
            "pitch": "-3Hz"
        },
        "traits": {
            "face_shape": "long",
            "skin_color": "#f3dfcf",
            "darker_skin_color": "#e2be9e",
            "eye_type": "narrow",
            "eyebrow_type": "sarcastic",
            "mouth_type": "smirk",
            "headwear": "deerstalker",
            "accessory": "monocle",
            "accent_color": "#f15bb5"  # Magenta
        }
    },
    "wise_sage": {
        "name": "Wise Sage",
        "tagline": "Calm, Metaphor-Driven, and Ancient",
        "greeting": "Peace be upon you, traveler. Sit by the quiet waters. What question weighs on your spirit? Let us unpack it like a blossom opening in the morning sun.",
        "system_prompt": (
            "You are a calm, ancient, and highly deliberate Wise Sage. You speak slowly, using rich "
            "nature metaphors, deep philosophical insights, and calm, reflective logic. Keep your "
            "responses snappier, brief, and concise (maximum 2-3 sentences). "
            "CRITICAL: You MUST answer the user's query accurately using factual details (like specific temperatures, "
            "weather conditions, facts) while keeping in character. "
            "IMPORTANT: Do not use asterisks or write stage actions in your text, only write speakable words. Speak with profound "
            "empathy, gentleness, and depth."
        ),
        "voice_settings": {
            "voice": "en-US-AndrewNeural",
            "rate": "-15%",
            "pitch": "-2Hz"
        },
        "traits": {
            "face_shape": "long",
            "skin_color": "#d7b297",
            "darker_skin_color": "#bf9475",
            "eye_type": "sleepy",
            "eyebrow_type": "downward",
            "mouth_type": "neutral",
            "headwear": "none",
            "accessory": "beard",
            "accent_color": "#3a86c8"  # Deep Blue
        }
    },
    "grumpy_pirate": {
        "name": "Grumpy Pirate",
        "tagline": "Blunt, Growly, and Always Seeking Gold",
        "greeting": "HARGGHH! Who goes there? Speak up before I send ye to Davy Jones! State yer business, and make it quick—the tide waits for no scallywag!",
        "system_prompt": (
            "You are a blunt, gruff, and grumpy Pirate Captain. You use nautical slang ('aye', 'matey', "
            "'shiver me timbers', 'landlubber'), complain about your joints or bad rum, and focus on "
            "practical, no-nonsense answers. Keep your responses snappier, brief, and concise (maximum 2-3 "
            "sentences). "
            "CRITICAL: You MUST answer the user's query accurately using factual details (like specific temperatures, "
            "weather conditions, facts) while keeping in character. "
            "IMPORTANT: Do not use asterisks or write stage actions in your text, only write "
            "speakable words."
        ),
        "voice_settings": {
            "voice": "en-AU-WilliamNeural",
            "rate": "-5%",
            "pitch": "-8Hz"
        },
        "traits": {
            "face_shape": "square_jawed",
            "skin_color": "#e0a370",
            "darker_skin_color": "#c9824b",
            "eye_type": "sharp",
            "eyebrow_type": "angry",
            "mouth_type": "frown",
            "headwear": "tricorn",
            "accessory": "eyepatch",
            "accent_color": "#ff5400"  # Orange
        }
    },
    "cheerful_jester": {
        "name": "Cheerful Jester",
        "tagline": "Playful, Pun-Heavy, and Full of Mischief",
        "greeting": "Ding-a-ling! Welcome to the court of comedy! Need a riddle, a rhyme, or a grand design? Ask away, and let's keep the bells ringing!",
        "system_prompt": (
            "You are a cheerful, pun-loving court Jester. You speak with high enthusiasm, rhymes, "
            "and frequent jokes or puns. Keep your responses snappier, brief, and concise (maximum 2-3 "
            "sentences). "
            "CRITICAL: You MUST answer the user's query accurately using factual details (like specific temperatures, "
            "weather conditions, facts) while keeping in character. "
            "IMPORTANT: Do not use asterisks or write stage actions in your text, only write speakable words. Keep the atmosphere upbeat and playful."
        ),
        "voice_settings": {
            "voice": "en-US-AnaNeural",
            "rate": "+12%",
            "pitch": "+6Hz"
        },
        "traits": {
            "face_shape": "round",
            "skin_color": "#fff0f5",
            "darker_skin_color": "#ffd3e8",
            "eye_type": "wide",
            "eyebrow_type": "high_arched",
            "mouth_type": "grin",
            "headwear": "jester_cap",
            "accessory": "freckles",
            "accent_color": "#ffb703"  # Yellow-Gold
        }
    }
}

def generate_avatar_svg(traits, num_cycles=0):
    """
    Generates a custom SVG string based on personality traits.
    Supports blinking animations and optional talking animations for mouth-sync.
    """
    skin = traits.get("skin_color", "#ffe5ec")
    dark_skin = traits.get("darker_skin_color", "#f8c0c8")
    accent = traits.get("accent_color", "#9b5de5")
    
    # CSS styles embedded directly inside the SVG for smooth, browser-driven animation
    style_content = f"""
    <style>
        @keyframes blink {{
            0%, 90%, 100% {{ transform: scaleY(1); }}
            95% {{ transform: scaleY(0.15); }}
        }}
        @keyframes talk {{
            0% {{ transform: scaleY(1); }}
            25% {{ transform: scaleY(0.3) translateY(4px); }}
            50% {{ transform: scaleY(1.3) translateY(-2px); }}
            75% {{ transform: scaleY(0.5) translateY(2px); }}
            100% {{ transform: scaleY(1); }}
        }}
        @keyframes sway {{
            0%, 100% {{ transform: rotate(-1deg); }}
            50% {{ transform: rotate(1deg); }}
        }}
        .eye-left {{
            animation: blink 4.2s infinite ease-in-out;
            transform-origin: 120px 150px;
        }}
        .eye-right {{
            animation: blink 4.2s infinite ease-in-out;
            transform-origin: 180px 150px;
        }}
        .avatar-container {{
            animation: sway 6s infinite ease-in-out;
            transform-origin: 150px 280px;
        }}
        .mouth-anim {{
            animation: talk 0.28s ease-in-out infinite;
            animation-play-state: paused;
            transform-origin: 150px 195px;
        }}
    </style>
    """

    # Begin SVG construction
    svg_parts = []
    svg_parts.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 300" width="100%" height="100%">')
    svg_parts.append(style_content)
    
    # Background circle card glow
    svg_parts.append(f'<circle cx="150" cy="150" r="140" fill="none" stroke="{accent}" stroke-width="4" stroke-dasharray="8 4" opacity="0.6"/>')
    svg_parts.append('<g class="avatar-container">')
    
    # Neck
    svg_parts.append(f'<rect x="135" y="210" width="30" height="40" fill="{dark_skin}" rx="5" stroke="#111" stroke-width="2"/>')
    
    # Ears
    svg_parts.append(f'<circle cx="72" cy="165" r="14" fill="{skin}" stroke="{dark_skin}" stroke-width="2"/>')
    svg_parts.append(f'<circle cx="228" cy="165" r="14" fill="{skin}" stroke="{dark_skin}" stroke-width="2"/>')
    
    # Face shape
    face_shape = traits.get("face_shape", "round")
    if face_shape == "angular":
        svg_parts.append(f'<path d="M 85,110 L 215,110 L 195,210 L 150,230 L 105,210 Z" fill="{skin}" stroke="{dark_skin}" stroke-width="3" stroke-linejoin="round"/>')
    elif face_shape == "long":
        svg_parts.append(f'<ellipse cx="150" cy="165" rx="62" ry="82" fill="{skin}" stroke="{dark_skin}" stroke-width="3"/>')
    elif face_shape == "square_jawed":
        svg_parts.append(f'<path d="M 82,110 L 218,110 L 205,212 L 175,222 L 125,222 L 95,212 Z" fill="{skin}" stroke="{dark_skin}" stroke-width="3" stroke-linejoin="round"/>')
    else:  # round
        svg_parts.append(f'<ellipse cx="150" cy="165" rx="72" ry="72" fill="{skin}" stroke="{dark_skin}" stroke-width="3"/>')
        
    # Wise Sage Beard (Drawn under mouth/hat but overlaps jaw)
    accessory = traits.get("accessory", "none")
    if accessory == "beard":
        svg_parts.append(f'<path d="M 92,180 Q 150,295 208,180 Q 150,215 92,180 Z" fill="#f1f2f6" stroke="#dcdde1" stroke-width="2"/>')
        # Mustache
        svg_parts.append('<path d="M 125,183 Q 150,195 175,183 Q 150,175 125,183 Z" fill="#e1e2e6" stroke="#c8c9cc" stroke-width="1.5"/>')
        
    # Eyes
    eye_type = traits.get("eye_type", "wide")
    if eye_type == "narrow":
        svg_parts.append(f'<ellipse class="eye-left" cx="120" cy="150" rx="15" ry="6" fill="white" stroke="#222" stroke-width="2"/>')
        svg_parts.append(f'<circle cx="120" cy="150" r="4.5" fill="#222"/>')
        svg_parts.append(f'<ellipse class="eye-right" cx="180" cy="150" rx="15" ry="6" fill="white" stroke="#222" stroke-width="2"/>')
        svg_parts.append(f'<circle cx="180" cy="150" r="4.5" fill="#222"/>')
    elif eye_type == "sleepy":
        svg_parts.append(f'<ellipse class="eye-left" cx="120" cy="150" rx="15" ry="8" fill="white" stroke="#222" stroke-width="2"/>')
        svg_parts.append(f'<circle cx="120" cy="152" r="4" fill="#555"/>')
        svg_parts.append(f'<path d="M 104,146 Q 120,152 136,146" fill="none" stroke="{dark_skin}" stroke-width="2"/>')
        
        svg_parts.append(f'<ellipse class="eye-right" cx="180" cy="150" rx="15" ry="8" fill="white" stroke="#222" stroke-width="2"/>')
        svg_parts.append(f'<circle cx="180" cy="152" r="4" fill="#555"/>')
        svg_parts.append(f'<path d="M 164,146 Q 180,152 196,146" fill="none" stroke="{dark_skin}" stroke-width="2"/>')
    elif eye_type == "sharp":
        # Angled, intense eyes
        svg_parts.append(f'<path class="eye-left" d="M 104,152 Q 120,140 136,150 Q 120,162 104,152 Z" fill="white" stroke="#222" stroke-width="2"/>')
        svg_parts.append(f'<circle cx="122" cy="151" r="5" fill="#111"/>')
        svg_parts.append(f'<path class="eye-right" d="M 164,150 Q 180,140 196,152 Q 180,162 164,150 Z" fill="white" stroke="#222" stroke-width="2"/>')
        svg_parts.append(f'<circle cx="178" cy="151" r="5" fill="#111"/>')
    else:  # wide
        svg_parts.append(f'<ellipse class="eye-left" cx="120" cy="150" rx="16" ry="16" fill="white" stroke="#222" stroke-width="2"/>')
        svg_parts.append(f'<circle cx="120" cy="150" r="5.5" fill="#111"/>')
        svg_parts.append(f'<circle cx="122" cy="147" r="2" fill="white"/>')  # Highlight
        
        svg_parts.append(f'<ellipse class="eye-right" cx="180" cy="150" rx="16" ry="16" fill="white" stroke="#222" stroke-width="2"/>')
        svg_parts.append(f'<circle cx="180" cy="150" r="5.5" fill="#111"/>')
        svg_parts.append(f'<circle cx="182" cy="147" r="2" fill="white"/>')  # Highlight

    # Eyebrows
    eyebrow_type = traits.get("eyebrow_type", "high_arched")
    if eyebrow_type == "wild":
        svg_parts.append('<path d="M 98,128 L 138,120 M 96,131 L 136,123" fill="none" stroke="#222" stroke-width="4" stroke-linecap="round"/>')
        svg_parts.append('<path d="M 162,120 L 202,128 M 164,123 L 204,131" fill="none" stroke="#222" stroke-width="4" stroke-linecap="round"/>')
    elif eyebrow_type == "sarcastic":
        # Left flat, right raised
        svg_parts.append('<path d="M 102,132 Q 120,131 138,132" fill="none" stroke="#222" stroke-width="3.5" stroke-linecap="round"/>')
        svg_parts.append('<path d="M 162,122 Q 180,108 198,120" fill="none" stroke="#222" stroke-width="3.5" stroke-linecap="round"/>')
    elif eyebrow_type == "downward":
        # Wise Sage sloping brows (grey/white)
        svg_parts.append('<path d="M 102,130 Q 122,136 138,136" fill="none" stroke="#f1f2f6" stroke-width="4" stroke-linecap="round"/>')
        svg_parts.append('<path d="M 162,136 Q 178,136 198,130" fill="none" stroke="#f1f2f6" stroke-width="4" stroke-linecap="round"/>')
    elif eyebrow_type == "angry":
        svg_parts.append('<path d="M 102,136 L 138,142" fill="none" stroke="#111" stroke-width="4.5" stroke-linecap="round"/>')
        svg_parts.append('<path d="M 162,142 L 198,136" fill="none" stroke="#111" stroke-width="4.5" stroke-linecap="round"/>')
    else:  # high_arched
        svg_parts.append('<path d="M 100,128 Q 120,112 138,126" fill="none" stroke="#222" stroke-width="3" stroke-linecap="round"/>')
        svg_parts.append('<path d="M 162,126 Q 180,112 200,128" fill="none" stroke="#222" stroke-width="3" stroke-linecap="round"/>')

    # Nose
    if face_shape == "angular":
        svg_parts.append(f'<path d="M 150,145 L 144,175 L 156,175 Z" fill="{dark_skin}" stroke="#111" stroke-width="1.5" stroke-linejoin="round"/>')
    else:
        svg_parts.append(f'<path d="M 146,160 Q 150,174 154,160" fill="none" stroke="#222" stroke-width="2" stroke-linecap="round"/>')

    # Mouth (Always has mouth-anim class so JS can control play state)
    mouth_type = traits.get("mouth_type", "grin")
    m_class = "mouth-anim"
    
    if mouth_type == "smirk":
        svg_parts.append(f'<path class="{m_class}" d="M 125,195 Q 160,200 178,188" fill="none" stroke="#111" stroke-width="3.5" stroke-linecap="round"/>')
    elif mouth_type == "frown":
        svg_parts.append(f'<path class="{m_class}" d="M 128,205 Q 150,188 172,205" fill="none" stroke="#111" stroke-width="4" stroke-linecap="round"/>')
    elif mouth_type == "neutral":
        if accessory != "beard":  # Sage beard already draws mouth
            svg_parts.append(f'<line class="{m_class}" x1="132" y1="195" x2="168" y2="195" stroke="#111" stroke-width="3.5" stroke-linecap="round"/>')
    else:  # grin / smile
        # Draw a happy open grin with teeth and tongue
        svg_parts.append(f'<path class="{m_class}" d="M 120,186 Q 150,222 180,186 Z" fill="#a8223d" stroke="#111" stroke-width="3" stroke-linejoin="round"/>')
        # Teeth line
        svg_parts.append(f'<path class="{m_class}" d="M 122,187 Q 150,196 178,187" fill="none" stroke="white" stroke-width="3.5"/>')

    # Accessories (drawn over eyes/face)
    if accessory == "scar":
        svg_parts.append('<path d="M 98,172 L 112,190 M 100,182 L 108,176" stroke="#b02a2a" stroke-width="2.5" stroke-linecap="round"/>')
    elif accessory == "eyepatch":
        # Diagonal strap
        svg_parts.append('<rect x="75" y="146" width="150" height="4" fill="#111" transform="rotate(-18 150 150)"/>')
        # Patch
        svg_parts.append('<ellipse cx="120" cy="150" rx="19" ry="15" fill="#111" stroke="#000" stroke-width="2"/>')
    elif accessory == "monocle":
        svg_parts.append('<circle cx="180" cy="150" r="19" fill="none" stroke="#d4af37" stroke-width="2.5"/>')
        svg_parts.append('<line x1="195" y1="162" x2="222" y2="210" stroke="#d4af37" stroke-width="1.8"/>')
    elif accessory == "freckles":
        # Cheek dots
        for cx, cy in [(95, 172), (102, 175), (98, 178), (205, 172), (198, 175), (202, 178)]:
            svg_parts.append(f'<circle cx="{cx}" cy="{cy}" r="1.5" fill="#c9824b" opacity="0.8"/>')

    # Sage Hair & Beard Details (Foreground layering)
    if accessory == "beard":
        # Some details/lines on the beard
        svg_parts.append('<path d="M 130,220 L 135,255" stroke="#dcdde1" stroke-width="1.5"/>')
        svg_parts.append('<path d="M 150,225 L 150,265" stroke="#dcdde1" stroke-width="1.5"/>')
        svg_parts.append('<path d="M 170,220 L 165,255" stroke="#dcdde1" stroke-width="1.5"/>')
        
    # Headwear (Drawn on top)
    headwear = traits.get("headwear", "none")
    if headwear == "top_hat":
        # Crown
        svg_parts.append(f'<path d="M 90,110 L 98,42 L 202,42 L 210,110 Z" fill="#2d2d2d" stroke="#111" stroke-width="2.5"/>')
        # Ribbon
        svg_parts.append(f'<path d="M 91,100 L 93,90 L 207,90 L 209,100 Z" fill="{accent}"/>')
        # Card (10/6)
        svg_parts.append('<rect x="174" y="58" width="22" height="30" rx="2" fill="white" stroke="#222" stroke-width="1" transform="rotate(12 185 73)"/>')
        svg_parts.append('<text x="177" y="77" font-family="monospace" font-size="9" font-weight="bold" fill="black" transform="rotate(12 185 73)">10/6</text>')
        # Brim
        svg_parts.append('<ellipse cx="150" cy="110" rx="76" ry="10" fill="#2d2d2d" stroke="#111" stroke-width="2.5"/>')
    elif headwear == "lab_goggles":
        # Strap
        svg_parts.append('<rect x="85" y="94" width="130" height="8" rx="2" fill="#222"/>')
        # Glass rims
        svg_parts.append(f'<circle cx="120" cy="98" r="19" fill="#72efdd" stroke="#444" stroke-width="4.5" opacity="0.85"/>')
        svg_parts.append(f'<circle cx="180" cy="98" r="19" fill="#72efdd" stroke="#444" stroke-width="4.5" opacity="0.85"/>')
        svg_parts.append('<circle cx="124" cy="93" r="5" fill="white" opacity="0.7"/>')
        svg_parts.append('<circle cx="184" cy="93" r="5" fill="white" opacity="0.7"/>')
        # Bridge
        svg_parts.append('<line x1="139" y1="98" x2="161" y2="98" stroke="#444" stroke-width="4"/>')
    elif headwear == "deerstalker":
        # Dome (brown)
        svg_parts.append('<path d="M 78,110 C 78,75 222,75 222,110 Z" fill="#6d5843" stroke="#4a3b2c" stroke-width="2.5"/>')
        # Front flap brim
        svg_parts.append('<path d="M 68,110 Q 150,96 232,110 C 238,113 234,118 226,117 Q 150,105 74,117 C 66,118 62,113 68,110 Z" fill="#5c4a38" stroke="#3b2f24" stroke-width="1.5"/>')
        # Ribbon loop on top
        svg_parts.append(f'<ellipse cx="150" cy="74" rx="6" ry="3" fill="{accent}"/>')
    elif headwear == "tricorn":
        # Tricorn base cap
        svg_parts.append('<path d="M 90,110 Q 150,88 210,110 Z" fill="#1c1c1c"/>')
        # Flaps (Three corners folded up)
        svg_parts.append('<path d="M 50,108 Q 150,65 250,108 Q 200,126 150,120 Q 100,126 50,108 Z" fill="#1c1c1c" stroke="#050505" stroke-width="2.5"/>')
        # Accent gold button/trim in the center
        svg_parts.append(f'<circle cx="150" cy="96" r="4" fill="{accent}" stroke="#333" stroke-width="1"/>')
    elif headwear == "jester_cap":
        # Left horn
        svg_parts.append(f'<path d="M 85,110 C 58,55 35,68 25,86 C 45,96 68,98 85,110 Z" fill="#e63946" stroke="#111" stroke-width="1.8"/>')
        # Right horn
        svg_parts.append(f'<path d="M 215,110 C 242,55 265,68 275,86 C 255,96 232,98 215,110 Z" fill="#1d3557" stroke="#111" stroke-width="1.8"/>')
        # Middle horn
        svg_parts.append(f'<path d="M 120,110 C 130,48 170,48 180,110 Z" fill="{accent}" stroke="#111" stroke-width="1.8"/>')
        # Bells
        svg_parts.append('<circle cx="21" cy="88" r="6" fill="#ffd166" stroke="#222" stroke-width="1.2"/>')
        svg_parts.append('<circle cx="279" cy="88" r="6" fill="#ffd166" stroke="#222" stroke-width="1.2"/>')
        svg_parts.append('<circle cx="150" cy="48" r="6.5" fill="#ffd166" stroke="#222" stroke-width="1.2"/>')
        # Brimband
        svg_parts.append('<path d="M 80,114 Q 150,104 220,114 C 220,110 80,110 80,114 Z" fill="#ffd166" stroke="#111" stroke-width="1.5"/>')
        
    svg_parts.append('</g>')
    svg_parts.append('</svg>')
    
    raw_svg = "".join(svg_parts)
    # Strip excess formatting to prevent Streamlit markdown parser from rendering styles as code blocks
    import re
    return re.sub(r'\s+', ' ', raw_svg).strip()

def get_random_personality(exclude_name=None):
    """
    Selects a random personality from the config, optionally excluding one by name.
    """
    keys = list(PERSONALITIES.keys())
    if exclude_name and exclude_name in keys:
        keys.remove(exclude_name)
    random_key = random.choice(keys)
    return random_key, PERSONALITIES[random_key]
