function ResumeUpload({ setResume }) {
  return (
    <>
      <h2>Upload Resume</h2>

      <input
        type="file"
        accept=".pdf,.docx,.txt"
        onChange={(e) => setResume(e.target.files[0])}
      />
    </>
  );
}

export default ResumeUpload;