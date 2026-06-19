def generate_suggestions(analysis):
    suggestions = []

    if analysis["ats_score"] < 60:
        suggestions.append(
            "Your resume needs improvement to pass ATS screening. Add more relevant job-specific keywords."
        )

    elif analysis["ats_score"] < 80:
        suggestions.append(
            "Your resume is decent, but adding missing skills and stronger project details can improve your score."
        )

    else:
        suggestions.append(
            "Your resume is strong for this job description. Make small improvements for better impact."
        )

    if analysis["missing_skills"]:
        suggestions.append(
            "Add missing skills if you have real knowledge of them: "
            + ", ".join(analysis["missing_skills"])
        )

    if analysis["missing_sections"]:
        suggestions.append(
            "Add or rename these resume sections using standard ATS-friendly headings: "
            + ", ".join(analysis["missing_sections"])
        )

    suggestions.append("Use simple formatting. Avoid tables, images, icons, and complex designs.")
    suggestions.append("Add measurable achievements in projects, such as accuracy, performance improvement, or number of users.")
    suggestions.append("Include GitHub, LinkedIn, email, and phone number clearly at the top.")
    suggestions.append("Customize your resume for each job description instead of using the same resume everywhere.")

    return suggestions