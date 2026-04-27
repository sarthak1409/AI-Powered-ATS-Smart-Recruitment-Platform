from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import pandas as pd
import re

IMPLIED_SKILLS_MAP = {
    "react": ["javascript", "html", "css", "frontend"],
    "angular": ["javascript", "html", "css", "typescript", "frontend"],
    "vue": ["javascript", "html", "css", "frontend"],
    "full stack": ["javascript", "html", "css", "frontend", "backend", "database"],
    "full-stack": ["javascript", "html", "css", "frontend", "backend", "database"],
    "fullstack": ["javascript", "html", "css", "frontend", "backend", "database"],
    "frontend": ["html", "css", "javascript"],
    "backend": ["database", "api", "server"],
    "nodejs": ["javascript", "backend"],
    "node.js": ["javascript", "backend"],
    "mern": ["mongodb", "express", "react", "node.js", "javascript", "html", "css", "backend", "frontend", "database"],
    "mean": ["mongodb", "express", "angular", "node.js", "javascript", "html", "css", "typescript", "backend", "frontend", "database"],
    "django": ["python", "backend"],
    "flask": ["python", "backend"],
    "spring": ["java", "backend", "oop"],
    "spring boot": ["java", "backend", "oop"],
    "machine learning": ["python", "data analysis", "statistics"],
    "data science": ["python", "data analysis", "statistics", "sql"],
    "next.js": ["react", "javascript", "html", "css"],
    "android": ["java", "mobile", "oop"],
    "ios": ["mobile", "swift"],
    "iot": ["embedded", "c", "c++", "sensors", "hardware", "internet of things"],
    "internet of things": ["embedded", "c", "c++", "sensors", "hardware", "iot"],
    "flutter": ["dart", "mobile"],
    "react native": ["javascript", "react", "mobile"],
    "dotnet": ["c#", "backend", "oop"],
    ".net": ["c#", "backend", "oop"]
}

def _expand_implied_skills(skills_list, resume_text=""):
    if not skills_list:
        skills_list = []
    expanded = set([s.lower() for s in skills_list])
    
    for skill in list(expanded):
        if skill in IMPLIED_SKILLS_MAP:
            expanded.update(IMPLIED_SKILLS_MAP[skill])
            
    if resume_text:
        resume_lower = resume_text.lower()
        for key, implied in IMPLIED_SKILLS_MAP.items():
            if key in resume_lower:
                expanded.update(implied)
                
    return list(expanded)

def _calculate_bonuses(resume_text):
    from ..resume_parser.related_skills_map import BONUS_KEYWORDS
    bonus_score = 0
    bonus_breakdown = {}
    resume_lower = resume_text.lower()
    
    cert_found = [k for k in BONUS_KEYWORDS.get("certifications", []) if k in resume_lower]
    cert_bonus = min(len(set(cert_found)) * 1.5, 5)
    bonus_breakdown["certifications"] = {"score": round(cert_bonus, 1), "found": list(set(cert_found))[:5]}
    bonus_score += cert_bonus
    
    ach_found = [k for k in BONUS_KEYWORDS.get("achievements", []) if k in resume_lower]
    ach_bonus = min(len(set(ach_found)) * 1.5, 4)
    bonus_breakdown["achievements"] = {"score": round(ach_bonus, 1), "found": list(set(ach_found))[:5]}
    bonus_score += ach_bonus
    
    exp_found = [k for k in BONUS_KEYWORDS.get("experience_indicators", []) if k in resume_lower]
    year_patterns = re.findall(r'(\d+)\s*\+?\s*years?', resume_lower)
    if year_patterns:
        max_years = max([int(y) for y in year_patterns])
        exp_found.append(f"{max_years} years experience")
    exp_bonus = min(len(set(exp_found)) * 1.0, 4)
    bonus_breakdown["experience"] = {"score": round(exp_bonus, 1), "found": list(set(exp_found))[:5]}
    bonus_score += exp_bonus
    
    extra_found = [k for k in BONUS_KEYWORDS.get("extracurricular", []) if k in resume_lower]
    extra_bonus = min(len(set(extra_found)) * 1.0, 3)
    bonus_breakdown["extracurricular"] = {"score": round(extra_bonus, 1), "found": list(set(extra_found))[:5]}
    bonus_score += extra_bonus
    
    soft_found = [k for k in BONUS_KEYWORDS.get("soft_skills", []) if k in resume_lower]
    soft_bonus = min(len(set(soft_found)) * 0.5, 2)
    bonus_breakdown["soft_skills"] = {"score": round(soft_bonus, 1), "found": list(set(soft_found))[:5]}
    bonus_score += soft_bonus
    
    return round(bonus_score, 1), bonus_breakdown

def calculate_match_details(resume_text, job_description, resume_skills=None, job_skills=None):
    # 1. TF-IDF Cosine Similarity (Contextual Match)
    text_list = [resume_text, job_description]
    cv = TfidfVectorizer(stop_words='english')
    try:
        count_matrix = cv.fit_transform(text_list)
        context_score = cosine_similarity(count_matrix)[0][1] * 100
    except:
        context_score = 0
    
    # 2. Skill Overlap Score (Hard Skill Match)
    skill_score = 0
    skill_matches = []
    
    if resume_skills and job_skills:
        resume_set = set(_expand_implied_skills(resume_skills, resume_text))
        job_set = set([s.lower() for s in job_skills])
        
        if job_set:
            matches = resume_set.intersection(job_set)
            skill_score = (len(matches) / len(job_set)) * 100
            skill_matches = list(matches)
        else:
            skill_score = context_score # If no skills defined in JD, rely on context
            
    # 3. Bonus Scoring
    bonus_score, bonus_breakdown = _calculate_bonuses(resume_text)

    # Weighted Average: 55% Skills, 35% Context
    base_score = 0
    if resume_skills and job_skills:
        base_score = (skill_score * 0.55) + (context_score * 0.35)
    else:
        base_score = context_score

    final_score = min(base_score + bonus_score, 100)

    return {
        "final_score": round(final_score, 2),
        "skill_score": round(skill_score, 2),
        "context_score": round(context_score, 2),
        "bonus_score": bonus_score,
        "bonus_breakdown": bonus_breakdown,
        "matching_skills": skill_matches,
        "total_skills_considered": len(resume_skills) if resume_skills else 0
    }

def calculate_match(resume_text, job_description, resume_skills=None, job_skills=None):
    details = calculate_match_details(resume_text, job_description, resume_skills, job_skills)
    return details["final_score"]


def calculate_enhanced_match_details(
    resume_text, 
    job_description, 
    resume_skills=None, 
    job_skills=None,
    additional_skills=None,
    confirmed_missing_skills=None
):
    """
    Enhanced matching that considers:
    - Original resume skills
    - User-confirmed additional skills (from related skills dropdown)
    - User-confirmed missing skills they actually know
    - Bonus points for certifications, achievements, experience, extracurriculars
    """
    from ..resume_parser.related_skills_map import BONUS_KEYWORDS
    
    # Combine all skills: resume + additional + confirmed missing
    all_user_skills = list(resume_skills) if resume_skills else []
    
    if additional_skills:
        all_user_skills.extend(additional_skills)
    if confirmed_missing_skills:
        all_user_skills.extend(confirmed_missing_skills)
    
    # Deduplicate & Expand
    all_user_skills = _expand_implied_skills(all_user_skills, resume_text)
    
    # 1. TF-IDF Cosine Similarity (Contextual Match)
    text_list = [resume_text, job_description]
    cv = TfidfVectorizer(stop_words='english')
    try:
        count_matrix = cv.fit_transform(text_list)
        context_score = cosine_similarity(count_matrix)[0][1] * 100
    except:
        context_score = 0
    
    # 2. Enhanced Skill Overlap Score
    skill_score = 0
    skill_matches = []
    original_matches = []
    additional_matches = []
    confirmed_matches = []
    
    if all_user_skills and job_skills:
        user_set = set(all_user_skills)
        job_set = set([s.lower() for s in job_skills])
        resume_set = set([s.lower() for s in (resume_skills or [])])
        additional_set = set([s.lower() for s in (additional_skills or [])])
        confirmed_set = set([s.lower() for s in (confirmed_missing_skills or [])])
        
        if job_set:
            matches = user_set.intersection(job_set)
            skill_score = (len(matches) / len(job_set)) * 100
            skill_matches = list(matches)
            
            original_matches = list(resume_set.intersection(job_set))
            additional_matches = list(additional_set.intersection(job_set))
            confirmed_matches = list(confirmed_set.intersection(job_set))
        else:
            skill_score = context_score
    
    # 3. Bonus Score Calculation
    bonus_score = 0
    bonus_breakdown = {}
    resume_lower = resume_text.lower()
    
    # Certification Bonus (up to 5 points)
    cert_found = []
    for keyword in BONUS_KEYWORDS["certifications"]:
        if keyword in resume_lower:
            cert_found.append(keyword)
    cert_bonus = min(len(set(cert_found)) * 1.5, 5)
    bonus_breakdown["certifications"] = {
        "score": round(cert_bonus, 1),
        "found": list(set(cert_found))[:5]
    }
    bonus_score += cert_bonus
    
    # Achievement Bonus (up to 4 points)
    ach_found = []
    for keyword in BONUS_KEYWORDS["achievements"]:
        if keyword in resume_lower:
            ach_found.append(keyword)
    ach_bonus = min(len(set(ach_found)) * 1.5, 4)
    bonus_breakdown["achievements"] = {
        "score": round(ach_bonus, 1),
        "found": list(set(ach_found))[:5]
    }
    bonus_score += ach_bonus
    
    # Experience Bonus (up to 4 points)
    exp_found = []
    for keyword in BONUS_KEYWORDS["experience_indicators"]:
        if keyword in resume_lower:
            exp_found.append(keyword)
    # Also check for year patterns like "2 years", "3+ years"
    year_patterns = re.findall(r'(\d+)\s*\+?\s*years?', resume_lower)
    if year_patterns:
        max_years = max([int(y) for y in year_patterns])
        exp_found.append(f"{max_years} years experience")
    exp_bonus = min(len(set(exp_found)) * 1.0, 4)
    bonus_breakdown["experience"] = {
        "score": round(exp_bonus, 1),
        "found": list(set(exp_found))[:5]
    }
    bonus_score += exp_bonus
    
    # Extracurricular Bonus (up to 3 points)
    extra_found = []
    for keyword in BONUS_KEYWORDS["extracurricular"]:
        if keyword in resume_lower:
            extra_found.append(keyword)
    extra_bonus = min(len(set(extra_found)) * 1.0, 3)
    bonus_breakdown["extracurricular"] = {
        "score": round(extra_bonus, 1),
        "found": list(set(extra_found))[:5]
    }
    bonus_score += extra_bonus
    
    # Soft Skills Bonus (up to 2 points)
    soft_found = []
    for keyword in BONUS_KEYWORDS["soft_skills"]:
        if keyword in resume_lower:
            soft_found.append(keyword)
    soft_bonus = min(len(set(soft_found)) * 0.5, 2)
    bonus_breakdown["soft_skills"] = {
        "score": round(soft_bonus, 1),
        "found": list(set(soft_found))[:5]
    }
    bonus_score += soft_bonus
    
    bonus_score = round(bonus_score, 1)
    
    # 4. Final Score Calculation
    # Base: 55% Skills, 35% Context, 10% reserved for bonus
    # Bonus adds on top (max ~18 points, but capped at 100 total)
    base_score = 0
    if all_user_skills and job_skills:
        base_score = (skill_score * 0.55) + (context_score * 0.35)
    else:
        base_score = context_score
    
    final_score = min(base_score + bonus_score, 100)
    
    return {
        "final_score": round(final_score, 2),
        "skill_score": round(skill_score, 2),
        "context_score": round(context_score, 2),
        "bonus_score": bonus_score,
        "bonus_breakdown": bonus_breakdown,
        "matching_skills": skill_matches,
        "original_matches": original_matches,
        "additional_matches": additional_matches,
        "confirmed_matches": confirmed_matches,
        "total_skills_considered": len(all_user_skills)
    }


def generate_explanation(details, missing_skills):
    final_score = details['final_score']
    skill_score = details['skill_score']
    context_score = details['context_score']
    
    explanation = []
    
    # Overall Feedback
    if final_score >= 80:
        explanation.append("🌟 **Excellent Match!** Your profile is highly aligned with this job.")
    elif final_score >= 60:
        explanation.append("✅ **Good Match.** You have a strong foundation but could improve in some areas.")
    elif final_score >= 40:
        explanation.append("⚠️ **Potential Match.** You have some relevant skills, but there are significant gaps.")
    else:
        explanation.append("❌ **Low Match.** This role might require skills significantly different from your current profile.")
        
    explanation.append(f"\n**Score Breakdown:**")
    explanation.append(f"- **Skill Match (60% weight):** {skill_score}% - We found {len(details['matching_skills'])} matching skills.")
    explanation.append(f"- **Context Match (40% weight):** {context_score}% - Your resume text shares similarity with the Job Description.")
    
    if missing_skills:
        explanation.append(f"\n**Key Observations:**")
        explanation.append(f"You are missing **{len(missing_skills)}** key skills listed in the job description. Closing these gaps is the fastest way to improve your score.")
    
    if context_score < 40:
        explanation.append("Your resume content seems a bit different from the job description. Try incorporating more keywords from the JD into your summary/experience sections.")
        
    return "\n".join(explanation)


def generate_enhanced_explanation(details, missing_skills):
    """Enhanced explanation that includes bonus score breakdown"""
    final_score = details['final_score']
    skill_score = details['skill_score']
    context_score = details['context_score']
    bonus_score = details.get('bonus_score', 0)
    bonus_breakdown = details.get('bonus_breakdown', {})
    
    explanation = []
    
    # Overall Feedback
    if final_score >= 80:
        explanation.append("🌟 **Excellent Match!** Your profile is highly aligned with this job.")
    elif final_score >= 60:
        explanation.append("✅ **Good Match.** You have a strong foundation but could improve in some areas.")
    elif final_score >= 40:
        explanation.append("⚠️ **Potential Match.** You have some relevant skills, but there are significant gaps.")
    else:
        explanation.append("❌ **Low Match.** This role might require skills significantly different from your current profile.")
    
    explanation.append(f"\n**📊 Enhanced Score Breakdown:**")
    explanation.append(f"- **Skill Match (55% weight):** {skill_score}% — {len(details['matching_skills'])} skills matched.")
    explanation.append(f"- **Context Match (35% weight):** {context_score}% — Resume-JD text similarity.")
    explanation.append(f"- **Bonus Points (up to 18):** +{bonus_score} pts")
    
    # Bonus Details
    if bonus_breakdown:
        explanation.append(f"\n**🏆 Bonus Score Details:**")
        for category, info in bonus_breakdown.items():
            if info['score'] > 0:
                found_items = ", ".join(info['found'][:3])
                label = category.replace("_", " ").title()
                explanation.append(f"  - {label}: +{info['score']} pts (Found: {found_items})")
    
    # Skill Source Breakdown
    original = details.get('original_matches', [])
    additional = details.get('additional_matches', [])
    confirmed = details.get('confirmed_matches', [])
    
    if additional or confirmed:
        explanation.append(f"\n**🤖 AI-Enhanced Skill Recognition:**")
        explanation.append(f"  - From Resume: {len(original)} skills matched")
        if additional:
            explanation.append(f"  - From Your Additions: {len(additional)} extra skills matched ({', '.join(additional[:5])})")
        if confirmed:
            explanation.append(f"  - Confirmed Known Skills: {len(confirmed)} skills verified ({', '.join(confirmed[:5])})")
    
    if missing_skills:
        explanation.append(f"\n**Key Observations:**")
        explanation.append(f"You are still missing **{len(missing_skills)}** skills. Closing these gaps will boost your score further.")
    
    if context_score < 40:
        explanation.append("Your resume content seems different from the job description. Try incorporating more keywords from the JD into your summary/experience sections.")
        
    return "\n".join(explanation)


def analyze_gap(resume_skills, job_skills_required, resume_text=""):
    # resume_skills: list of strings
    # job_skills_required: list of strings (parsed from JD)
    
    resume_set = set(_expand_implied_skills(resume_skills, resume_text))
    job_set = set([s.lower() for s in job_skills_required])
    
    missing = list(job_set - resume_set)
    present = list(job_set.intersection(resume_set))
    
    return {
        "missing_skills": missing,
        "present_skills": present,
        "score": len(present) / len(job_set) * 100 if job_set else 0
    }


def analyze_enhanced_gap(all_user_skills, job_skills_required, resume_text=""):
    """Gap analysis considering all user skills (resume + additional + confirmed)"""
    user_set = set(_expand_implied_skills(all_user_skills, resume_text))
    job_set = set([s.lower() for s in job_skills_required])
    
    missing = list(job_set - user_set)
    present = list(job_set.intersection(user_set))
    
    return {
        "missing_skills": missing,
        "present_skills": present,
        "score": len(present) / len(job_set) * 100 if job_set else 0
    }


def find_best_fit_jobs(resume_text, all_jobs, current_job_id=None):
    # all_jobs is a list of Job objects
    matches = []
    
    for job in all_jobs:
        if current_job_id and job.id == current_job_id:
            continue
        
        score = calculate_match(resume_text, job.description)
        if score > 30: # Only relevant matches
            matches.append({
                "job_id": job.id,
                "title": job.title,
                "company": job.company_name,
                "score": score
            })
            
    # Sort by score desc
    matches.sort(key=lambda x: x['score'], reverse=True)
    return matches[:3] # Top 3 relevant roles

def generate_resume_feedback(resume_text, missing_skills):
    feedback = []
    
    # 1. content Length Check
    word_count = len(resume_text.split())
    if word_count < 200:
        feedback.append("⚠️ **Increase Content**: Your resume is quite short (" + str(word_count) + " words). elaborate on your experiences to give the AI more context.")
    elif word_count > 1000:
        feedback.append("⚠️ **Condense Profile**: Your resume is very long. dynamic resumes should be concise (400-600 words).")
        
    # 2. Missing Keywords (High Impact)
    if missing_skills:
        top_missing = list(missing_skills)[:5]
        feedback.append(f"🔴 **Critical Missing Skills**: Your resume is missing these key terms found in the Description: **{', '.join(top_missing)}**. Add them to your 'Skills' or 'Work Experience' sections contextually.")
        
    # 3. Action Verbs Check
    action_verbs = [
        "led", "developed", "created", "managed", "designed", "implemented", "optimized", "architected", "streamlined", "improved", "launched", "engineered"
    ]
    found_verbs = [verb for verb in action_verbs if verb in resume_text.lower()]
    if len(found_verbs) < 3:
        feedback.append("💡 **Use Action Verbs**: We found very few strong action verbs. Start bullet points with words like *Developed, Optimized, Led* to show impact.")
        
    # 4. Impact Quantification (Numbers)
    numbers = re.findall(r'\d+%', resume_text)
    if not numbers:
        feedback.append("📊 **Quantify Impact**: We didn't see many percentage-based metrics (e.g., 'Improved efficiency by 20%'). Adding numbers makes your profile stand out.")
        
    if not feedback:
        feedback.append("✅ **Great Resume!** Your profile is well-structured and relevant.")
        
    return feedback
