
import { useState } from "react";
import api, { setManagerKey } from "../services/api";

export default function ManagerLogin({ onLogin }) {
  const [key, setKey] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleLogin(e) {
    e.preventDefault();
    setError("");
    setLoading(true);

    setManagerKey(key);

    try {
      await api.get("/api/dashboard");
      setKey("");
      onLogin();
    } catch {
      setManagerKey("");
      setError("Login failed. Check your manager key.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="card">
      <h2>Manager Login</h2>

      <form onSubmit={handleLogin}>
        <label>Manager Access Key</label>

        <input
          type="password"
          value={key}
          onChange={(e) => setKey(e.target.value)}
          placeholder="Enter manager key"
          required
        />

        <button type="submit" disabled={loading}>
          {loading ? "Verifying..." : "Login"}
        </button>

        {error && <p>{error}</p>}
      </form>
    </div>
  );
}
