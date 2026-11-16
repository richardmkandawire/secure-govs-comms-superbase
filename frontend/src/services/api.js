function getCookie(name) {
  const part = document.cookie.split("; ").find((c) => c.startsWith(name + "="));
  return part ? decodeURIComponent(part.split("=")[1]) : "";
}

function firstError(d) {
  if (!d || typeof d !== "object") return "";
  for (const [key, value] of Object.entries(d)) {
    const msg = Array.isArray(value) ? value[0] : value;
    if (typeof msg === "string") {
      return key === "non_field_errors" ? msg : `${key.replaceAll("_", " ")}: ${msg}`;
    }
  }
  return "";
}

export async function api(path, { method = "GET", body, isForm = false } = {}) {
  const headers = {};
  if (!isForm) headers["Content-Type"] = "application/json";
  if (method !== "GET") headers["X-CSRFToken"] = getCookie("csrftoken");

  const res = await fetch("/api" + path, {
    method,
    headers,
    credentials: "same-origin",
    body: isForm ? body : (body ? JSON.stringify(body) : undefined),
  });

  const data = res.status === 204 ? null : await res.json().catch(() => null);
  if (!res.ok) {
    const err = new Error(data?.detail || firstError(data) || "Something went wrong. Please try again.");
    err.status = res.status;
    throw err;
  }
  return data;
}

export const ensureCsrf = () => api("/auth/csrf/");