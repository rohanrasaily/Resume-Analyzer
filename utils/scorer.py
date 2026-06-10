import re
from utils.skill_checker import check_resume_skills, extract_keywords_from_jd, detect_sections, match_term
from utils.ml_engine import (
    calculate_cosine_similarity,
    predict_domain_scores,
    classify_domain_nb,
    compute_skill_gap
)

# Default keywords to match against if no Job Description is provided
DEFAULT_KEYWORDS = [
    "development", "design", "testing", "git", "database", "api",
    "teamwork", "communication", "projects", "collaboration", "agile",
    "solved", "implemented", "delivered", "built", "managed", "optimized"
]

def analyze_resume(resume_text, jd_text=None):
    """
    Performs full ATS parsing, NLP scoring, and ML domain analysis on the resume.
    Optionally evaluates against a Job Description using TF-IDF cosine similarity.
    """
    # 1. Basic statistics
    word_count = len(resume_text.split())

    # 2. Section Detection
    sections = detect_sections(resume_text)
    detected_section_count = sum(1 for sec, found in sections.items() if found)

    # 3. Skill Matching
    matched_skills_by_cat, flat_matched_skills = check_resume_skills(resume_text)
    total_matched_skills_count = len(flat_matched_skills)

    # 4. JD/Keyword Matching (used for missing keyword display)
    has_jd = bool(jd_text and jd_text.strip())
    if has_jd:
        jd_keywords = extract_keywords_from_jd(jd_text)
        matched_jd_keywords = {kw for kw in jd_keywords if match_term(resume_text, kw)}
        missing_jd_keywords = jd_keywords - matched_jd_keywords
    else:
        jd_keywords = set(DEFAULT_KEYWORDS)
        matched_jd_keywords = {kw for kw in jd_keywords if match_term(resume_text, kw)}
        missing_jd_keywords = jd_keywords - matched_jd_keywords

    # 5. NLP: TF-IDF Cosine Similarity (replaces naive keyword ratio for JD score)
    if has_jd:
        cosine_sim_pct = calculate_cosine_similarity(resume_text, jd_text)
    else:
        # When no JD provided, fall back to matched-keyword ratio
        cosine_sim_pct = round((len(matched_jd_keywords) / len(jd_keywords)) * 100, 1) if jd_keywords else 0.0

    # 6. ML: Domain scoring engine (keyword-density based, transparent)
    domain_info = predict_domain_scores(resume_text)

    # 7. ML: MultinomialNB classifier (proper text classification pipeline)
    nb_result = classify_domain_nb(resume_text)

    # 8. Skill Gap Analysis (JD vs resume)
    skill_gap = compute_skill_gap(resume_text, jd_text or "", flat_matched_skills)

    # 9. ATS Readiness Details
    has_github = match_term(resume_text, "github.com") or bool(re.search(r'github\b', resume_text, re.IGNORECASE))
    has_linkedin = match_term(resume_text, "linkedin.com") or bool(re.search(r'linkedin\b', resume_text, re.IGNORECASE))
    has_email = bool(re.search(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', resume_text))
    has_phone = bool(re.search(r'\b(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b', resume_text))

    # 10. Scoring Calculations (Out of 100)

    # A. Skill Match (Max 30 points)
    if has_jd:
        jd_skills_only = {kw for kw in jd_keywords if any(
            kw in [s.lower() for s in cat]
            for cat in [
                ["python", "java", "javascript", "typescript", "c++", "c#", "html", "css", "sql", "go", "rust",
                 "kotlin", "swift", "r", "matlab"],
                ["flask", "fastapi", "django", "react", "angular", "vue", "node.js", "next.js", "bootstrap",
                 "tailwind", "spring boot", "express", "rails", "flutter", "pytorch", "tensorflow", "keras"],
                ["mysql", "postgresql", "sqlite", "mongodb", "redis", "dynamodb", "oracle", "cassandra", "firebase"],
                ["git", "github", "docker", "kubernetes", "jenkins", "excel", "linux", "bash"],
                ["aws", "azure", "gcp", "heroku", "netlify", "vercel"]
            ]
        )}
        if jd_skills_only:
            matched_jd_skills = jd_skills_only.intersection(flat_matched_skills)
            skill_score = (len(matched_jd_skills) / len(jd_skills_only)) * 30
        else:
            skill_score = min(30, (total_matched_skills_count / 8) * 30)
    else:
        skill_score = min(30, (total_matched_skills_count / 8) * 30)

    # B. JD Match (Max 30 points) — powered by TF-IDF cosine similarity
    jd_score = (cosine_sim_pct / 100) * 30

    # C. Resume Sections (Max 20 points) — 7 possible sections
    section_score = (detected_section_count / 7) * 20

    # D. ATS Readiness (Max 20 points)
    if 450 <= word_count <= 800:
        word_score = 8
    elif 300 <= word_count < 450 or 800 < word_count <= 1000:
        word_score = 5
    else:
        word_score = 2

    link_score = (4 if has_github else 0) + (4 if has_linkedin else 0)
    contact_score = (2 if has_email else 0) + (2 if has_phone else 0)
    ats_readiness_score = word_score + link_score + contact_score

    total_ats_score = round(skill_score + jd_score + section_score + ats_readiness_score)
    total_ats_score = min(100, max(0, total_ats_score))

    # 11. Grading Model
    if total_ats_score >= 90:
        grade = "A+"
    elif total_ats_score >= 80:
        grade = "A"
    elif total_ats_score >= 70:
        grade = "B"
    elif total_ats_score >= 60:
        grade = "C"
    else:
        grade = "D"

    # 12. Strengths & Weak Areas
    strengths = []
    weak_areas = []
    suggestions = []

    # Word count
    if 450 <= word_count <= 800:
        strengths.append(f"Ideal resume length ({word_count} words)")
    elif word_count < 450:
        weak_areas.append(f"Resume is too short ({word_count} words)")
        suggestions.append(f"Expand your resume (currently {word_count} words). Recruiter-standard is 450–800 words.")
    else:
        weak_areas.append(f"Resume is too long ({word_count} words)")
        suggestions.append(f"Condense your resume (currently {word_count} words). Keep it within 450–800 words (1–2 pages).")

    # Social links
    if has_github:
        strengths.append("GitHub profile link detected")
    else:
        weak_areas.append("Missing GitHub profile link")
        suggestions.append("Include a link to your GitHub profile to showcase public repositories and open-source contributions.")

    if has_linkedin:
        strengths.append("LinkedIn profile link detected")
    else:
        weak_areas.append("Missing LinkedIn profile link")
        suggestions.append("Include your LinkedIn profile URL to help recruiters verify your professional network.")

    # Contact info
    if has_email and has_phone:
        strengths.append("Complete contact details provided (Email & Phone)")
    else:
        weak_areas.append("Incomplete contact information")
        if not has_email:
            suggestions.append("Add a professional email address to the header section of your resume.")
        if not has_phone:
            suggestions.append("Add a telephone/mobile number so hiring managers can reach you.")

    # Sections
    if sections.get("Projects"):
        strengths.append("Project experience section detected")
    else:
        weak_areas.append("Missing Projects section")
        suggestions.append("Add a dedicated 'Projects' section. For junior candidates, hands-on projects are crucial.")

    if sections.get("Skills"):
        strengths.append("Technical Skills section detected")
    else:
        weak_areas.append("Missing Skills section")
        suggestions.append("Add a structured 'Skills' section grouped by category for easy recruiter scanning.")

    if sections.get("Experience"):
        strengths.append("Professional Experience section detected")
    else:
        weak_areas.append("Missing Experience section")
        suggestions.append("Add an 'Experience' section to document internships, freelance projects, or employment.")

    if not sections.get("Summary"):
        weak_areas.append("Missing Summary or Career Objective")
        suggestions.append("Add a Professional Summary (2–3 sentences) at the top highlighting your core skills and goals.")

    if not sections.get("Certifications"):
        weak_areas.append("No Certifications listed")
        suggestions.append("List certifications or training courses to validate your dedication to learning.")

    # Skill density
    if total_matched_skills_count >= 8:
        strengths.append(f"Rich technical skill vocabulary ({total_matched_skills_count} skills detected)")
    elif total_matched_skills_count > 0:
        suggestions.append(f"Incorporate more technical skills. Only {total_matched_skills_count} detected; aim for at least 8.")

    # Action words
    action_words = ["built", "developed", "designed", "implemented", "solved", "created",
                    "delivered", "optimized", "managed", "orchestrated", "led"]
    found_action_words = [aw for aw in action_words if match_term(resume_text, aw)]
    if len(found_action_words) >= 4:
        strengths.append("Active voice utilized (action verbs found)")
    else:
        suggestions.append("Use strong action verbs ('developed', 'designed', 'optimized') at the start of bullet points.")

    # NLP: Cosine similarity observation
    if has_jd:
        if cosine_sim_pct >= 70:
            strengths.append(f"Strong semantic JD alignment (TF-IDF similarity: {cosine_sim_pct}%)")
        elif cosine_sim_pct >= 45:
            suggestions.append(f"Moderate semantic JD alignment ({cosine_sim_pct}%). Mirror more of the JD's phrasing in your resume.")
        else:
            weak_areas.append(f"Low semantic JD alignment ({cosine_sim_pct}%)")
            suggestions.append(f"Your resume language is quite different from the JD. Incorporate key phrases naturally.")

    # Skill gap suggestions
    if skill_gap['critical_missing']:
        top_missing = skill_gap['critical_missing'][:4]
        suggestions.append(f"Critical skills from JD missing in your resume: {', '.join(top_missing)}.")

    # JD keyword suggestions (legacy keyword match)
    if has_jd and len(missing_jd_keywords) > 0:
        top_missing_kw = list(missing_jd_keywords)[:3]
        suggestions.append(f"Add key missing terms: {', '.join(top_missing_kw)}.")

    # 13. Compile final results package
    results = {
        "ats_score": total_ats_score,
        "grade": grade,
        "metrics": {
            "skill_score": round(skill_score, 1),
            "jd_score": round(jd_score, 1),
            "section_score": round(section_score, 1),
            "ats_readiness_score": round(ats_readiness_score, 1)
        },
        "statistics": {
            "word_count": word_count,
            "skills_count": total_matched_skills_count,
            "sections_found": detected_section_count,
            "has_jd": has_jd
        },
        # NLP & ML Insights block
        "ml_insights": {
            "cosine_similarity": cosine_sim_pct,
            "domain_scores": domain_info["domain_scores"],
            "primary_domain": domain_info["primary_domain"],
            "domain_confidence": domain_info["confidence"],
            "all_domains_ranked": domain_info["all_domains_ranked"],
            "nb_predicted_domain": nb_result.get("predicted_label", "Unknown"),
            "nb_probabilities": nb_result.get("probabilities", {}),
        },
        "skill_gap": skill_gap,
        "matched_skills": matched_skills_by_cat,
        "missing_keywords": sorted(list(missing_jd_keywords)),
        "strengths": strengths,
        "weak_areas": weak_areas,
        "suggestions": suggestions,
        "sections": sections
    }

    return results
