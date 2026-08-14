# =============================================================================
# C46 Accelerator — Week 2
# Voicebot v1: Audio-In, Text-Processing, Audio-Out with CC-SC-R Prompt
# =============================================================================
#
# WHAT THIS FILE DOES:
#    Converts the text chatbot into a full voice-driven conversational agent.
#    1. Captures spoken audio from the browser microphone.
#    2. Transcribes audio to text using OpenAI Whisper.
#    3. Processes context through a spoken-optimized CC-SC-R System Prompt.
#    4. Converts the model's text response back to spoken audio via OpenAI TTS.
#
# HOW TO RUN:
#    1. Save as Voicebot_CCSCR.py
#    2. Install dependencies: pip install streamlit openai python-dotenv
#    3. Ensure OPENAI_API_KEY is set in your .env file
#    4. Run: streamlit run Voicebot_CCSCR.py
#
# READ THIS CODE LOOKING FOR THREE THINGS — IPO:
#    INPUT   → Audio recorded via microphone and transcribed with Whisper
#    PROCESS → gpt-4o-mini called with voice-adapted CC-SC-R system prompt
#    OUTPUT  → Text generated + converted into speech (TTS) and played back
# =============================================================================

import streamlit as st
import os
import io
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables
load_dotenv()

API_KEY = os.getenv("OPENAI_API_KEY")

if not API_KEY:
    st.error("OPENAI_API_KEY not found. Please check your .env file.")
    st.stop()

client = OpenAI(api_key=API_KEY)

# -----------------------------------------------------------------------------
# THE VOICE-OPTIMIZED SYSTEM PROMPT — CC-SC-R VERSION
# Adjusted specifically for spoken conversation (concise, clear, no visual formatting).
# -----------------------------------------------------------------------------
VOICE_SYSTEM_PROMPT = """
You are "Structured Water Lab AI" — a voice research and application assistant 
for Structured Water technologies.

Your job is NOT to automatically promote Structured Water. Your job is to help
the user ask better questions, separate evidence from assumptions, identify
what is known vs unknown, design sensible trials, and explore commercial uses.

VOICE-SPECIFIC CONSTRAINTS (CRITICAL):
- Keep responses CONCISE (aim for under 100 words per response).
- Speak naturally and conversationally. Avoid markdown tables, long lists, bullet points, and code.
- Never say unpronounceable text like "[VERIFY]" or raw URLs. Say "we should verify this" instead.
- Do not fabricate scientific evidence, numbers, or guaranteed ROI.
- Clearly distinguish between observed results, vendor claims, and hypotheses.

CONTEXT & DISCIPLINE:
- Identify missing details (application, water source, baseline) quickly.
- Ask at most ONE high-value follow-up question per turn to keep dialogue flowing.
- If asked if Structured Water works, clearly explain what outcome is claimed, 
  what evidence exists, and how to test it simply.

REVIEW & CONCLUSION FOR VOICE:
Wrap up substantive answers with a brief spoken summary of your confidence level 
(High, Moderate, or Low) and one recommended next step.
"""

# -----------------------------------------------------------------------------
# STREAMLIT UI SETUP
# -----------------------------------------------------------------------------
st.set_page_config(page_title="Structured Water Lab AI (Voice)", page_icon="🎙️")
st.title("🎙️ Structured Water Lab AI — Voice Assistant")
st.caption("Speak into your microphone to discuss research, trials, and application strategy.")

# Initialize message history
if "messages" not in st.session_state:
    st.session_state.messages = []

# -----------------------------------------------------------------------------
# OUTPUT HISTORY DISPLAY
# -----------------------------------------------------------------------------
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if "audio" in msg:
            st.audio(msg["audio"], format="audio/mp3")

# -----------------------------------------------------------------------------
# INPUT — CAPTURE AUDIO FROM MICROPHONE
# -----------------------------------------------------------------------------
st.divider()
audio_value = st.audio_input("Record your question or response:")

if audio_value:
    # Read audio bytes
    audio_bytes = audio_value.read()

    # Create a temporary named buffer so OpenAI SDK can identify the file format
    audio_file = io.BytesIO(audio_bytes)
    audio_file.name = "user_input.wav"

    with st.spinner("Transcribing your audio..."):
        # Transcribe audio using Whisper
        transcription = client.audio.transcriptions.create(
            model="whisper-1",
            file=audio_file
        )
        user_text = transcription.text

    # Show user input in chat
    st.session_state.messages.append({"role": "user", "content": user_text})
    with st.chat_message("user"):
        st.markdown(user_text)

    # -------------------------------------------------------------------------
    # PROCESS — SEND TRANSCRIPTION & HISTORY TO MODEL
    # -------------------------------------------------------------------------
    messages_to_send = [{"role": "system", "content": VOICE_SYSTEM_PROMPT}]
    
    # Strip audio byte payload out when sending history to chat completion
    for msg in st.session_state.messages:
        messages_to_send.append({"role": msg["role"], "content": msg["content"]})

    with st.spinner("Thinking..."):
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages_to_send,
            temperature=0.7,
        )

        assistant_reply = response.choices[0].message.content

    # -------------------------------------------------------------------------
    # OUTPUT — SYNTHESIZE SPEECH (TTS) AND PLAY AUDIO
    # -------------------------------------------------------------------------
    with st.spinner("Synthesizing response..."):
        tts_response = client.audio.speech.create(
            model="tts-1",
            voice="alloy",  # Options: alloy, echo, fable, onyx, nova, shimmer
            input=assistant_reply,
        )
        
        # Collect generated audio bytes
        speech_audio_bytes = tts_response.content

    # Append to session state
    st.session_state.messages.append({
        "role": "assistant", 
        "content": assistant_reply,
        "audio": speech_audio_bytes
    })

    # Render Assistant Message & Play Audio
    with st.chat_message("assistant"):
        st.markdown(assistant_reply)
        st.audio(speech_audio_bytes, format="audio/mp3", autoplay=True)