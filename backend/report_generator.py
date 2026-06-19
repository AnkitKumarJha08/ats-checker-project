from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors


def generate_pdf_report(analysis, suggestions, output_path):
    doc = SimpleDocTemplate(output_path, pagesize=A4)

    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph("ATS Resume Analysis Report", styles["Title"]))
    story.append(Spacer(1, 12))

    story.append(Paragraph(f"ATS Score: {analysis['ats_score']}%", styles["Heading2"]))
    story.append(Paragraph(f"Content Similarity Score: {analysis['similarity_score']}%", styles["Normal"]))
    story.append(Spacer(1, 12))

    breakdown_data = [["Category", "Score"]]

    for key, value in analysis["score_breakdown"].items():
        breakdown_data.append([key.replace("_", " ").title(), str(value)])

    table = Table(breakdown_data)

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ("GRID", (0, 0), (-1, -1), 1, colors.black),
        ("PADDING", (0, 0), (-1, -1), 8),
    ]))

    story.append(table)
    story.append(Spacer(1, 12))

    story.append(Paragraph("Matched Skills", styles["Heading3"]))
    story.append(Paragraph(", ".join(analysis["matched_skills"]) or "No matched skills found", styles["Normal"]))
    story.append(Spacer(1, 10))

    story.append(Paragraph("Missing Skills", styles["Heading3"]))
    story.append(Paragraph(", ".join(analysis["missing_skills"]) or "No missing skills found", styles["Normal"]))
    story.append(Spacer(1, 10))

    story.append(Paragraph("Missing Resume Sections", styles["Heading3"]))
    story.append(Paragraph(", ".join(analysis["missing_sections"]) or "All important sections found", styles["Normal"]))
    story.append(Spacer(1, 10))

    story.append(Paragraph("Improvement Suggestions", styles["Heading3"]))

    for suggestion in suggestions:
        story.append(Paragraph("• " + suggestion, styles["Normal"]))

    doc.build(story)

    return output_path