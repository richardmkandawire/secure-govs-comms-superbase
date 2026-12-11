const API_BASE = (import.meta.env.VITE_API_URL || "")
  .trim()
  .replace(/\/+$/, "");

let memoryCsrfToken = "";

function getCookie(name) {
  if (typeof document === "undefined" || !document.cookie) return "";
  const part = document.cookie
    .split("; ")
    .find((c) => c.startsWith(name + "="));
  return part ? decodeURIComponent(part.split("=")[1]) : "";
}

function getCsrfToken() {
  return getCookie("csrftoken") || memoryCsrfToken;
}

function storeCsrfToken(data, res) {
  const headerToken = res.headers.get("x-csrftoken");
  if (headerToken) {
    memoryCsrfToken = headerToken;
  }
  if (data && typeof data === "object") {
    const bodyToken = data.csrftoken || data.csrfToken || data.csrf_token;
    if (typeof bodyToken === "string" && bodyToken) {
      memoryCsrfToken = bodyToken;
    }
  }
}

function firstError(d) {
  if (!d || typeof d !== "object") return "";
  for (const [key, value] of Object.entries(d)) {
    const msg = Array.isArray(value) ? value[0] : value;
    if (typeof msg === "string") {
      return key === "non_field_errors"
        ? msg
        : `${key.replaceAll("_", " ")}: ${msg}`;
    }
  }
  return "";
}

export async function api(path, { method = "GET", body, isForm = false } = {}) {
  const normalizedPath = path.startsWith("/") ? path : `/${path}`;
  const url = `${API_BASE}/api${normalizedPath}`;

  const headers = {};
  if (!isForm) headers["Content-Type"] = "application/json";
  if (method.toUpperCase() !== "GET") {
    const csrfToken = getCsrfToken();
    if (csrfToken) headers["X-CSRFToken"] = csrfToken;
  }

  const res = await fetch(url, {
    method,
    headers,
    credentials: "include",
    body: isForm ? body : body ? JSON.stringify(body) : undefined,
  });

  const data = res.status === 204 ? null : await res.json().catch(() => null);
  storeCsrfToken(data, res);

  if (!res.ok) {
    const err = new Error(
      data?.detail || firstError(data) || "Something went wrong. Please try again."
    );
    err.status = res.status;
    err.data = data;
    throw err;
  }

  return data;
}

export const ensureCsrf = () => api("/auth/csrf/");