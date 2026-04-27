import os
import io
import base64
import json
import random
import asyncio
import edge_tts
import speech_recognition as sr
from dotenv import load_dotenv

import google.generativeai as genai
from ..ai_client import get_model, generate_with_retry, GEMINI_MODEL

# Fallback questions if AI is not available
FALLBACK_QUESTIONS = [
    "Could you tell me about yourself and your background?",
    "What are your key technical strengths?",
    "Can you describe a challenging technical project you worked on?",
    "Where do you see yourself in 5 years?",
    "What specific technologies are you most proficient in?",
    "Do you have any questions for us?"
]

class MockInterviewManager:
    def __init__(self):
        load_dotenv(override=True)
        self.api_key = os.getenv("GEMINI_API_KEY")

        print(f"DEBUG: Initializing MockInterviewManager. API Key Present: {bool(self.api_key)}")

        if self.api_key and "YOUR_GEMINI_API_KEY" not in self.api_key:
            try:
                genai.configure(api_key=self.api_key)
                self.model = genai.GenerativeModel(GEMINI_MODEL)
            except Exception as e:
                print(f"DEBUG: GenAI Configure Error: {e}")
                self.model = None
        else:
            print("DEBUG: No valid API key found.")
            self.model = None

        self.voice = "en-GB-RyanNeural"

    def transcribe_audio(self, audio_file_bytes):
        """Transcribes audio bytes to text using SpeechRecognition."""
        r = sr.Recognizer()
        try:
            with sr.AudioFile(io.BytesIO(audio_file_bytes)) as source:
                audio_data = r.record(source)
                text = r.recognize_google(audio_data)
                return text
        except sr.UnknownValueError:
            return ""
        except Exception as e:
            print(f"Transcription error: {e}")
            return ""

    def generate_response(self, history, resume_text, context="technical interview", focus_skill=None):
        """
        Generates the next interviewer question/comment.
        Strictly resume-based. Uses shared AI client with retry on quota errors.
        """
        if self.model:
            try:
                history_text = "\n".join([f"{x['role']}: {x['content']}" for x in history])

                parts = [
                    "You are a highly intelligent and professional AI Technical Interviewer.",
                    "You are conducting a resume-based interview with the candidate.",
                    f"CANDIDATE RESUME:\n{resume_text[:5000]}",
                    f"\nCONVERSATION HISTORY:\n{history_text}",
                    "\nINSTRUCTIONS:",
                ]

                if focus_skill:
                    parts.append(
                        f"CRITICAL: The candidate wants to practice questions on: {focus_skill}. "
                        f"Focus your technical questions around {focus_skill} as used in their resume."
                    )

                parts.extend([
                    "1. Respond naturally to the candidate's last answer. Acknowledge it briefly.",
                    "2. Ask your next technical question based strictly on their resume.",
                    "3. Do NOT ask generic 'tell me about yourself' unless it is the very first turn.",
                    "4. If the candidate gives a short answer, probe deeper.",
                    "5. Keep your response concise (max 3 sentences), spoken like a professional interviewer.",
                    "6. Do not use emojis or informal language.",
                ])

                return generate_with_retry("\n".join(parts), self.model)

            except Exception as e:
                err = str(e)
                if "429" in err or "quota" in err.lower():
                    print(f"[Interview] Quota exceeded, falling back to preset questions.")
                    return self._fallback_logic(history)
                print(f"GenAI Error in generate_response: {e}")
                return self._fallback_logic(history)
        else:
            return self._fallback_logic(history)

    def _fallback_logic(self, history):
        """Serve preset questions sequentially when AI is unavailable."""
        count = len([x for x in history if x['role'] == 'interviewer'])
        if count < len(FALLBACK_QUESTIONS):
            return FALLBACK_QUESTIONS[count]
        return "Thank you for your responses. That concludes the interview."

    async def text_to_speech_async(self, text):
        """Converts text to MP3 audio bytes using edge-tts neural voice."""
        try:
            communicate = edge_tts.Communicate(text, self.voice)
            mp3_fp = io.BytesIO()
            async for chunk in communicate.stream():
                if chunk["type"] == "audio":
                    mp3_fp.write(chunk["data"])
            mp3_fp.seek(0)
            return mp3_fp.read()
        except Exception as e:
            print(f"TTS Error: {e}")
            return None

    def generate_feedback(self, history):
        """Generate a structured post-interview performance report."""
        if self.model:
            try:
                transcript = "\n".join([f"{m['role'].upper()}: {m['content']}" for m in history])
                prompt = f"""
You are a professional AI interview evaluator. Analyze the following interview transcript and produce a structured performance report.

Transcript:
{transcript}

Respond strictly in the following format. Do not use emojis or decorative symbols. Use plain Markdown headers and bullet points only.

## OVERALL PERFORMANCE
A concise 2-3 sentence summary of the candidate's overall performance in the session.

## KEY STRENGTHS
- Strength 1
- Strength 2
- Strength 3

## AREAS TO IMPROVE
- Improvement area 1
- Improvement area 2
- Improvement area 3

## SCORES
- Communication: ?/10
- Technical Depth: ?/10
- Resume Alignment: ?/10

## FINAL SUGGESTION
A single, direct recommendation for the candidate's next steps. No filler. No praise padding.
"""
                return generate_with_retry(prompt, self.model)

            except Exception as e:
                err = str(e)
                if "429" in err or "quota" in err.lower():
                    return (
                        "## Feedback Unavailable\n\n"
                        "The AI service is temporarily rate-limited. "
                        "Please wait 1-2 minutes and try again."
                    )
                return f"Error generating feedback: {err}"

        return "Feedback unavailable. AI model not configured."
