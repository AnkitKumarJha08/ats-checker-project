function ResultDashboard({ result, downloadReport }) {
  return (
    <section className="card result-card">
      <h2>ATS Analysis Result</h2>

      <div className="score-box">
        <h3>{result.analysis.ats_score}%</h3>
        <p>ATS Score</p>
      </div>

      <h3>Score Breakdown</h3>

      <div className="breakdown">
        {Object.entries(result.analysis.score_breakdown).map(([key, value]) => (
          <div className="breakdown-item" key={key}>
            <span>{key.replaceAll("_", " ")}</span>
            <strong>{value}</strong>
          </div>
        ))}
      </div>

      <h3>Matched Skills</h3>

      <div className="tags">
        {result.analysis.matched_skills.length > 0 ? (
          result.analysis.matched_skills.map((skill) => (
            <span className="tag success" key={skill}>
              {skill}
            </span>
          ))
        ) : (
          <p>No matched skills found.</p>
        )}
      </div>

      <h3>Missing Skills</h3>

      <div className="tags">
        {result.analysis.missing_skills.length > 0 ? (
          result.analysis.missing_skills.map((skill) => (
            <span className="tag danger" key={skill}>
              {skill}
            </span>
          ))
        ) : (
          <p>No missing skills found.</p>
        )}
      </div>

      <h3>Missing Sections</h3>

      <div className="tags">
        {result.analysis.missing_sections.length > 0 ? (
          result.analysis.missing_sections.map((section) => (
            <span className="tag warning" key={section}>
              {section}
            </span>
          ))
        ) : (
          <p>All important sections found.</p>
        )}
      </div>

      <h3>Suggestions</h3>

      <ul className="suggestions">
        {result.suggestions.map((item, index) => (
          <li key={index}>{item}</li>
        ))}
      </ul>

      <button className="download-btn" onClick={downloadReport}>
        Download PDF Report
      </button>
    </section>
  );
}

export default ResultDashboard;