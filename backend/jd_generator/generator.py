import os
import google.generativeai as genai
from dotenv import load_dotenv
from ..ai_client import get_model, generate_with_retry


def generate_job_description(title: str, company: str, skills: str, seniority: str) -> str:
    """Generates a perfectly aligned, highly professional Job Description."""
    try:
        model = get_model()
    except ValueError as e:
        return f"Configuration Error: {str(e)}"

    prompt = f"""
You are an expert technical recruiter and HR specialist.
Generate a highly professional, compelling, and perfectly formatted ATS-optimized Job Description for the following role:

Job Title: {title}
Company: {company}
Seniority Level: {seniority}
Key Skills Needed: {skills}

Structure the response in clean professional Markdown with the following sections:

## About {company}
(Engaging, energetic 2-3 sentence introduction)

## The Role: {title}
(A clear overview of the role and its impact)

## Key Responsibilities
(5-7 bullet points outlining the daily duties)

## Required Qualifications
(4-6 bullet points highlighting the mandatory skills including: {skills})

## Nice to Have
(2-3 bullet points for preferred but not mandatory skills)

## What We Offer
(Standard competitive perks and benefits)

Important Rules:
- Return ONLY the job description markdown. No conversational text before or after.
- Do not use placeholder variables like [Insert link].
- Do not use emojis or decorative symbols.
"""

    try:
        return generate_with_retry(prompt, model)
    except Exception as e:
        err = str(e)
        if "429" in err or "quota" in err.lower():
            return (
                "**Rate Limit Reached**\n\n"
                "The AI service is temporarily unavailable due to quota limits. "
                "Please wait 1-2 minutes and try again."
            )
        return f"Error generating job description: {err}"
