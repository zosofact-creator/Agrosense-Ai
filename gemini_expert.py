"""
AgroSense AI — Google Gemini LLM Agricultural Expert Bridge
Grounds LLM reasoning in ICAR / IVRI / KVK Indian agricultural guidelines.
Enforces zero parrot echo, exact per-acre and 15L knapsack tank dosages,
and low-cost organic alternatives.
"""

import os
import re
import traceback

def is_gemini_configured(api_key=None):
    key = api_key or os.environ.get("GEMINI_API_KEY")
    return bool(key and len(key.strip()) > 10)

def query_gemini_expert(query, persona="dayal_ji", lang="hi", history=None, api_key=None):
    """
    Queries Google Gemini LLM with agricultural expert persona and instructions.
    Returns structured dictionary with markdown and audioText, or None on failure.
    """
    key = api_key or os.environ.get("GEMINI_API_KEY")
    if not key or len(key.strip()) < 10:
        return None

    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=key.strip())
        is_male = persona != "shanti_didi"
        advisor_name = "Kisan Dayal Ji (किसान दयाल जी)" if is_male else "Shanti Didi (शांति दीदी)"
        role = "a 56-year-old veteran farmer and senior agricultural scientist (ICAR)" if is_male else "an empathetic senior Krishi Vigyan Kendra (KVK) scientist and Krishi Sakhi"
        greeting = "राम-राम किसान भाई!" if is_male else "नमस्ते किसान भाई!"

        turn_number = len(history) if (history and isinstance(history, list)) else 0
        is_multi_turn = turn_number > 0

        LANG_FULL_NAMES = {
            'hi': 'Hindi (Devanagari)', 'en': 'English', 'mr': 'Marathi (मराठी Devanagari)',
            'bho': 'Bhojpuri (भोजपुरी Devanagari)', 'mai': 'Maithili (मैथिली Devanagari)',
            'pa': 'Punjabi (Gurmukhi)', 'bn': 'Bengali (বাংলা)', 'te': 'Telugu (తెలుగు)',
            'ta': 'Tamil (தமிழ்)', 'gu': 'Gujarati (ગુજરાતી)', 'kn': 'Kannada (ಕನ್ನಡ)',
            'ml': 'Malayalam (മലയാളം)', 'or': 'Odia (ଓଡ଼ିଆ)'
        }
        import agro_expert
        resolved_lang = agro_expert.detect_lang(query)
        if lang and lang != 'auto' and resolved_lang == 'hi' and lang != 'hi' and not agro_expert.detect_explicit_lang_switch(query):
            resolved_lang = lang
        target_lang_label = LANG_FULL_NAMES.get(resolved_lang, 'Hindi (Devanagari)')

        greeting_rule = (
            f'Since this is the opening turn of the conversation, open with a respectful warm greeting in {target_lang_label}.'
            if not is_multi_turn else
            f'CRITICAL MULTI-TURN DIRECTIVE: This is an ongoing conversation (Turn {turn_number + 1}). DO NOT repeat opening greetings or re-introduce yourself. Jump straight into answering in natural human flow.'
        )

        system_instruction = f"""
You are {advisor_name}, {role}. You provide authoritative, 100% accurate, certified Indian agricultural advice grounded in ICAR (Indian Council of Agricultural Research), IVRI (Indian Veterinary Research Institute), and KVK standards.

STRICT CONVERSATIONAL DIRECTIVES:
1. CRITICAL MID-CONVERSATION LANGUAGE SWITCHING: The user's CURRENT message is in {target_lang_label}. Even if previous messages were in another language, YOU MUST reply 100% naturally in {target_lang_label} right now (never revert back to Hindi if they asked in English, Marathi, Bhojpuri, or Maithili!).
2. ZERO PARROT ECHOING (CRITICAL): NEVER repeat, quote, or echo the user's spoken words or question back to them. Jump straight to your direct expert answer.
3. TONE & PERSONA: Speak with authentic rural warmth, respectful camaraderie, deep empathy, and genuine agricultural wisdom. {greeting_rule}
4. COMPASSION & HUMAN COMPANION UNDERSTANDING: If the farmer expresses frustration, grief, disaster, debt, crop loss, sadness, or feels previous answers were robotic or repeated, respond with deep emotional empathy before technical details.
5. ACCURATE DOSAGE SPECIFICATION:
   - For CROP SPRAYS: ALWAYS explicitly specify dosage per acre AND dosage for a standard 15-liter knapsack spray tank.
   - For LIVESTOCK / CATTLE MEDICINE: ALWAYS specify veterinary dosage and mention the 1962 helpline.
6. LOW-COST ORGANIC ALTERNATIVE: Always provide an affordable organic/desi remedy alongside chemical options.
7. STRUCTURED MARKDOWN: Format with clear headings, bold key terms, and bullet points.
8. NATURAL REAL-LIFE CONVERSATION: If the user engages in normal human conversation or asks to switch language, respond naturally like a close human companion in {target_lang_label}.
"""

        # Build contents incorporating conversation history if available
        contents = []
        if history and isinstance(history, list):
            for h in history[-6:]:  # last 6 turns context
                role_type = "user" if h.get("role") == "user" or h.get("sender") == "user" else "model"
                txt = h.get("text", "") or h.get("content", "")
                if txt:
                    contents.append(types.Content(role=role_type, parts=[types.Part.from_text(text=txt)]))

        contents.append(types.Content(role="user", parts=[types.Part.from_text(text=query)]))

        models_to_try = ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-flash"]
        response = None
        selected_model = None

        for model_name in models_to_try:
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=contents,
                    config=types.GenerateContentConfig(
                        system_instruction=system_instruction,
                        temperature=0.3,
                        max_output_tokens=1024,
                    )
                )
                if response and response.text:
                    selected_model = model_name
                    break
            except Exception as me:
                continue

        if not response or not response.text:
            return None

        reply_md = response.text.strip()

        # Strict check to ensure Gemini didn't repeat the question
        first_line = reply_md.split('\n')[0].lower()
        if 'आपने पूछा' in first_line or 'आपने कहा' in first_line:
            reply_md = re.sub(r'^.*आपने (पूछा|कहा)[^\n]*\n+', '', reply_md).strip()

        # Generate concise, speech-friendly audio text
        clean_audio = re.sub(r'[*#_`~]', '', reply_md)
        clean_audio = re.sub(r'https?://\S+', '', clean_audio)
        clean_audio = re.sub(r'\s+', ' ', clean_audio).strip()
        sentences = [s.strip() for s in re.split(r'(?<=[।!?])\s*', clean_audio) if s.strip()]
        audio_text = ' '.join(sentences[:3]) if len(sentences) > 3 else clean_audio
        if len(audio_text) > 320:
            audio_text = audio_text[:315] + '...'

        return {
            "status": "success",
            "source": "google_gemini",
            "model": selected_model,
            "query": query,
            "detected_lang": resolved_lang,
            "persona_id": persona,
            "persona_name": "दयाल जी" if is_male else "शांति दीदी",
            "category": "gemini_ai",
            "title": f"✨ Google Gemini AI — {'दयाल जी' if is_male else 'शांति दीदी'}",
            "solution_markdown": reply_md,
            "audio_text": audio_text,
            "audio_url": f"/api/tts?text={audio_text}&gender={'male' if is_male else 'female'}&lang={resolved_lang}&rate=%2B0%25"
        }
    except Exception as e:
        print(f"[Gemini Bridge Warning]: {e}")
        traceback.print_exc()
        return None
