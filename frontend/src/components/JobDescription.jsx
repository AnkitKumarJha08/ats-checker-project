function JobDescription({ jobDescription, setJobDescription }) {
  return (
    <>
      <h2>Job Description</h2>

      <textarea
        placeholder="Paste job description here..."
        value={jobDescription}
        onChange={(e) => setJobDescription(e.target.value)}
      ></textarea>
    </>
  );
}

export default JobDescription;