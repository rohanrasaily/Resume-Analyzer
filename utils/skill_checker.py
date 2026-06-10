import re

# Comprehensive list of skills categorized by domain
SKILL_CATEGORIES = {
    "Languages": ["Python", "Java", "JavaScript", "TypeScript", "C++", "C#", "Ruby", "PHP", "Go", "Rust", "HTML", "CSS", "SQL", "R", "MATLAB", "Swift", "Kotlin"],
    "Frameworks": ["Flask", "FastAPI", "Django", "React", "Angular", "Vue", "Spring Boot", "Express", "Node.js", "Next.js", "Bootstrap", "Tailwind", "jQuery", "ASP.NET"],
    "Databases": ["MySQL", "PostgreSQL", "SQLite", "MongoDB", "Redis", "Oracle", "DynamoDB", "Cassandra", "SQL Server", "Firebase"],
    "Tools": ["Git", "GitHub", "Docker", "Kubernetes", "Jenkins", "Maven", "Gradle", "JIRA", "Postman", "Excel", "PowerPoint", "Linux", "Bash", "Webpack", "Vite"],
    "Cloud": ["AWS", "Azure", "GCP", "Heroku", "Netlify", "Vercel", "Cloudflare"],
    "Soft Skills": ["Communication", "Leadership", "Teamwork", "Problem Solving", "Time Management", "Collaboration", "Critical Thinking", "Adaptability", "Mentoring", "Creativity"]
}

# English stop-words to filter when parsing Job Descriptions
STOP_WORDS = {
    "the", "and", "for", "with", "a", "an", "of", "to", "in", "on", "at", "by", "from", "as", "is", "are", "was",
    "were", "be", "or", "that", "this", "these", "those", "it", "its", "we", "us", "our", "you", "your", "they",
    "them", "their", "he", "him", "his", "she", "her", "i", "me", "my", "but", "not", "will", "would", "can",
    "could", "should", "has", "have", "had", "do", "does", "did", "about", "more", "most", "some", "any", "other",
    "such", "than", "then", "very", "so", "just", "now", "well", "only", "also", "into", "over", "after", "before",
    "out", "up", "down", "off", "through", "between", "about", "who", "whom", "which", "how", "why", "where", "when",
    "all", "any", "both", "each", "few", "more", "most", "other", "some", "such", "no", "nor", "not", "only", "own",
    "same", "so", "than", "too", "very", "s", "t", "can", "will", "just", "don", "should", "now", "required", "needs",
    "must", "candidate", "role", "position", "work", "job", "description", "experience", "years", "seeking", "looking"
}

# Common professional terms to check in Job Description if they are not explicitly skills
COMMON_KEYWORDS = [
    "agile", "scrum", "ci/cd", "rest api", "testing", "architecture", "security", "deployment",
    "monitoring", "microservices", "unit testing", "code review", "system design", "data structures",
    "algorithms", "object-oriented", "functional programming", "scalability", "debugging", "version control"
]

def match_term(text, term):
    """
    Checks if a specific term is present in the text, ensuring word boundary checks.
    Handles special symbols like C++, C#, Node.js correctly.
    """
    term_escaped = re.escape(term.lower())
    
    # Custom boundary check:
    # If the term starts with an alphanumeric character, enforce a word boundary.
    # Otherwise, ensure it is not preceded by a word character.
    start_boundary = r'\b' if term[0].isalnum() else r'(?<!\w)'
    
    # Similarly, if the term ends with an alphanumeric character, enforce word boundary.
    # Otherwise, ensure it is not followed by a word character.
    end_boundary = r'\b' if term[-1].isalnum() else r'(?!\w)'
    
    pattern = start_boundary + term_escaped + end_boundary
    return bool(re.search(pattern, text.lower()))

def check_resume_skills(resume_text):
    """
    Finds skills from the pre-defined categories present in the resume.
    Returns matched skills grouped by category, and all matched skills in a flat set.
    """
    matched_by_category = {}
    flat_matched = set()
    
    for category, skills in SKILL_CATEGORIES.items():
        matched_by_category[category] = []
        for skill in skills:
            if match_term(resume_text, skill):
                matched_by_category[category].append(skill)
                flat_matched.add(skill.lower())
                
    return matched_by_category, flat_matched

def extract_keywords_from_jd(jd_text):
    """
    Dynamically extracts target skills and key terms from a Job Description.
    """
    if not jd_text or not jd_text.strip():
        return set()
    
    jd_lower = jd_text.lower()
    target_keywords = set()
    
    # 1. Search for pre-defined skills in the JD
    for category, skills in SKILL_CATEGORIES.items():
        for skill in skills:
            if match_term(jd_lower, skill):
                target_keywords.add(skill.lower())
                
    # 2. Search for common professional keywords in the JD
    for kw in COMMON_KEYWORDS:
        if match_term(jd_lower, kw):
            target_keywords.add(kw)
            
    # 3. Extract high-frequency words that are not stop words
    words = re.findall(r'\b[a-zA-Z]{3,}\b', jd_lower)
    for word in words:
        if word not in STOP_WORDS and len(word) > 2:
            # Check if it appears multiple times or is a key term (simplified to adding it)
            # To avoid adding junk, we only add if it matches some common patterns or just add the top ones
            pass
            
    return target_keywords

def detect_sections(text):
    """
    Detects which sections are present in the resume.
    Uses multi-stage checks (line checks and boundary-tolerant block checks)
    to handle cases where PDF extractors merge lines without newlines.
    """
    section_patterns = {
        "Summary": [
            r"\bprofessional summary\b", r"\bsummary\b", r"\bprofile\b", r"\babout me\b", 
            r"\bcareer objective\b", r"\bobjective\b", r"\bcareerobjective\b", r"\bprofessionalsummary\b"
        ],
        "Education": [
            r"\beducation\b", r"\bacademic\b", r"\bqualifications\b", r"\bacademics\b", r"\beducational qualifications\b"
        ],
        "Skills": [
            r"\bskills\b", r"\btechnical skills\b", r"\btechnicalskills\b", r"\bkey skills\b", 
            r"\btechnologies\b", r"\bareas of expertise\b", r"\bkeyskills\b"
        ],
        "Projects": [
            r"\bprojects\b", r"\bkey projects\b", r"\bpersonal projects\b", r"\bacademic projects\b",
            r"\bkeyprojects\b", r"\bpersonalprojects\b", r"\bacademicprojects\b"
        ],
        "Experience": [
            r"\bexperience\b", r"\bwork experience\b", r"\bprofessional experience\b", r"\bemployment history\b", 
            r"\bhistory\b", r"\bworkexperience\b", r"\bprofessionalexperience\b", r"\bemploymenthistory\b"
        ],
        "Certifications": [
            r"\bcertifications\b", r"\bcertification\b", r"\bcourses\b", r"\blicenses\b", r"\bcredentials\b"
        ],
        "Achievements": [
            r"\bachievements\b", r"\baccomplishments\b", r"\bawards\b", r"\bhonors\b", r"\bpublications\b"
        ]
    }
    
    detected = {}
    lines = [line.strip().lower() for line in text.split('\n') if line.strip()]
    
    for section, patterns in section_patterns.items():
        detected[section] = False
        
        # Level 1: Strict Line Heading Check (line starts with the heading, length < 55)
        for pattern in patterns:
            for line in lines:
                if len(line) < 55 and re.search(r'^' + pattern, line):
                    detected[section] = True
                    break
            if detected[section]:
                break
                
        # Level 2: Boundary-Tolerant Block Check
        # Handles PDFs where headings are extracted inline with preceding/succeeding content
        # Matches if the heading follows a newline, start of text, sentence boundary, colon, or multi-space tab.
        if not detected[section]:
            for pattern in patterns:
                boundary_pattern = r'(?:^|\n|\.|\:|\;|\s{2,})\s*' + pattern
                if re.search(boundary_pattern, text, re.IGNORECASE):
                    detected[section] = True
                    break
                    
    return detected
