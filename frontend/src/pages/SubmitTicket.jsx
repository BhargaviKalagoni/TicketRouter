
import { useState } from "react";
import api from "../services/api";

export default function SubmitTicket() {
  const [form, setForm] = useState({
    customer_name: "",
    customer_email: "",
    subject: "",
    description: "",
    priority: "Medium",
  });

  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleChange = (e) => {
    setForm({
      ...form,
      [e.target.name]: e.target.value,
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await api.post("/api/tickets", form);
      setResult(response.data);
    } catch (err) {
      console.error("Submission error:", err);

      setError(
        "Submission failed: " +
        (err.response
          ? err.response.status + " " +
            JSON.stringify(err.response.data)
          : err.message)
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page">
      <h1>Submit a Support Ticket</h1>

      <form onSubmit={handleSubmit}>

        <label>Customer Name</label>
        <input
          name="customer_name"
          value={form.customer_name}
          onChange={handleChange}
          required
          minLength={2}
        />

        <label>Email Address</label>
        <input
          type="email"
          name="customer_email"
          value={form.customer_email}
          onChange={handleChange}
          required
        />

        <label>Subject</label>
        <input
          name="subject"
          value={form.subject}
          onChange={handleChange}
          required
        />

        <label>Description</label>
        <textarea
          name="description"
          value={form.description}
          onChange={handleChange}
          required
          minLength={3}
        />

        <label>Priority</label>
        <select
          name="priority"
          value={form.priority}
          onChange={handleChange}
        >
          <option>Low</option>
          <option>Medium</option>
          <option>High</option>
        </select>

        <button type="submit" disabled={loading}>
          {loading ? "Submitting..." : "Submit Ticket"}
        </button>

      </form>

      {error && <p className="error">{error}</p>}

      {result && (
        <div className="result">
          <h2>Ticket Submitted Successfully</h2>

          <p>Ticket Number: {result.ticket_number}</p>
          <p>Predicted Queue: {result.predicted_queue}</p>
          <p>Assigned Queue: {result.assigned_queue}</p>
          <p>
            Confidence:
            {" "}{(result.confidence * 100).toFixed(2)}%
          </p>
          <p>
            Manual Review:
            {" "}{result.needs_review ? "Required" : "Not Required"}
          </p>
        </div>
      )}
    </div>
  );
}
