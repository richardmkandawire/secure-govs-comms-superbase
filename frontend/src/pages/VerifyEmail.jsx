import { useEffect, useState } from "react";
import { api } from "../services/api";
import {
  HourglassEmptyIcon,
  WarningIcon,
  ArrowBackIcon,
  CheckIcon,
  RocketLaunchIcon,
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

export default function VerifyEmail({ uid, token, onDone }) {
  const [state, setState] = useState("pending"); // pending | ok | error
  const [error, setError] = useState("");

  useEffect(() => {
    api("/auth/verify-email/", {
      method: "POST",
      body: { uid, token },
    })
      .then(() => setState("ok"))
      .catch((e) => { setError(e.message); setState("error"); });
  }, [uid, token]);

  if (state === "pending") return <Card title="Verifying your email..."><p className="hint"><HourglassEmptyIcon fontSize="small" /> Just a moment.</p></Card>;

  if (state === "error") {
    return (
      <Card title="Verification failed">
        <p className="error"><WarningIcon fontSize="small" /> {error}</p>
        <button onClick={onDone}><ArrowBackIcon fontSize="small" /> Back to sign in</button>
      </Card>
    );
  }

  return (
    <Card title="Email verified">
      <p><CheckIcon fontSize="small" /> Your email address is confirmed. You can now sign in.</p>
      <div className="success-icon"><CheckIcon fontSize="small" /></div>
      <button onClick={onDone}><RocketLaunchIcon fontSize="small" /> Continue to sign in</button>
    </Card>
  );
}