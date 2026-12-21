
import React, { useState } from "react";

const API_URL = "http://127.0.0.1:8000";

function HungProcessDetector() {
  const [pid, setPid] = useState("11216");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const checkProcess = async () => {
    if (!pid || Number(pid) <= 0) {
      setError("Enter a valid process ID.");
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await fetch(
        `${API_URL}/hung-process/${Number(pid)}`
      );

      if (!response.ok) {
        throw new Error(`Server returned ${response.status}`);
      }

      const data = await response.json();
      setResult(data);
    } catch (err) {
      setError(err.message || "Unable to check process.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{
      background: "#1e293b",
      color: "#f8fafc",
      padding: "20px",
      borderRadius: "12px",
      marginTop: "20px"
    }}>
      <h2>Hung Process Detector</h2>

      <p>Check whether a monitored process is responsive.</p>

      <input
        type="number"
        value={pid}
        onChange={(e) => setPid(e.target.value)}
        placeholder="Enter PID"
        style={{
          padding: "10px",
          width: "180px",
          marginRight: "10px",
          borderRadius: "6px",
          border: "1px solid #64748b"
        }}
      />

      <button
        onClick={checkProcess}
        disabled={loading}
        style={{
          padding: "10px 16px",
          background: "#2563eb",
          color: "white",
          border: "none",
          borderRadius: "6px",
          cursor: "pointer"
        }}
      >
        {loading ? "Checking..." : "Check Process"}
      </button>

      {error && (
        <p style={{ color: "#f87171" }}>{error}</p>
      )}

      {result && (
        <div style={{ marginTop: "20px" }}>
          <h3>
            Process Status:{" "}
            <span style={{
              color:
                result.status === "responsive"
                  ? "#4ade80"
                  : result.status === "unresponsive"
                  ? "#f87171"
                  : "#facc15"
            }}>
              {result.status?.toUpperCase()}
            </span>
          </h3>

          <p>PID: {result.pid}</p>
          <p>Process: {result.process_name || "Unknown"}</p>
          <p>
            Seconds since heartbeat:{" "}
            {result.seconds_since_heartbeat ?? "N/A"}
          </p>
          <p>
            Timeout: {result.timeout_seconds ?? "N/A"} seconds
          </p>

          {result.thread_dump && (
            <>
              <h3>Captured Thread Dump</h3>
              <pre style={{
                background: "#0f172a",
                color: "#cbd5e1",
                padding: "15px",
                borderRadius: "8px",
                overflowX: "auto",
                whiteSpace: "pre-wrap",
                fontSize: "12px"
              }}>
                {result.thread_dump.thread_dump ||
                  JSON.stringify(result.thread_dump, null, 2)}
              </pre>
            </>
          )}
        </div>
      )}
    </div>
  );
}

export default HungProcessDetector;
