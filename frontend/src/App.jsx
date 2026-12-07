
import { useState } from "react";
import axios from "axios";
import "./App.css";

const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

function App() {
  const [url, setUrl] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [downloading, setDownloading] = useState(false);

  const handleAnalyze = async () => {
    if (!url.trim()) {
      setResult({
        status: "error",
        message: "Please enter a media URL."
      });
      return;
    }

    setLoading(true);
    setResult(null);

    try {
      const response = await axios.post(`${API}/analyze`, { url });
      setResult(response.data);
    } catch {
      setResult({
        status: "error",
        message: "Unable to connect to MediaX backend."
      });
    } finally {
      setLoading(false);
    }
  };

  const handleDownload = async () => {
    setDownloading(true);

    try {
      const response = await axios.post(`${API}/download`, { url });

      setResult(previous => ({
        ...previous,
        download: response.data
      }));
    } catch (error) {
      setResult(previous => ({
        ...previous,
        downloadError:
          error.response?.data?.detail ||
          "Unable to download this media."
      }));
    } finally {
      setDownloading(false);
    }
  };

  const previewUrl = result?.download?.filename
    ? `${API}/files/${encodeURIComponent(result.download.filename)}`
    : null;

  const isImage = result?.download?.filename
    ? /\.(jpg|jpeg|png|gif|webp)$/i.test(result.download.filename)
    : false;

  const isVideo = result?.download?.filename
    ? /\.(mp4|webm)$/i.test(result.download.filename)
    : false;

  return (
    <div className="app">
      <nav className="navbar">
        <h2 className="logo">Media<span>X</span></h2>
        <div className="nav-links">
          <a href="#home">Home</a>
          <a href="#features">Features</a>
          <a href="#about">About</a>
        </div>
      </nav>

      <main id="home" className="hero">
        <div className="tag">YOUR ALL-IN-ONE MEDIA HUB</div>

        <h1>
          Everything Media.<br />
          <span>One Platform.</span>
        </h1>

        <p>Analyze and download supported image and video URLs.</p>

        <div className="url-box">
          <input
            type="text"
            placeholder="Paste your media URL here..."
            value={url}
            onChange={e => {
              setUrl(e.target.value);
              setResult(null);
            }}
          />

          <button onClick={handleAnalyze} disabled={loading}>
            {loading ? "Analyzing..." : "Analyze URL"}
          </button>
        </div>

        {result && (
          <div className="file-info">
            <h3>
              {result.status === "success"
                ? "Analysis Successful!"
                : "Analysis Failed"}
            </h3>

            <p>Website: {result.platform || "Unknown"}</p>
            <p>Media Type: {result.media_type || "Unknown"}</p>
            <p>File Extension: {result.file_extension || "Unknown"}</p>
            <p>{result.message}</p>

            {result.status === "success" && (
              <button onClick={handleDownload} disabled={downloading}>
                {downloading ? "Downloading..." : "Download Media"}
              </button>
            )}

            {result.download && (
              <div className="media-preview">
                <h2>Your Downloaded Media</h2>

                {isImage && (
                  <img
                    src={previewUrl}
                    alt="Downloaded media"
                    style={{
                      display: "block",
                      width: "100%",
                      maxWidth: "1000px",
                      maxHeight: "75vh",
                      objectFit: "contain",
                      margin: "20px auto",
                      borderRadius: "12px"
                    }}
                  />
                )}

                {isVideo && (
                  <video
                    src={previewUrl}
                    controls
                    style={{
                      display: "block",
                      width: "100%",
                      maxWidth: "1000px",
                      maxHeight: "75vh",
                      margin: "20px auto",
                      borderRadius: "12px"
                    }}
                  />
                )}

                <p>File: {result.download.filename}</p>
                <p>Saved to: {result.download.saved_to}</p>

                <a
                  href={previewUrl}
                  download={result.download.filename}
                >
                  Download File Again
                </a>
              </div>
            )}

            {result.downloadError && (
              <p>{result.downloadError}</p>
            )}
          </div>
        )}

        <p className="supported">Images · Videos · Audio</p>
      </main>

      <section id="features" className="features">
        <h2>Explore MediaX</h2>

        <div className="cards">
          <div className="card">
            <h3>Image Detection</h3>
            <p>Identify supported image files.</p>
          </div>

          <div className="card">
            <h3>Video Detection</h3>
            <p>Identify supported video files.</p>
          </div>

          <div className="card">
            <h3>Media Download</h3>
            <p>Download supported media files.</p>
          </div>
        </div>
      </section>

      <footer id="about">
        <h2>MediaX</h2>
        <p>One platform. All your media.</p>
        <p>© 2026 MediaX. All rights reserved.</p>
      </footer>
    </div>
  );
}

export default App;
