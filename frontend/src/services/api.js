
import axios from "axios";

let managerKey = "";

export function setManagerKey(key) {
  managerKey = key;
}

export const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "",
  timeout: 30000
});

api.interceptors.request.use((config) => {
  const method = (config.method || "get").toLowerCase();

  const protectedRequest =
    config.url === "/api/dashboard" ||
    (config.url === "/api/tickets" && method === "get") ||
    (config.url?.startsWith("/api/tickets/") &&
      method === "patch");

  if (protectedRequest && managerKey) {
    config.headers["X-Manager-Key"] = managerKey;
  }

  return config;
});

export default api;
