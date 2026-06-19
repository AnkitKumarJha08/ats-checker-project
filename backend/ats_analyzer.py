import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


SKILL_KEYWORDS = {
    "programming": [
        "python", "java", "c", "c++", "javascript", "php"
    ],
    "web": [
        "html", "css", "react", "react.js", "node", "node.js",
        "express", "bootstrap", "tailwind"
    ],
    "database": [
        "sql", "mysql", "mongodb", "sqlite", "postgresql"
    ],
    "tools": [
        "git", "github", "vscode", "postman", "excel", "power bi"
    ],
    "data": [
        "data analysis", "machine learning", "pandas", "numpy",
        "tableau", "scikit-learn", "nltk"
    ],
    "soft_skills": [
        "communication", "teamwork", "problem solving",
        "leadership", "time management"
    ]
}


STANDARD_SECTIONS = [
    "career objective",
    "summary",
    "skills",
    "education",
    "projects",
    "experience",
    "internship",
    "certifications",
    "contact"
]


def clean_text(text):
    text = text.lower()
    text = re.sub(r"[^a-z0-9+#.\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def extract_skills(text):
    text = clean_text(text)
    found_skills = []

    for category, skills in SKILL_KEYWORDS.items():
        for skill in skills:
            if skill in text:
                found_skills.append(skill)

    return sorted(list(set(found_skills)))


def detect_sections(resume_text):
    text = clean_text(resume_text)

    found_sections = []
    missing_sections = []

    for section in STANDARD_SECTIONS:
        if section in text:
            found_sections.append(section)
        else:
            missing_sections.append(section)

    return found_sections, missing_sections


def calculate_similarity(resume_text, jd_text):
    documents = [resume_text, jd_text]

    vectorizer = TfidfVectorizer(stop_words="english")
    vectors = vectorizer.fit_transform(documents)

    similarity = cosine_similarity(vectors[0:1], vectors[1:2])[0][0]

    return round(similarity * 100, 2)


def analyze_resume(resume_text, jd_text):
    resume_clean = clean_text(resume_text)
    jd_clean = clean_text(jd_text)

    resume_skills = extract_skills(resume_clean)
    jd_skills = extract_skills(jd_clean)

    matched_skills = sorted(list(set(resume_skills).intersection(set(jd_skills))))
    missing_skills = sorted(list(set(jd_skills).difference(set(resume_skills))))

    found_sections, missing_sections = detect_sections(resume_text)

    similarity_score = calculate_similarity(resume_clean, jd_clean)

    # Skills score out of 40
    if len(jd_skills) > 0:
        skill_score = round((len(matched_skills) / len(jd_skills)) * 40, 2)
    else:
        skill_score = 0

    # Formatting score out of 10
    formatting_score = round((len(found_sections) / len(STANDARD_SECTIONS)) * 10, 2)

    # Experience score out of 15
    if "experience" in resume_clean or "internship" in resume_clean:
        experience_score = 15
    else:
        experience_score = 5

    # Education score out of 15
    if "education" in resume_clean or "mca" in resume_clean or "bca" in resume_clean:
        education_score = 15
    else:
        education_score = 5

    # Similarity score out of 20
    similarity_weighted_score = round((similarity_score / 100) * 20, 2)

    total_score = (
        skill_score
        + formatting_score
        + experience_score
        + education_score
        + similarity_weighted_score
    )

    total_score = min(round(total_score, 2), 100)

    return {
        "ats_score": total_score,
        "similarity_score": similarity_score,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "found_sections": found_sections,
        "missing_sections": missing_sections,
        "score_breakdown": {
            "skills_match": skill_score,
            "formatting": formatting_score,
            "experience": experience_score,
            "education": education_score,
            "content_similarity": similarity_weighted_score
        }
    }