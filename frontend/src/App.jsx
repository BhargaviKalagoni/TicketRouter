
import { useState } from "react";
import { BrowserRouter, Routes, Route } from "react-router-dom";

import Navbar from "./components/Navbar";
import ManagerLogin from "./components/ManagerLogin";
import SubmitTicket from "./pages/SubmitTicket";
import Dashboard from "./pages/Dashboard";
import AllTickets from "./pages/AllTickets";

import { setManagerKey } from "./services/api";

import "./App.css";

export default function App() {

  const [authenticated, setAuthenticated] = useState(false);

  function logout() {
    setManagerKey("");
    setAuthenticated(false);
  }

  function protectedPage(page) {
    return authenticated ? page : (
      <ManagerLogin
        onLogin={() => setAuthenticated(true)}
      />
    );
  }

  return (
    <BrowserRouter>

      <Navbar />

      <main className="main-content">

        {authenticated && (
          <button onClick={logout}>
            Manager Logout
          </button>
        )}

        <Routes>

          <Route
            path="/"
            element={<SubmitTicket />}
          />

          <Route
            path="/dashboard"
            element={protectedPage(<Dashboard />)}
          />

          <Route
            path="/tickets"
            element={protectedPage(<AllTickets />)}
          />

        </Routes>

      </main>

      <footer>
        TicketRouter | AI-Powered Support Ticket Routing
      </footer>

    </BrowserRouter>
  );
}
