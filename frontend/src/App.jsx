import React, { useEffect, useState } from "react";
import "./App.css";

const API_URL = "http://127.0.0.1:5000";

function App() {
  const [resumeText, setResumeText] = useState("");
  const [jobDescription, setJobDescription] = useState("");
  const [resumeFile, setResumeFile] = useState(null);
  const [result, setResult] = useState(null);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);

  const analyzeResume = async () => {
    if (!resumeText.trim() && !resumeFile) {
      alert("Please paste resume text or upload PDF resume");
      return;
    }

    if (!jobDescription.trim()) {
      alert("Please enter job description");
      return;
    }

    try {
      setLoading(true);

      const formData = new FormData();
      formData.append("resume_text", resumeText);
      formData.append("job_description", jobDescription);

      if (resumeFile) {
        formData.append("resume_file", resumeFile);
      }

      const response = await fetch(`${API_URL}/analyze`, {
        method: "POST",
        body: formData,
      });

      const data = await response.json();

      if (!response.ok) {
        alert(data.error || "Something went wrong");
        return;
      }

      setResult(data);
      fetchHistory();
    } catch (error) {
      console.error(error);
      alert("Backend is not connected. Run Flask backend first.");
    } finally {
      setLoading(false);
    }
  };

  const fetchHistory = async () => {
    try {
      const response = await fetch(`${API_URL}/history`);
      const data = await response.json();
      setHistory(Array.isArray(data) ? data : []);
    } catch (error) {
      console.error("History error:", error);
    }
  };

  const clearHistory = async () => {
    try {
      await fetch(`${API_URL}/clear-history`, {
        method: "DELETE",
      });

      setHistory([]);
    } catch (error) {
      alert("History not cleared");
    }
  };

  const resetAll = () => {
    setResumeText("");
    setJobDescription("");
    setResumeFile(null);
    setResult(null);

    const fileInput = document.getElementById("resumeFile");
    if (fileInput) fileInput.value = "";
  };

  useEffect(() => {
    fetchHistory();
  }, []);

  const score = result?.ats_score || 0;

  return (
    <div className="app">
      <div className="background-blur blur-one"></div>
      <div className="background-blur blur-two"></div>

      <div className="container">
        <header className="hero">
          <div className="hero-left">
            <span className="top-badge">AI Powered MCA Project</span>
            <h1>Advanced ATS Resume Checker</h1>
            <p>
              Upload your resume PDF or paste text, compare it with a job
              description, and get ATS score, keyword analysis, skill gap, and
              smart suggestions.
            </p>

            <div className="hero-stats">
              <div>
                <strong>PDF</strong>
                <span>Upload</span>
              </div>
              <div>
                <strong>ATS</strong>
                <span>Score</span>
              </div>
              <div>
                <strong>AI</strong>
                <span>Suggestions</span>
              </div>
            </div>
          </div>

          <div className="hero-card">
            <div className="mini-circle">ATS</div>
            <h3>Smart Resume Analyzer</h3>
            <p>React + Flask + SQLite</p>
          </div>
        </header>

        <main className="grid-layout">
          <section className="glass-card input-panel">
            <div className="section-heading">
              <span>01</span>
              <div>
                <h2>Upload Resume</h2>
                <p>PDF upload or paste resume text manually</p>
              </div>
            </div>

            <div className="upload-box">
              <input
                id="resumeFile"
                type="file"
                accept=".pdf"
                onChange={(e) => setResumeFile(e.target.files[0])}
              />

              <div className="upload-content">
                <div className="upload-icon">📄</div>
                <h3>
                  {resumeFile ? resumeFile.name : "Upload Resume PDF"}
                </h3>
                <p>Only PDF file supported</p>
              </div>
            </div>

            <div className="or-divider">
              <span>OR</span>
            </div>

            <div className="form-group">
              <label>Resume Text</label>
              <textarea
                value={resumeText}
                onChange={(e) => setResumeText(e.target.value)}
                placeholder="Paste your resume text here..."
              ></textarea>
            </div>

            <div className="form-group">
              <label>Job Description</label>
              <textarea
                value={jobDescription}
                onChange={(e) => setJobDescription(e.target.value)}
                placeholder="Example: Java Developer role requiring Java, Spring Boot, SQL, REST API, Git, OOPs..."
              ></textarea>
            </div>

            <div className="button-row">
              <button className="analyze-btn" onClick={analyzeResume}>
                {loading ? "Analyzing Resume..." : "✨ Analyze Resume"}
              </button>

              <button className="reset-btn" onClick={resetAll}>
                Reset
              </button>
            </div>
          </section>

          <section className="glass-card result-panel">
            <div className="section-heading">
              <span>02</span>
              <div>
                <h2>Advanced Result</h2>
                <p>Score, skills, keywords and smart suggestions</p>
              </div>
            </div>

            {!result ? (
              <div className="empty-result">
                <div className="empty-animation">🧠</div>
                <h3>No result yet</h3>
                <p>Upload resume and job description to generate ATS report.</p>
              </div>
            ) : (
              <>
                <div className="score-area">
                  <div
                    className="score-circle"
                    style={{
                      background: `conic-gradient(#7c3aed ${score * 3.6}deg, #e5e7eb 0deg)`,
                    }}
                  >
                    <div className="score-inner">
                      <strong>{score}%</strong>
                      <span>ATS Score</span>
                    </div>
                  </div>

                  <div className="score-info">
                    <span className="match-badge">{result.strength}</span>
                    <h3>
                      {score >= 80
                        ? "Excellent resume match"
                        : score >= 65
                        ? "Good resume match"
                        : score >= 45
                        ? "Average resume match"
                        : "Needs improvement"}
                    </h3>
                    <p>
                      Keyword Score: {result.keyword_score}% | Skill Score:{" "}
                      {result.skill_score}%
                    </p>
                  </div>
                </div>

                <div className="metric-grid">
                  <div className="metric-card">
                    <h4>Matched Skills</h4>
                    <strong>{result.matched_skills?.length || 0}</strong>
                  </div>

                  <div className="metric-card">
                    <h4>Missing Skills</h4>
                    <strong>{result.missing_skills?.length || 0}</strong>
                  </div>

                  <div className="metric-card">
                    <h4>Keywords Found</h4>
                    <strong>{result.matched_keywords?.length || 0}</strong>
                  </div>
                </div>

                <div className="analysis-block">
                  <h3>Matched Skills</h3>
                  <div className="tags">
                    {result.matched_skills?.length > 0 ? (
                      result.matched_skills.map((skill, index) => (
                        <span className="tag green" key={index}>
                          {skill}
                        </span>
                      ))
                    ) : (
                      <p>No matched skills found</p>
                    )}
                  </div>
                </div>

                <div className="analysis-block">
                  <h3>Missing Skills</h3>
                  <div className="tags">
                    {result.missing_skills?.length > 0 ? (
                      result.missing_skills.map((skill, index) => (
                        <span className="tag red" key={index}>
                          {skill}
                        </span>
                      ))
                    ) : (
                      <p>No missing skills found</p>
                    )}
                  </div>
                </div>

                <div className="analysis-block">
                  <h3>Missing Keywords</h3>
                  <div className="tags">
                    {result.missing_keywords?.length > 0 ? (
                      result.missing_keywords.slice(0, 15).map((word, index) => (
                        <span className="tag orange" key={index}>
                          {word}
                        </span>
                      ))
                    ) : (
                      <p>No missing keywords found</p>
                    )}
                  </div>
                </div>

                <div className="suggestion-box">
                  <h3>Smart Suggestions</h3>
                  <ul>
                    {result.suggestions?.map((suggestion, index) => (
                      <li key={index}>{suggestion}</li>
                    ))}
                  </ul>
                </div>
              </>
            )}
          </section>
        </main>

        <section className="glass-card history-panel">
          <div className="history-top">
            <div className="section-heading no-margin">
              <span>03</span>
              <div>
                <h2>ATS History</h2>
                <p>Saved automatically in SQLite database</p>
              </div>
            </div>

            <button className="clear-btn" onClick={clearHistory}>
              🗑 Clear History
            </button>
          </div>

          {history.length === 0 ? (
            <p className="no-history">No previous checks available.</p>
          ) : (
            <div className="history-grid">
              {history.map((item) => (
                <div className="history-card" key={item.id}>
                  <div>
                    <h3>{item.ats_score}%</h3>
                    <p>{item.job_description?.slice(0, 120)}...</p>
                  </div>
                  <span>{item.created_at}</span>
                </div>
              ))}
            </div>
          )}
        </section>

        <footer>
          Advanced ATS Resume Checker | React.js + Flask + SQLite | MCA Project
        </footer>
      </div>
    </div>
  );
}

export default App;