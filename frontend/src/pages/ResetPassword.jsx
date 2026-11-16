import { useState } from "react";
import { api } from "../services/api";
import {
  LockIcon,
  CheckIcon,
  WarningIcon,
  RocketLaunchIcon,
  SaveIcon,
  RefreshIcon,
  VisibilityIcon,
  VisibilityOffIcon,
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

const PasswordField = ({ label, value, onChange, autoComplete, required }) => {
  const [showPassword, setShowPassword] = useState(false);

  return (
    <label>
      {label}
      <div className="password-field">
        <input
          type={showPassword ? "text" : "password"}
          value={value}
          onChange={onChange}
          autoComplete={autoComplete}
          required
        />
        <button
          type="button"
          className="password-toggle"
          onClick={() => setShowPassword(!showPassword)}
          aria-label={showPassword ? "Hide password" : "Show password"}
        >
          {showPassword ? <VisibilityOffIcon fontSize="small" /> : <VisibilityIcon fontSize="small" />}
        </button>
      </div>
    </label>
  );
};

export default function ResetPassword({ uid, token, onDone }) {
  const [password, setPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [success, setSuccess] = useState(false);

  async function submit(e) {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      await api("/auth/password-reset/confirm/", {
        method: "POST",
        body: {
          uid,
          token,
          new_password: password,
          new_password_confirm: confirm,
        },
      });
      setSuccess(true);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  if (success) {
    return (
      <Card title="Password reset successful">
        <p><CheckIcon fontSize="small" /> Your password has been successfully reset. You can now sign in with your new password.</p>
        <div className="success-icon"><CheckIcon fontSize="small" /></div>
        <button onClick={onDone}><RocketLaunchIcon fontSize="small" /> Sign in</button>
      </Card>
    );
  }

  return (
    <Card title="Set a new password">
      <p className="hint"><LockIcon fontSize="small" /> Your new password must be at least 12 characters long and include uppercase, lowercase, numbers, and special characters.</p>
      <form onSubmit={submit}>
        <PasswordField label={<><LockIcon fontSize="small" /> New password</>} value={password} onChange={(e) => setPassword(e.target.value)} autoComplete="new-password" required />
        <PasswordField label={<><CheckIcon fontSize="small" /> Confirm new password</>} value={confirm} onChange={(e) => setConfirm(e.target.value)} autoComplete="new-password" required />
        {error && <p className="error"><WarningIcon fontSize="small" /> {error}</p>}
        <button disabled={busy}>{busy ? <><SaveIcon fontSize="small" /> Saving...</> : <><RefreshIcon fontSize="small" /> Reset password</>}</button>
      </form>
    </Card>
  );
}