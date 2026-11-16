import { useState } from "react";
import { api } from "../services/api";
import {
  EmailIcon,
  UploadIcon,
  CheckIcon,
  WarningIcon,
  RefreshIcon,
  LogoutIcon,
  LockIcon,
} from "../components/Icons";

function Card({ title, children }) {
  return (
    <main className="card">
      <div className="brand">
        <div className="logo-container">
          <svg className="logo-icon" viewBox="0 0 100 100" fill="none" xmlns="http://www.w3.org/2000/svg">
            <circle cx="50" cy="50" r="45" stroke="currentColor" strokeWidth="8" fill="none" />
            <path d="M30 35 L40 50 L30 65" stroke="currentColor" strokeWidth="6" strokeLinecap="round" strokeLinejoin="round" />
            <path d="M70 35 L60 50 L70 65" stroke="currentColor" strokeWidth="6" strokeLinecap="round" strokeLinejoin="round" />
            <circle cx="50" cy="50" r="8" fill="currentColor" />
            <path d="M50 25 L50 40" stroke="currentColor" strokeWidth="4" strokeLinecap="round" />
            <path d="M50 60 L50 75" stroke="currentColor" strokeWidth="4" strokeLinecap="round" />
          </svg>
        </div>
        <div className="brand-text">
          <h1>Secure<span>Comms</span></h1>
          <p>Enterprise-Grade Secure Communication Platform</p>
        </div>
      </div>
      <div className="card-content">
        <h2>{title}</h2>
        {children}
      </div>
      <div className="card-footer">
        <p><LockIcon fontSize="small" /> Protected by end-to-end encryption & biometric authentication</p>
      </div>
    </main>
  );
}

export default function PendingVerification({ onSignOut }) {
  const [msg, setMsg] = useState({ ok: true, text: "" });
  const [busy, setBusy] = useState(false);

  async function resend() {
    setBusy(true);
    setMsg({ ok: true, text: "" });
    try {
      const r = await api("/auth/verify-email/resend/", { method: "POST" });
      setMsg({ ok: true, text: r.detail });
    } catch (e) {
      setMsg({ ok: false, text: e.message });
    } finally {
      setBusy(false);
    }
  }

  return (
    <Card title="Verify your email">
      <p><EmailIcon fontSize="small" /> We sent a verification link to your email address. Click it to activate your account, then sign in.</p>
      <p className="hint">Didn't get it? Check your spam folder, or resend below.</p>
      {msg.text && <p className={msg.ok ? "notice" : "error"}>{msg.ok ? <CheckIcon fontSize="small" /> : <WarningIcon fontSize="small" />} {msg.text}</p>}
      <button onClick={resend} disabled={busy}>{busy ? <><UploadIcon fontSize="small" /> Sending...</> : <><RefreshIcon fontSize="small" /> Resend verification email</>}</button>
      <div className="form-links">
        <button type="button" className="link" onClick={onSignOut}><LogoutIcon fontSize="small" /> Sign out</button>
      </div>
    </Card>
  );
}