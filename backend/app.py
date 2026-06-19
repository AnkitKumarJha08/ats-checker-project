from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import os
import re
from PyPDF2 import PdfReader

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = "uploads"
DATABASE = "ats_history.db"

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)


# ---------------- DATABASE ----------------

def init_db():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            resume_text TEXT,
            job_description TEXT,
            ats_score INTEGER,
            matched_skills TEXT,
            missing_skills TEXT,
            suggestions TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()


init_db()


# ---------------- PDF TEXT EXTRACTION ----------------

def extract_text_from_pdf(file_path):
    text = ""

    try:
        reader = PdfReader(file_path)

        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"

    except Exception as e:
        print("PDF extraction error:", e)

    return text


# ---------------- TEXT PROCESSING ----------------

def clean_text(text):
    text = text.lower()
    text = re.sub(r"[^a-zA-Z0-9+#.\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def get_keywords(text):
    common_words = {
        "and", "or", "the", "a", "an", "to", "for", "with", "in", "on", "of",
        "is", "are", "be", "as", "by", "from", "this", "that", "will", "you",
        "your", "we", "our", "their", "have", "has", "at", "it", "job", "role",
        "candidate", "experience", "work", "team", "company", "required",
        "responsibilities", "requirements", "looking", "good", "strong",
        "knowledge", "skills", "ability"
    }

    words = clean_text(text).split()

    keywords = []
    for word in words:
        if len(word) > 2 and word not in common_words:
            keywords.append(word)

    return list(set(keywords))


def detect_skills(text):
    skills_library = [
        "java", "python", "javascript", "react", "react.js", "node", "node.js",
        "html", "css", "bootstrap", "tailwind", "spring", "springboot",
        "spring boot", "hibernate", "mysql", "sql", "mongodb", "postgresql",
        "flask", "django", "rest", "rest api", "api", "git", "github",
        "docker", "kubernetes", "aws", "azure", "linux", "oops", "dbms",
        "dsa", "data structures", "algorithms", "machine learning",
        "data analysis", "excel", "power bi", "tableau", "communication",
        "problem solving", "leadership", "agile", "scrum", "microservices",
        "testing", "junit", "jdbc", "servlet", "jsp", "c", "c++"
    ]

    text_clean = clean_text(text)
    found = []

    for skill in skills_library:
        if skill in text_clean:
            found.append(skill)

    return list(set(found))


# ---------------- ATS ANALYSIS ----------------

def generate_suggestions(resume_text, jd_text, missing_skills, score):
    suggestions = []

    resume_lower = clean_text(resume_text)

    if score < 40:
        suggestions.append("Your resume is weak for this role. Add more role-specific technical skills, projects, and keywords.")
    elif score < 70:
        suggestions.append("Your resume is average. Improve keyword matching and add measurable project achievements.")
    else:
        suggestions.append("Your resume is strong. Add more impact-based achievements to make it even better.")

    if missing_skills:
        suggestions.append("Add missing skills like: " + ", ".join(missing_skills[:8]) + ".")

    if "project" not in resume_lower:
        suggestions.append("Add at least 2-3 projects related to the target job role.")

    if "internship" not in resume_lower and "experience" not in resume_lower:
        suggestions.append("Add internship, training, freelance, or academic project experience.")

    if not any(word in resume_lower for word in ["improved", "developed", "created", "built", "designed", "implemented"]):
        suggestions.append("Use strong action verbs like Developed, Built, Designed, Implemented, Improved.")

    if not any(char.isdigit() for char in resume_text):
        suggestions.append("Add numbers in resume achievements, for example: improved speed by 30%, handled 500+ records, built 3 modules.")

    if "github" not in resume_lower:
        suggestions.append("Add GitHub profile link to improve technical credibility.")

    if "linkedin" not in resume_lower:
        suggestions.append("Add LinkedIn profile link.")

    if len(resume_text.split()) < 180:
        suggestions.append("Resume content is too short. Add more details about skills, projects, education, and achievements.")

    return suggestions


def analyze_ats(resume_text, job_description):
    resume_clean = clean_text(resume_text)
    jd_clean = clean_text(job_description)

    resume_keywords = get_keywords(resume_clean)
    jd_keywords = get_keywords(jd_clean)

    matched_keywords = []
    missing_keywords = []

    for keyword in jd_keywords:
        if keyword in resume_keywords or keyword in resume_clean:
            matched_keywords.append(keyword)
        else:
            missing_keywords.append(keyword)

    resume_skills = detect_skills(resume_text)
    jd_skills = detect_skills(job_description)

    matched_skills = []
    missing_skills = []

    for skill in jd_skills:
        if skill in resume_skills:
            matched_skills.append(skill)
        else:
            missing_skills.append(skill)

    if len(jd_keywords) == 0:
        keyword_score = 0
    else:
        keyword_score = int((len(matched_keywords) / len(jd_keywords)) * 100)

    if len(jd_skills) == 0:
        skill_score = keyword_score
    else:
        skill_score = int((len(matched_skills) / len(jd_skills)) * 100)

    length_score = 100 if len(resume_text.split()) >= 250 else 65

    ats_score = int((keyword_score * 0.45) + (skill_score * 0.40) + (length_score * 0.15))
    ats_score = max(0, min(100, ats_score))

    suggestions = generate_suggestions(resume_text, job_description, missing_skills, ats_score)

    if ats_score >= 80:
        strength = "Excellent Match"
    elif ats_score >= 65:
        strength = "Good Match"
    elif ats_score >= 45:
        strength = "Average Match"
    else:
        strength = "Weak Match"

    result = {
        "ats_score": ats_score,
        "keyword_score": keyword_score,
        "skill_score": skill_score,
        "strength": strength,
        "matched_keywords": matched_keywords[:20],
        "missing_keywords": missing_keywords[:20],
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "suggestions": suggestions
    }

    return result


# ---------------- RESUME GENERATOR ----------------

def generate_resume_content(data):
    name = data.get("name", "Your Name")
    email = data.get("email", "your.email@example.com")
    phone = data.get("phone", "Your Phone Number")
    linkedin = data.get("linkedin", "LinkedIn Profile")
    github = data.get("github", "GitHub Profile")
    role = data.get("role", "Software Developer")
    education = data.get("education", "MCA")
    skills = data.get("skills", "")
    projects = data.get("projects", "")
    experience = data.get("experience", "")
    job_description = data.get("job_description", "")

    role_lower = role.lower()
    jd_lower = job_description.lower()

    if "java" in role_lower or "java" in jd_lower:
        objective = (
            "Motivated MCA student with strong knowledge of Java, OOPs, SQL, "
            "web development, and backend technologies. Seeking an entry-level "
            "Java Developer role to apply programming skills, build scalable "
            "applications, and contribute to organizational growth."
        )

        suggested_skills = [
            "Java", "OOPs", "Spring Boot", "Hibernate", "REST API",
            "MySQL", "SQL", "HTML", "CSS", "JavaScript", "React.js",
            "Git", "GitHub", "DBMS", "Data Structures", "JDBC"
        ]

        project_ideas = [
            {
                "title": "Advanced ATS Resume Checker",
                "points": [
                    "Developed a full-stack ATS resume checker using React.js, Flask, and SQLite.",
                    "Implemented resume analysis based on keyword matching, missing skills, and ATS score calculation.",
                    "Designed a responsive dashboard to display smart suggestions, matched skills, and history records.",
                    "Integrated PDF resume upload and backend text extraction for automated analysis."
                ]
            },
            {
                "title": "Student Management System",
                "points": [
                    "Built a Java-based student management system to manage student records efficiently.",
                    "Implemented CRUD operations using Java, JDBC, and MySQL database.",
                    "Designed database tables for student details, courses, marks, and attendance.",
                    "Improved data handling and reduced manual record management effort."
                ]
            }
        ]

        certifications = [
            "Java Programming Certification",
            "SQL and Database Management",
            "Web Development Training"
        ]

    elif "data" in role_lower or "analyst" in role_lower or "data" in jd_lower:
        objective = (
            "Motivated MCA student with knowledge of data analysis, SQL, Excel, "
            "Python, and visualization tools. Seeking an entry-level Data Analyst "
            "role to analyze data, generate insights, and support business decisions."
        )

        suggested_skills = [
            "Python", "SQL", "Excel", "Power BI", "Data Analysis",
            "Data Cleaning", "Pandas", "NumPy", "Statistics",
            "MySQL", "Dashboard Creation", "Problem Solving"
        ]

        project_ideas = [
            {
                "title": "Sales Data Analysis Dashboard",
                "points": [
                    "Analyzed sales data using Python, SQL, and Excel to identify business trends.",
                    "Cleaned and transformed raw datasets for accurate reporting.",
                    "Created interactive dashboards to visualize revenue, profit, and customer behavior.",
                    "Generated insights to support data-driven decision making."
                ]
            },
            {
                "title": "Customer Churn Analysis",
                "points": [
                    "Performed data cleaning and exploratory data analysis on customer records.",
                    "Identified important factors affecting customer churn.",
                    "Created visual reports to support business decision making.",
                    "Improved understanding of customer behavior using analytical techniques."
                ]
            }
        ]

        certifications = [
            "Data Analysis Certification",
            "SQL Certification",
            "Excel / Power BI Training"
        ]

    else:
        objective = (
            f"Motivated MCA student seeking an entry-level {role} role to apply "
            "technical skills, problem-solving ability, and project experience "
            "to contribute effectively to organizational growth."
        )

        suggested_skills = [
            "Programming", "SQL", "Web Development", "Problem Solving",
            "Communication", "Git", "Database Management", "Teamwork"
        ]

        project_ideas = [
            {
                "title": "Academic Project",
                "points": [
                    "Developed a project based on real-world problem solving.",
                    "Implemented core modules using programming and database concepts.",
                    "Improved technical understanding through practical implementation.",
                    "Prepared documentation and tested project functionality."
                ]
            }
        ]

        certifications = [
            "Programming Certification",
            "Database Management Training",
            "Web Development Training"
        ]

    if skills.strip():
        final_skills = skills
    else:
        final_skills = ", ".join(suggested_skills)

    resume = {
        "name": name.upper(),
        "contact": f"{email} | {phone} | {linkedin} | {github}",
        "role": role,
        "career_objective": objective,
        "skills": final_skills,
        "education": education,
        "experience": experience if experience.strip() else "Fresher",
        "projects": projects if projects.strip() else project_ideas,
        "certifications": certifications,
        "strengths": [
            "Strong problem-solving ability",
            "Quick learner",
            "Good communication skills",
            "Team collaboration",
            "Attention to detail"
        ]
    }

    return resume


# ---------------- ROUTES ----------------

@app.route("/", methods=["GET"])
def home():
    return jsonify({"message": "Advanced ATS Resume Checker Backend Running"})


@app.route("/analyze", methods=["POST"])
def analyze():
    resume_text = ""
    job_description = ""

    if request.content_type and "multipart/form-data" in request.content_type:
        job_description = request.form.get("job_description", "")
        resume_text = request.form.get("resume_text", "")

        if "resume_file" in request.files:
            file = request.files["resume_file"]

            if file and file.filename != "":
                file_path = os.path.join(UPLOAD_FOLDER, file.filename)
                file.save(file_path)

                if file.filename.lower().endswith(".pdf"):
                    extracted_text = extract_text_from_pdf(file_path)
                    resume_text = extracted_text if extracted_text.strip() else resume_text

    else:
        data = request.get_json()
        resume_text = data.get("resume_text", "")
        job_description = data.get("job_description", "")

    if not resume_text.strip():
        return jsonify({"error": "Resume text or PDF is required"}), 400

    if not job_description.strip():
        return jsonify({"error": "Job description is required"}), 400

    result = analyze_ats(resume_text, job_description)

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO history 
        (resume_text, job_description, ats_score, matched_skills, missing_skills, suggestions)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        resume_text,
        job_description,
        result["ats_score"],
        ", ".join(result["matched_skills"]),
        ", ".join(result["missing_skills"]),
        " | ".join(result["suggestions"])
    ))

    conn.commit()
    conn.close()

    return jsonify(result)


@app.route("/history", methods=["GET"])
def history():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, job_description, ats_score, matched_skills, missing_skills, suggestions, created_at
        FROM history
        ORDER BY id DESC
    """)

    rows = cursor.fetchall()
    conn.close()

    data = []

    for row in rows:
        data.append({
            "id": row[0],
            "job_description": row[1],
            "ats_score": row[2],
            "matched_skills": row[3],
            "missing_skills": row[4],
            "suggestions": row[5],
            "created_at": row[6]
        })

    return jsonify(data)


@app.route("/clear-history", methods=["DELETE"])
def clear_history():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("DELETE FROM history")

    conn.commit()
    conn.close()

    return jsonify({"message": "History cleared successfully"})


@app.route("/generate-resume", methods=["POST"])
def generate_resume():
    data = request.get_json()

    if not data:
        return jsonify({"error": "Invalid data"}), 400

    resume = generate_resume_content(data)

    return jsonify(resume)


if __name__ == "__main__":
    app.run(debug=True, port=5000)