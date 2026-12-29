
import { useState, useEffect } from "react";
import api from "../services/api";

export default function AllTickets() {

  const [tickets, setTickets] = useState([]);
  const [status, setStatus] = useState("");
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(true);

  const fetchTickets = async (filter = "") => {
    setLoading(true);
    setError("");

    try {
      const response = await api.get("/api/tickets", {
        params: filter ? { status: filter } : {}
      });

      setTickets(response.data.tickets);

    } catch {
      setError("Unable to load tickets.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchTickets(status);
  }, [status]);

  const updateTicket = async (ticket) => {

    setError("");
    setMessage("");

    try {
      await api.patch(
        `/api/tickets/${ticket.ticket_number}`,
        {
          assigned_queue: ticket.assigned_queue,
          status: ticket.status
        }
      );

      setMessage(
        "Ticket updated successfully."
      );
      await fetchTickets(status);

    } catch {
      setError("Unable to update ticket.");
    }
  };

  const handleChange = (id, field, value) => {

    setTickets((previous) =>
      previous.map((ticket) =>
        ticket.id === id
          ? { ...ticket, [field]: value }
          : ticket
      )
    );
  };

  return (
    <div className="page">

      <h1>All Tickets</h1>

      <label>Filter tickets (view only)</label>

      <select
        value={status}
        onChange={(e) => setStatus(e.target.value)}
      >
        <option value="">All Tickets</option>
        <option>Open</option>
        <option>In Progress</option>
        <option>Resolved</option>
      </select>

      {error && <p className="error">{error}</p>}
      {message && <p className="result">{message}</p>}

      {loading ? (
        <p>Loading tickets...</p>
      ) : tickets.length === 0 ? (
        <p>No tickets found.</p>
      ) : (

        <div className="table-container">

          <table>

            <thead>
              <tr>
                <th>Ticket Number</th>
                <th>Customer</th>
                <th>Subject</th>
                <th>Priority</th>
                <th>Predicted Queue</th>
                <th>Confidence</th>
                <th>Assigned Queue</th>
                <th>Manual Review</th>
                <th>Change Ticket Status</th>
                <th>Action</th>
              </tr>
            </thead>

            <tbody>

              {tickets.map((ticket) => (

                <tr key={ticket.id}>

                  <td>{ticket.ticket_number}</td>
                  <td>{ticket.customer_name}</td>
                  <td>{ticket.subject}</td>
                  <td>{ticket.priority}</td>
                  <td>{ticket.predicted_queue}</td>

                  <td>
                    {(ticket.confidence * 100).toFixed(2)}%
                  </td>

                  <td>

<select
  value={ticket.assigned_queue}
  onChange={(e) =>
    handleChange(
      ticket.id,
      "assigned_queue",
      e.target.value
    )
  }
>
<option value="Billing and Payments">Billing and Payments</option>
<option value="Customer Service">Customer Service</option>
<option value="IT Support">IT Support</option>
<option value="Product Support">Product Support</option>
<option value="Returns and Exchanges">Returns and Exchanges</option>
<option value="Technical Support">Technical Support</option>
<option value="Manual Review">Manual Review</option>
</select>

                  </td>

                  <td>
                    {ticket.needs_review ? "Required" : "No"}
                  </td>

                  <td>
                    <select
                      value={ticket.status}
                      onChange={(e) =>
                        handleChange(
                          ticket.id,
                          "status",
                          e.target.value
                        )
                      }
                    >
                      <option>Open</option>
                      <option>In Progress</option>
                      <option>Resolved</option>
                    </select>
                  </td>

                  <td>
                    <button
                      onClick={() => updateTicket(ticket)}
                    >
                      Update Status
                    </button>

                    <button
                      type="button"
                      disabled={ticket.status === "Resolved"}
                      onClick={() =>
                        updateTicket({
                          ...ticket,
                          status: "Resolved"
                        })
                      }
                    >
                      Resolve Ticket
                    </button>
                  </td>

                </tr>

              ))}

            </tbody>

          </table>

        </div>

      )}

    </div>
  );
}
