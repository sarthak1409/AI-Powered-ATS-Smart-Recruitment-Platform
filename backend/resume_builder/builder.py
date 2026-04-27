import os
import google.generativeai as genai
from dotenv import load_dotenv
from ..ai_client import get_model, generate_with_retry

# ─────────────────────────────────────────────────────────────
# ATS-OPTIMIZED RESUME TEMPLATE
# ─────────────────────────────────────────────────────────────
RESUME_TEMPLATE = """
## [FULL NAME]
[City, State] | [Email] | [Phone] | [LinkedIn URL] | [GitHub URL]

---

## Professional Summary
[2-3 sentence executive summary: Highlight years of experience, domain expertise, and the specific value delivered to employers. Must include the target role name and 2-3 key skills.]

---

## Core Competencies
**Languages:** [e.g. Python, JavaScript, Java]
**Frameworks:** [e.g. React, FastAPI, Django]
**Cloud & DevOps:** [e.g. AWS, Docker, CI/CD]
**Databases:** [e.g. PostgreSQL, MongoDB, Redis]
**Tools:** [e.g. Git, Jira, Figma]

---

## Professional Experience

### [Job Title] | [Company Name] | [Month Year] – [Month Year]
- [Action verb] + [Task] + [Result/metric — e.g. "reduced latency by 40%"]
- [Action verb] + [Task using a required skill] + [Quantified outcome]
- [Action verb] + [Task] + [Specific technology used]

### [Job Title] | [Company Name] | [Month Year] – [Month Year]
- [Action verb] + [Task] + [Result/metric]
- [Action verb] + [Task using a required skill] + [Quantified outcome]

---

## Projects

### [Project Name] | [Tech Stack]
- [One-line description of what it does and its impact]
- [Key feature or architectural decision using a required skill]

---

## Education
**[Degree Name]** — [University Name], [Year]

---

## Certifications (if any)
- [Certification Name] — [Issuer], [Year]
"""


def generate_ats_resume(resume_text: str, role_title: str, required_skills: list, missing_skills_to_add: list) -> str:
    """Rewrites the candidate resume to be ATS-optimised for the target role."""
    try:
        model = get_model()
    except ValueError as e:
        return f"Configuration Error: {str(e)}"

    skills_str  = ", ".join(required_skills)        if required_skills        else "none specified"
    missing_str = ", ".join(missing_skills_to_add) if missing_skills_to_add else "none"

    prompt = f"""
You are a senior professional resume writer and ATS optimization specialist with 15+ years of experience
placing candidates at Fortune 500 companies. Your task is to rewrite the provided resume into a
flawless, ATS-optimized Markdown document.

=== CANDIDATE ORIGINAL RESUME ===
{resume_text}

=== TARGET ROLE ===
{role_title}

=== REQUIRED SKILLS FOR THE ROLE ===
{skills_str}

=== SKILLS THE CANDIDATE KNOWS BUT DID NOT LIST ===
{missing_str}

=== RESUME TEMPLATE TO FOLLOW ===
{RESUME_TEMPLATE}

=== STRICT REWRITING RULES ===

1. TEMPLATE COMPLIANCE
   - Follow the template structure exactly. All section headers must match.
   - Extract real name, contact details, experience, education from the original resume.
   - Do NOT invent employers, degrees, or dates that are not in the original.

2. SEAMLESS SKILL INTEGRATION
   - Weave "{missing_str}" naturally into existing experience bullets and the summary.
   - Never add a skills section entry without a corresponding usage in experience or projects.
   - Each required skill from "{skills_str}" should appear at least once in the document.

3. ACTION VERBS + METRICS
   - Every bullet point must start with a strong past-tense action verb.
   - Add realistic quantified outcomes where the original resume has vague statements
     (e.g. "20% reduction", "3x faster", "handled 10,000+ daily requests").
   - Do not fabricate metrics; extrapolate believably from the existing content.

4. ATS KEYWORD DENSITY
   - The target role title "{role_title}" must appear in the Professional Summary.
   - Each skill in the required list should appear at least once in the body text.
   - Use standard section names: "Professional Summary", "Core Competencies",
     "Professional Experience", "Projects", "Education", "Certifications".

5. FORMATTING
   - Output ONLY raw Markdown. No explanatory text before or after.
   - Use ## for main sections, ### for individual roles/projects.
   - Keep it to one page worth of content (roughly 600-800 words total).
   - No HTML. No LaTeX. No placeholder brackets in the final output
     (replace every [placeholder] with actual content from the resume).

6. TONE
   - Confident, concise, professional — no passive voice, no filler words.
"""

    try:
        return generate_with_retry(prompt, model)
    except Exception as e:
        err = str(e)
        if "429" in err or "quota" in err.lower():
            return (
                "**Quota Limit Reached**\n\n"
                "The AI service is temporarily rate-limited. "
                "Please wait 1-2 minutes and try again.\n\n"
                f"_Technical detail: {err[:200]}_"
            )
        return f"Error generating resume: {err}"
