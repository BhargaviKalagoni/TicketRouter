
import { useState, useEffect } from "react";
import api from "../services/api";

import {
  Ticket,
  FolderOpen,
  CheckCircle,
  ClipboardList
} from "lucide-react";

import {
  PieChart,
  Pie,
  Cell,
  Tooltip,
  Legend,
  ResponsiveContainer
} from "recharts";

const COLORS = [
  "#2563eb",
  "#16a34a",
  "#f59e0b",
  "#9333ea",
  "#ef4444",
  "#0891b2",
  "#64748b"
];

export default function Dashboard() {

  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {

    const fetchDashboard = async () => {
      try {
        const response = await api.get("/api/dashboard");
        setData(response.data);
      } catch (err) {
        setError("Unable to load dashboard.");
      } finally {
        setLoading(false);
      }
    };

    fetchDashboard();

  }, []);

  if (loading) {
    return <p>Loading dashboard...</p>;
  }

  if (error) {
    return <p className="error">{error}</p>;
  }

  const cards = [
    {
      title: "Total Tickets",
      value: data.total_tickets,
      icon: Ticket
    },
    {
      title: "Open Tickets",
      value: data.open_tickets,
      icon: FolderOpen
    },
    {
      title: "Resolved Tickets",
      value: data.resolved_tickets,
      icon: CheckCircle
    },
    {
      title: "Manual Review",
      value: data.manual_review,
      icon: ClipboardList
    }
  ];

  return (
    <div className="page">

      <h1>Manager Dashboard</h1>

      <div className="dashboard-grid">

        {cards.map((card) => {
          const Icon = card.icon;

          return (
            <div className="stat-card" key={card.title}>
              <Icon size={28} />
              <h3>{card.title}</h3>
              <h2>{card.value}</h2>
            </div>
          );
        })}

      </div>

      <div className="stat-card">
        <h3>Average Model Confidence</h3>
        <h2>
          {(data.average_confidence * 100).toFixed(2)}%
        </h2>
      </div>

      <div className="chart-card">

        <h2>Department-wise Tickets</h2>

        {data.departments.length === 0 ? (
          <p>No tickets available.</p>
        ) : (
          <ResponsiveContainer width="100%" height={350}>
            <PieChart>
              <Pie
                data={data.departments}
                dataKey="count"
                nameKey="department"
                outerRadius={110}
                innerRadius={65}
              >
                {data.departments.map((entry, index) => (
                  <Cell
                    key={entry.department}
                    fill={COLORS[index % COLORS.length]}
                  />
                ))}
              </Pie>

              <Tooltip />
              <Legend />

            </PieChart>
          </ResponsiveContainer>
        )}

      </div>

    </div>
  );
}
