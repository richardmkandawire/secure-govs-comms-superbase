import { useEffect, useState } from "react";
import { api } from "../services/api";
import { ArrowForwardIcon } from "../components/Icons";
import { Avatar, fullName, when } from "./Messages";

function Hero({ label, value, hint, actionLabel, onAction, tone = "neutral" }) {
  return (
    <section className={`hero hero-${tone}`}>
      <div className="hero-main">
        <span className="hero-label">{label}</span>
        <span className="hero-value">{value}</span>
        {hint && <span className="hero-hint">{hint}</span>}
      </div>
      {actionLabel && (
        <button type="button" className="hero-action" onClick={onAction}>
          {actionLabel} <ArrowForwardIcon fontSize="small" aria-hidden="true" />
        </button>
      )}
    </section>
  );
}

function Metrics({ items }) {
  return (
    <section className="metrics">
      {items.map((m) => (
        <button key={m.label} type="button" className="metric" onClick={m.onClick} disabled={!m.onClick}>
          <span className="metric-value">{m.value}</span>
          <span className="metric-label">{m.label}</span>
        </button>
      ))}
    </section>
  );
}

function SectionTitle({ children, action }) {
  return (
    <div className="section-title">
      <h2>{children}</h2>
      {action}
    </div>
  );
}

function Empty({ children }) {
  return <p className="empty-line">{children}</p>;
}

export function AdminDashboard({ me, openMessages, go }) {
  const [summary, setSummary] = useState(null);
  const [activity, setActivity] = useState(null);
  const [pending, setPending] = useState(null);

  useEffect(() => {
    api("/admin/summary/").then(setSummary).catch(() => setSummary({}));
    api("/admin/audit/?limit=10").then(setActivity).catch(() => setActivity([]));
    api("/admin/users/?status=pending").then(setPending).catch(() => setPending([]));
  }, []);

  return (
    <div className="dash dash-admin">
      <header className="dash-header">
        <div>
          <h1>Overview</h1>
          <p className="muted">Signed in as <strong>{me.first_name || me.username}</strong> · Administrator</p>
        </div>
      </header>

      <Hero
        label="Registrations waiting for approval"
        value={summary?.pending_registrations ?? "—"}
        hint={summary?.pending_registrations ? "Action needed" : "Nothing to review"}
        actionLabel="Review"
        onAction={() => go("registrations")}
        tone={summary?.pending_registrations ? "warning" : "ok"}
      />

      <Metrics
        items={[
          { label: "Active users", value: summary?.active_users ?? "—", onClick: () => go("users") },
          { label: "No second step", value: summary?.without_second_step ?? "—" },
          { label: "Admins", value: summary?.by_role?.admin ?? "—" },
          { label: "Staff", value: summary?.by_role?.staff ?? "—" },
          { label: "Department heads", value: summary?.by_role?.dept_head ?? "—" },
          { label: "Citizens", value: summary?.by_role?.citizen ?? "—" },
        ]}
      />

      <div className="dash-grid">
        <section className="dash-panel">
          <SectionTitle action={pending && pending.length > 0 ? <button className="ghost" onClick={() => go("registrations")}>View all</button> : null}>
            Pending registrations
          </SectionTitle>
          {pending === null && <Empty>Loading…</Empty>}
          {pending && pending.length === 0 && <Empty>No registrations are waiting.</Empty>}
          {pending && pending.length > 0 && (
            <table className="dense">
              <thead><tr><th>Name</th><th>Email</th><th>Department</th><th></th></tr></thead>
              <tbody>
                {pending.slice(0, 5).map((u) => (
                  <tr key={u.id}>
                    <td><strong>{fullName(u)}</strong><div className="muted small">@{u.username}</div></td>
                    <td>{u.email}</td>
                    <td className="muted">{u.department || "—"}</td>
                    <td className="right"><button className="ghost" onClick={() => go("registrations")}>Review</button></td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </section>

        <section className="dash-panel">
          <SectionTitle action={<button className="ghost" onClick={() => go("audit")}>Full log</button>}>
            Recent activity
          </SectionTitle>
          {activity === null && <Empty>Loading…</Empty>}
          {activity && activity.length === 0 && <Empty>No recent events.</Empty>}
          {activity && activity.length > 0 && (
            <ul className="feed">
              {activity.slice(0, 8).map((e) => (
                <li key={e.id}>
                  <span className={e.action.includes("failed") ? "tag tag-bad" : "tag tag-ok"}>
                    {e.action.replaceAll("_", " ")}
                  </span>
                  <span className="muted small">{(e.user || e.username_attempted || "anonymous")} · {when(e.created_at)}</span>
                </li>
              ))}
            </ul>
          )}
        </section>
      </div>

      <SectionTitle>Actions</SectionTitle>
      <div className="actions">
        <button className="action-link" onClick={() => openMessages({ name: "new" })}>
          <strong>New message</strong>
          <span className="muted small">Compose to any staff or admin</span>
        </button>
        <button className="action-link" onClick={() => go("analytics")}>
          <strong>Analytics</strong>
          <span className="muted small">Sign-ins, second step, registrations</span>
        </button>
        <button className="action-link" onClick={() => go("settings")}>
          <strong>Account</strong>
          <span className="muted small">Password, second step, sessions</span>
        </button>
      </div>
    </div>
  );
}

export function DeptHeadDashboard({ me, convs, unread, openMessages }) {
  const recent = (convs || []).slice(0, 6);

  return (
    <div className="dash">
      <header className="dash-header">
        <div>
          <h1>{me.department || "Department"}</h1>
          <p className="muted">Signed in as <strong>{me.first_name || me.username}</strong> · Department head</p>
        </div>
      </header>

      <Hero
        label="Unread messages"
        value={unread}
        hint={unread ? "Waiting for your reply" : "You are up to date"}
        actionLabel={unread ? "Open inbox" : "New message"}
        onAction={() => (unread ? openMessages(null) : openMessages({ name: "new" }))}
        tone={unread ? "warning" : "ok"}
      />

      <Metrics
        items={[
          { label: "Open conversations", value: convs?.length ?? "—", onClick: () => openMessages(null) },
          { label: "New message", value: "+", onClick: () => openMessages({ name: "new" }) },
        ]}
      />

      <SectionTitle action={<button className="ghost" onClick={() => openMessages(null)}>All conversations</button>}>
        Recent conversations
      </SectionTitle>
      {recent.length === 0 && <Empty>No conversations yet. Start one from the inbox.</Empty>}
      {recent.length > 0 && (
        <ul className="thread-list">
          {recent.map((c) => {
            const others = c.participants.filter((p) => p.username !== me.username);
            return (
              <li key={c.id}>
                <button className="thread" onClick={() => openMessages({ name: "thread", conversation: c })}>
                  <Avatar name={fullName(others[0] || { username: "?" })} src={others[0]?.profile_picture} small />
                  <div className="thread-body">
                    <strong>{c.subject}</strong>
                    <span className="muted small">{others.map(fullName).join(", ") || "You"}</span>
                  </div>
                  {c.unread && <span className="thread-dot" />}
                </button>
              </li>
            );
          })}
        </ul>
      )}
    </div>
  );
}

export function StaffDashboard({ me, convs, unread, openMessages }) {
  const recent = (convs || []).slice(0, 6);
  return (
    <div className="dash">
      <header className="dash-header">
        <div>
          <h1>Inbox</h1>
          <p className="muted">Signed in as <strong>{me.first_name || me.username}</strong> · Staff{me.department ? ` · ${me.department}` : ""}</p>
        </div>
      </header>

      <Hero
        label="Unread messages"
        value={unread}
        hint={unread ? "Waiting for your reply" : "You are up to date"}
        actionLabel="Compose"
        onAction={() => openMessages({ name: "new" })}
        tone={unread ? "warning" : "ok"}
      />

      <SectionTitle action={<button className="ghost" onClick={() => openMessages(null)}>All conversations</button>}>
        Recent conversations
      </SectionTitle>
      {recent.length === 0 && <Empty>No conversations yet.</Empty>}
      {recent.length > 0 && (
        <ul className="thread-list">
          {recent.map((c) => {
            const others = c.participants.filter((p) => p.username !== me.username);
            return (
              <li key={c.id}>
                <button className="thread" onClick={() => openMessages({ name: "thread", conversation: c })}>
                  <Avatar name={fullName(others[0] || { username: "?" })} src={others[0]?.profile_picture} small />
                  <div className="thread-body">
                    <strong>{c.subject}</strong>
                    <span className="muted small">{others.map(fullName).join(", ") || "You"}</span>
                  </div>
                  {c.unread && <span className="thread-dot" />}
                </button>
              </li>
            );
          })}
        </ul>
      )}
    </div>
  );
}

export function CitizenDashboard({ me, go }) {
  return (
    <div className="dash">
      <header className="dash-header">
        <div>
          <h1>My account</h1>
          <p className="muted">Signed in as <strong>{me.first_name || me.username}</strong> · Citizen</p>
        </div>
      </header>

      <Hero label="Account status" value="Active" hint="Your email is verified and your account is approved" tone="ok" />

      <SectionTitle>Details</SectionTitle>
      <dl className="kv">
        <dt>Username</dt><dd>{me.username}</dd>
        <dt>Email</dt><dd>{me.email}</dd>
        <dt>Department</dt><dd>{me.department || "—"}</dd>
      </dl>

      <SectionTitle>Security</SectionTitle>
      <p className="muted" style={{ marginBottom: "24px" }}>
        Your account is protected by a password and a second step at every sign-in. If you lose
        access to your second step, ask an administrator to reset it.
      </p>

      <div className="actions">
        <button className="action-link" onClick={() => go("settings")}>
          <strong>Open settings</strong>
          <span className="muted small">Update details, change password, review security</span>
        </button>
      </div>
    </div>
  );
}