import { useState } from "react";
import { api } from "../services/api";
import {
  EmailIcon,
  ArrowBackIcon,
  UploadIcon,
  CheckIcon,
  WarningIcon,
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

const Field = ({ label, ...props }) => (
  <label>{label}<input {...props} /></label>
);

export default function ForgotPassword({ onBack }) {
  const [email, setEmail] = useState("");
  const [sent, setSent] = useState(false);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit(e) {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      await api("/auth/password-reset/", { method: "POST", body: { email } });
      setSent(true);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  if (sent) {
    return (
      <Card title="Check your email">
        <p><EmailIcon fontSize="small" /> If that email is registered, we've sent a reset link. It expires after a short time.</p>
        <div className="success-icon"><CheckIcon fontSize="small" /></div>
        <button onClick={onBack}><ArrowBackIcon fontSize="small" /> Back to sign in</button>
      </Card>
    );
  }

  return (
    <Card title="Forgot your password?">
      <p className="hint">Enter the email address on your account and we'll send you a link to reset it.</p>
      <form onSubmit={submit}>
        <Field label={<><EmailIcon fontSize="small" /> Email</>} type="email" value={email} onChange={(e) => setEmail(e.target.value)} autoComplete="email" required />
        {error && <p className="error"><WarningIcon fontSize="small" /> {error}</p>}
        <button disabled={busy}>{busy ? <><UploadIcon fontSize="small" /> Sending...</> : "Send reset link"}</button>
        <div className="form-links">
          <button type="button" className="link" onClick={onBack}><ArrowBackIcon fontSize="small" /> Back to sign in</button>
        </div>
      </form>
    </Card>
  );
}