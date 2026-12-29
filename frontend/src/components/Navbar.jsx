
import { NavLink } from "react-router-dom";
import { Ticket, LayoutDashboard, ClipboardList } from "lucide-react";

export default function Navbar() {
  return (
    <nav className="navbar">

      <div className="brand">
        <Ticket size={28} />
        <span>TicketRouter</span>
      </div>

      <div className="nav-links">

        <NavLink to="/" end>
          <Ticket size={18} />
          Submit Ticket
        </NavLink>

        <NavLink to="/dashboard">
          <LayoutDashboard size={18} />
          Dashboard
        </NavLink>

        <NavLink to="/tickets">
          <ClipboardList size={18} />
          All Tickets
        </NavLink>

      </div>

    </nav>
  );
}
