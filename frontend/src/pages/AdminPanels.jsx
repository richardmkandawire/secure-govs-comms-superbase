import { useCallback, useEffect, useState } from "react";
import { api } from "./apiClient";
import { fullName, when } from "./Messages";

const ROLES = [["staff", "Staff"], ["dept_head", "Department head"], ["admin", "Administrator"], ["citizen", "Citizen"]];
const METHOD_NAMES = { face: "Face", passkey: "Passkey", totp: "Authenticator", backup: "Backup codes" };

function useLoad(path) {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");
  const load = useCallback(() => api(path).then((d) => { setData(d); setError(""); }).catch((e) => setError(e.message)), [path]);
  useEffect(() => { load(); }, [load]);
  return { data, error, load, setError };
}

export function AdminOverview({ onGo }) {
  const { data, error } = useLoad("/admin/summary/");
  if (error) return <p className="error">{error}</p>;
  if (!data) return <p className="hint">Loading...</p>;
  return (
    <>
      <div className="tiles">
        <button className="tile" onClick={() => onGo("registrations")}>
          <b>{data.pending_registrations}</b><span>Waiting for approval</span>
        </button>
        <button className="tile" onClick={() => onGo("users")}>
          <b>{data.active_users}</b><span>Active users</span>
        </button>
        <div className="tile"><b>{data.without_second_step}</b><span>No second step yet</span></div>
      </div>
      <p className="hint">{ROLES.map(([k, label]) => `${label}: ${data.by_role[k]}`).join("  -  ")}</p>
    </>
  );
}

export function Registrations() {
  const { data, error, load, setError } = useLoad("/admin/users/?status=pending");
  const [roles, setRoles] = useState({});

  const act = (u, action) =>
    api(`/admin/users/${u.id}/${action}/`, { method: "POST", body: { role: roles[u.id] || "staff" } })
      .then(load).catch((e) => setError(e.message));

  return (
    <>
      {error && <p className="error">{error}</p>}
      {data && data.length === 0 && <p className="hint">No registrations are waiting.</p>}
      {data?.map((u) => (
        <div key={u.id} className="row">
          <div className="grow">
            <strong>{fullName(u)}</strong> <span className="hint">({u.username})</span>
            <div className="hint">{u.email}{u.department ? ` - ${u.department}` : ""} - {when(u.date_joined)}</div>
            <div className="hint">Face recorded: {u.methods.includes("face") ? "yes" : "no"}</div>
          </div>
          <select value={roles[u.id] || "staff"} onChange={(e) => setRoles({ ...roles, [u.id]: e.target.value })}>
            {ROLES.map(([k, label]) => <option key={k} value={k}>{label}</option>)}
          </select>
          <button className="small" onClick={() => act(u, "approve")}>Approve</button>
          <button className="small danger" onClick={() => act(u, "reject")}>Reject</button>
        </div>
      ))}
    </>
  );
}

export function Users({ me }) {
  const [q, setQ] = useState("");
  const { data, error, load, setError } = useLoad(`/admin/users/?status=approved&q=${encodeURIComponent(q)}`);
  const patch = (u, body) =>
    api(`/admin/users/${u.id}/`, { method: "PATCH", body }).then(load).catch((e) => setError(e.message));
  const reset = (u) => {
    if (!window.confirm(`Remove ${fullName(u)}'s second step? They will be signed out and must set it up again.`)) return;
    api(`/auth/mfa/reset/${u.id}/`, { method: "POST" }).then(load).catch((e) => setError(e.message));
  };

  return (
    <>
      <input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search users" />
      {error && <p className="error">{error}</p>}
      {data?.map((u) => {
        const self = u.id === me.id;
        return (
          <div key={u.id} className={u.is_active ? "row" : "row off"}>
            <div className="grow">
              <strong>{fullName(u)}</strong> <span className="hint">({u.username}){self ? " - you" : ""}</span>
              <div className="hint">{u.email}{u.department ? ` - ${u.department}` : ""}</div>
              <div className="hint">Second step: {u.methods.filter((m) => m !== "backup").map((m) => METHOD_NAMES[m]).join(", ") || "none"}</div>
            </div>
            <select value={u.role} disabled={self} onChange={(e) => patch(u, { role: e.target.value })}>
              {ROLES.map(([k, label]) => <option key={k} value={k}>{label}</option>)}
            </select>
            <button className="small" disabled={self} onClick={() => patch(u, { is_active: !u.is_active })}>
              {u.is_active ? "Deactivate" : "Reactivate"}
            </button>
            <button className="small secondary" disabled={self} onClick={() => reset(u)}>Reset 2nd step</button>
          </div>
        );
      })}
    </>
  );
}

const ACTIONS = ["login_failed", "login_password_ok", "login_locked_out", "mfa_success", "mfa_failed", "face_success",
  "face_failed", "passkey_success", "registration_submitted", "registration_approved", "registration_rejected",
  "user_updated", "mfa_reset", "conversation_created", "message_sent"];

export function AuditLog() {
  const [q, setQ] = useState("");
  const [action, setAction] = useState("");
  const { data, error } = useLoad(`/admin/audit/?limit=100&action=${action}&q=${encodeURIComponent(q)}`);
  return (
    <>
      <div className="filters">
        <select value={action} onChange={(e) => setAction(e.target.value)}>
          <option value="">All events</option>
          {ACTIONS.map((a) => <option key={a} value={a}>{a}</option>)}
        </select>
        <input value={q} onChange={(e) => setQ(e.target.value)} placeholder="User or IP address" />
      </div>
      {error && <p className="error">{error}</p>}
      <div className="tablewrap">
        <table>
          <thead><tr><th>When</th><th>Event</th><th>User</th><th>IP</th><th>Details</th></tr></thead>
          <tbody>
            {data?.map((e) => (
              <tr key={e.id}>
                <td>{when(e.created_at)}</td>
                <td>{e.action}</td>
                <td>{e.user || e.username_attempted || "-"}</td>
                <td>{e.ip_address || "-"}</td>
                <td className="detail">{Object.keys(e.detail || {}).length ? JSON.stringify(e.detail) : ""}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  );
}

export function AllSessions() {
  const { data, error } = useLoad("/auth/admin/sessions/?limit=200");
  return (
    <>
      {error && <p className="error">{error}</p>}
      <p className="hint">Every device that has signed in, most recently active first.</p>
      <div className="tablewrap">
        <table>
          <thead><tr><th>User</th><th>Device</th><th>IP</th><th>Active</th><th>Last activity</th><th>Signed in</th></tr></thead>
          <tbody>
            {data?.length === 0 && <tr><td colSpan={6} className="hint">No sessions recorded yet.</td></tr>}
            {data?.map((s) => (
              <tr key={s.id}>
                <td>{s.user}</td>
                <td>{s.device_name || s.device_type}</td>
                <td>{s.ip_address}{s.location ? ` - ${s.location}` : ""}</td>
                <td>{s.is_active ? "Yes" : "No"}</td>
                <td>{when(s.last_activity)}</td>
                <td>{when(s.created_at)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  );
}

export function Departments() {
  const { data, error, load, setError } = useLoad("/admin/departments/");
  const [name, setName] = useState("");
  const [code, setCode] = useState("");
  const [msg, setMsg] = useState({ ok: true, text: "" });

  async function create(e) {
    e.preventDefault();
    setMsg({ ok: true, text: "" });
    try {
      await api("/admin/departments/", { method: "POST", body: { name, code } });
      setName("");
      setCode("");
      load();
      setMsg({ ok: true, text: "Department created." });
    } catch (err) {
      setMsg({ ok: false, text: err.message });
    }
  }

  async function remove(id, label) {
    if (!window.confirm(`Delete department "${label}"?`)) return;
    try {
      await api(`/admin/departments/${id}/`, { method: "DELETE" });
      load();
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <>
      <form onSubmit={create} className="panel" style={{ marginBottom: "24px" }}>
        <h2>Add a department</h2>
        <div style={{ display: "grid", gridTemplateColumns: "2fr 1fr", gap: "12px" }}>
          <label>Name
            <input value={name} onChange={(e) => setName(e.target.value)} required placeholder="e.g. Health" />
          </label>
          <label>Code
            <input value={code} onChange={(e) => setCode(e.target.value)} placeholder="e.g. HLT" />
          </label>
        </div>
        {msg.text && <p className={msg.ok ? "notice" : "error"}>{msg.text}</p>}
        <button disabled={!name.trim()}>Create department</button>
      </form>

      {error && <p className="error">{error}</p>}
      {data && data.length === 0 && <p className="hint">No departments yet. Add one above.</p>}
      {data?.map((d) => (
        <div key={d.id} className="row">
          <span className="grow">
            <strong>{d.name}</strong>
            {d.code && <span className="hint"> ({d.code})</span>}
          </span>
          <button className="small danger" onClick={() => remove(d.id, d.name)}>Delete</button>
        </div>
      ))}
    </>
  );
}