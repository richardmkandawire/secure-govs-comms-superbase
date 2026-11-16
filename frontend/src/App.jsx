import { useEffect, useRef, useState } from "react";
import { QRCodeSVG } from "qrcode.react";
import { api, ensureCsrf } from "./services/api";
import Home from "./pages/Home";
import ForgotPassword from "./pages/ForgotPassword";
import ResetPassword from "./pages/ResetPassword";
import VerifyEmail from "./pages/VerifyEmail";
import PendingVerification from "./pages/PendingVerification";
import {
  PersonIcon,
  LockIcon,
  LockOpenIcon,
  WarningIcon,
  RocketLaunchIcon,
  AutoAwesomeIcon,
  EmailIcon,
  BusinessIcon,
  BadgeIcon,
  CheckCircleIcon,
  CheckIcon,
  ViewListIcon,
  CameraAltIcon,
  KeyboardIcon,
  PinIcon,
  HourglassEmptyIcon,
  ArrowBackIcon,
  LogoutIcon,
  RefreshIcon,
  PhoneIcon,
  UploadIcon,
  SaveIcon,
  FaceIcon,
  EditIcon,
  DeleteIcon,
  StarIcon,
  StarBorderIcon,
  ChatIcon,
  PushPinIcon,
  AttachFileIcon,
  SentimentSatisfiedIcon,
  CloseIcon,
  DoneAllIcon,
  DoneIcon,
  ForwardIcon,
  ReplyIcon,
  VisibilityIcon,
  VisibilityOffIcon,
} from "./components/Icons";

function Card({ title, children, isLogin = false, isRegister = false }) {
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

function useAction() {
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  async function run(fn) {
    setBusy(true);
    setError("");
    try { await fn(); }
    catch (e) { setError(e.message); }
    finally { setBusy(false); }
  }
  return { error, busy, run };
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

const wait = (ms) => new Promise((r) => setTimeout(r, ms));

function FaceCapture({ mode, onDone, onCancel }) {
  const videoRef = useRef(null);
  const streamRef = useRef(null);
  const [consent, setConsent] = useState(mode === "verify");
  const [status, setStatus] = useState("idle");
  const [prompt, setPrompt] = useState("");
  const [error, setError] = useState("");

  const stop = () => streamRef.current?.getTracks().forEach((t) => t.stop());
  useEffect(() => stop, []);

  async function openCamera() {
    setError("");
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { width: { ideal: 640 }, height: { ideal: 480 }, facingMode: "user" },
        audio: false,
      });
      streamRef.current = stream;
      videoRef.current.srcObject = stream;
      await videoRef.current.play();
      setStatus("camera");
    } catch {
      setError("Could not open the camera. Allow camera access in the browser and try again.");
    }
  }

  function grab() {
    const v = videoRef.current;
    const w = 480;
    const h = Math.round((v.videoHeight * w) / v.videoWidth);
    const canvas = document.createElement("canvas");
    canvas.width = w;
    canvas.height = h;
    canvas.getContext("2d").drawImage(v, 0, 0, w, h);
    return canvas.toDataURL("image/jpeg", 0.85);
  }

  async function run() {
    setError("");
    setStatus("running");
    try {
      const challenge = await api("/auth/face/challenge/", { method: "POST" });
      setPrompt("Look straight at the camera");
      await wait(1500);
      const frames = [grab()];
      await wait(500);
      frames.push(grab());
      setPrompt(`Now slowly turn your head to your ${challenge.direction}`);
      await wait(1200);
      for (let i = 0; i < 3; i++) {
        frames.push(grab());
        await wait(500);
      }
      setStatus("sending");
      setPrompt("Checking...");
      const body = mode === "enroll" ? { frames, consent: true } : { frames };
      const result = await api(`/auth/face/${mode}/`, { method: "POST", body });
      stop();
      onDone(result);
    } catch (e) {
      setError(e.message);
      setStatus("camera");
      setPrompt("");
    }
  }

  return (
    <>
      {mode === "enroll" && status === "idle" && (
        <>
          <p>We record a few pictures to create a numeric face template. The pictures are analysed and discarded; only the encrypted template is stored, and an administrator can delete it.</p>
          <label className="check">
            <input type="checkbox" checked={consent} onChange={(e) => setConsent(e.target.checked)} />
            I agree to my face template being stored for sign-in
          </label>
        </>
      )}
      <video ref={videoRef} className={status === "idle" ? "preview hide" : "preview"} muted playsInline />
      {prompt && <p className="prompt">{prompt}</p>}
      {error && <p className="error">{error}</p>}
      {status === "idle" && <button onClick={openCamera} disabled={!consent}>Open camera</button>}
      {status === "camera" && <button onClick={run}>{mode === "enroll" ? "Start capture" : "Check my face"}</button>}
      {(status === "running" || status === "sending") && <button disabled>Please wait...</button>}
      {onCancel && <button className="link" onClick={() => { stop(); onCancel(); }}>Back</button>}
    </>
  );
}

function Login({ onUser, onRegister, onForgot, onNeedsVerification }) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const submit = async (e) => {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      const res = await api("/auth/login/", { method: "POST", body: { username, password } });
      onUser(res);
    } catch (err) {
      if (err.status === 403 && err.message.includes("verify your email")) {
        await onNeedsVerification();
      } else {
        setError(err.message);
      }
    } finally {
      setBusy(false);
    }
  };

  return (
    <Card title="Sign in" isLogin={true}>
      <form onSubmit={submit}>
        <Field label={<><PersonIcon fontSize="small" /> Username</>} value={username} onChange={(e) => setUsername(e.target.value)} autoComplete="username" required />
        <PasswordField label={<><LockIcon fontSize="small" /> Password</>} value={password} onChange={(e) => setPassword(e.target.value)} autoComplete="current-password" required />
        {error && <p className="error"><WarningIcon fontSize="small" /> {error}</p>}
        <button disabled={busy}>{busy ? <><LockOpenIcon fontSize="small" /> Signing in...</> : <><RocketLaunchIcon fontSize="small" /> Sign In</>}</button>
        <div className="form-links">
          <button type="button" className="link" onClick={onForgot}><LockIcon fontSize="small" /> Forgot password?</button>
          <button type="button" className="link" onClick={onRegister}><><AutoAwesomeIcon fontSize="small" /> Create an account</></button>
        </div>
      </form>
    </Card>
  );
}

function Register({ onRegistered, onBack }) {
  const [f, setF] = useState({
    username: "", first_name: "", last_name: "", email: "", department_id: "",
    password: "", password_confirm: "", consent: false,
  });
  const [departments, setDepartments] = useState([]);
  const [departmentsLoaded, setDepartmentsLoaded] = useState(false);
  const { error, busy, run } = useAction();
  const set = (k) => (e) => setF({ ...f, [k]: e.target.type === "checkbox" ? e.target.checked : e.target.value });

  useEffect(() => {
    api("/auth/departments/")
      .then(setDepartments)
      .then(() => setDepartmentsLoaded(true))
      .catch(() => {
        setDepartmentsLoaded(true); // Mark as loaded even if failed
      });
  }, []);

  const submit = (e) => {
    e.preventDefault();
    run(async () => {
      const payload = { ...f, department_id: f.department_id || null };
      await api("/auth/register/", { method: "POST", body: payload });
      onRegistered(); // Go directly to MFA setup choice
    });
  };

  return (
    <Card title="Create an account" isRegister={true}>
      <form onSubmit={submit}>
        <Field label={<><PersonIcon fontSize="small" /> First name</>} value={f.first_name} onChange={set("first_name")} required />
        <Field label={<><PersonIcon fontSize="small" /> Last name</>} value={f.last_name} onChange={set("last_name")} required />
        <Field label={<><EmailIcon fontSize="small" /> Email</>} type="email" value={f.email} onChange={set("email")} autoComplete="email" required />

        <label><><BusinessIcon fontSize="small" /> Department (optional)</>
          <select value={f.department_id} onChange={set("department_id")}>
            <option value="">Select a department...</option>
            {departments.map((d) => (
              <option key={d.id} value={d.id}>{d.name}</option>
            ))}
          </select>
        </label>

        <Field label={<><BadgeIcon fontSize="small" /> Username</>} value={f.username} onChange={set("username")} autoComplete="username" required />
        <PasswordField label={<><LockIcon fontSize="small" /> Password (at least 12 characters)</>} value={f.password} onChange={set("password")} autoComplete="new-password" required />
        <PasswordField label={<><CheckIcon fontSize="small" /> Confirm password</>} value={f.password_confirm} onChange={set("password_confirm")} autoComplete="new-password" required />
        <label className="check">
          <input type="checkbox" checked={f.consent} onChange={set("consent")} />
          I accept that my details are stored and my account must be approved by an administrator
        </label>
        {error && <p className="error"><WarningIcon fontSize="small" /> {error}</p>}
        <button disabled={busy}>{busy ? <><UploadIcon fontSize="small" /> Sending...</> : <><RocketLaunchIcon fontSize="small" /> Next: Set up security</>}</button>
        <div className="form-links">
          <button type="button" className="link" onClick={onBack}><><ArrowBackIcon fontSize="small" /> Back to sign in</></button>
        </div>
      </form>
    </Card>
  );
}

function BackupCodes({ codes, onDone }) {
  const [saved, setSaved] = useState(false);
  return (
    <Card title={<><LockIcon fontSize="small" /> Save your backup codes</>}>
      <div><ViewListIcon fontSize="small" /> Each code works once if your usual method fails. They are shown <strong>only now</strong>.</div>
      <ul className="codes">{codes.map((c) => <li key={c}>{c}</li>)}</ul>
      <label className="check">
        <input type="checkbox" checked={saved} onChange={(e) => setSaved(e.target.checked)} />
        I have saved these codes somewhere safe
      </label>
      <button disabled={!saved} onClick={onDone}><><CheckCircleIcon fontSize="small" /> Continue</></button>
    </Card>
  );
}

function AuthenticatorSetup({ onDone, onBack }) {
  const [setup, setSetup] = useState(null);
  const [token, setToken] = useState("");
  const [codes, setCodes] = useState(null);
  const { error, busy, run } = useAction();

  const start = () => run(async () => setSetup(await api("/auth/mfa/totp/setup/", { method: "POST" })));
  const confirm = (e) => {
    e.preventDefault();
    run(async () => setCodes((await api("/auth/mfa/totp/confirm/", { method: "POST", body: { token } })).backup_codes));
  };

  if (codes) return <BackupCodes codes={codes} onDone={onDone} />;
  if (!setup) {
    return (
      <Card title={<><PhoneIcon fontSize="small" /> Authenticator app</>}>
        <p><LockIcon fontSize="small" /> Use an app such as Google Authenticator, Microsoft Authenticator or Authy.</p>
        {error && <p className="error"><WarningIcon fontSize="small" /> {error}</p>}
        <button onClick={start} disabled={busy}><RocketLaunchIcon fontSize="small" /> Start setup</button>
        <button className="link" onClick={onBack}><ArrowBackIcon fontSize="small" /> Back</button>
      </Card>
    );
  }
  return (
    <Card title={<><CameraAltIcon fontSize="small" /> Scan this code</>}>
      <div className="qr"><QRCodeSVG value={setup.otpauth_url} size={200} /></div>
      <details>
        <summary><KeyboardIcon fontSize="small" /> Can't scan? Enter the key manually</summary>
        <code className="secret">{setup.secret}</code>
        <p className="hint">Choose "time-based" in the app.</p>
      </details>
      <form onSubmit={confirm}>
        <Field label={<><PinIcon fontSize="small" /> Then enter the 6-digit code shown in the app</>} value={token} onChange={(e) => setToken(e.target.value)} inputMode="numeric" autoComplete="one-time-code" maxLength={8} required />
        {error && <p className="error"><WarningIcon fontSize="small" /> {error}</p>}
        <button disabled={busy}>{busy ? <><HourglassEmptyIcon fontSize="small" /> Checking...</> : <><CheckCircleIcon fontSize="small" /> Confirm</>}</button>
      </form>
    </Card >
  );
}

function EmailOTPSetup({ email, onDone, onBack }) {
  const [otp, setOtp] = useState("");
  const [sent, setSent] = useState(false);
  const [maskedEmail, setMaskedEmail] = useState("");
  const { error, busy, run } = useAction();

  const sendOTP = (e) => {
    e.preventDefault();
    run(async () => {
      const r = await api("/auth/mfa/email/setup/", { method: "POST", body: {} });
      setMaskedEmail(r.email_masked);
      setSent(true);
    });
  };

  const verifyOTP = (e) => {
    e.preventDefault();
    run(async () => {
      await api("/auth/mfa/email/verify/", { method: "POST", body: { otp } });
      onDone();
    });
  };

  return (
    <Card title={<><EmailIcon fontSize="small" /> Set up email verification</>}>
      {!sent ? (
        <>
          <p><EmailIcon fontSize="small" /> A verification code will be sent to {email || "your account email"}.</p>
          <form onSubmit={sendOTP}>
            {error && <p className="error"><WarningIcon fontSize="small" /> {error}</p>}
            <button disabled={busy}>{busy ? <><HourglassEmptyIcon fontSize="small" /> Sending...</> : <><UploadIcon fontSize="small" /> Send code</>}</button>
            <button type="button" className="link" onClick={onBack}><><ArrowBackIcon fontSize="small" /> Back</></button>
          </form>
        </>
      ) : (
        <>
          <p><EmailIcon fontSize="small" /> We sent a 6-digit code to {maskedEmail}</p>
          <form onSubmit={verifyOTP}>
            <Field label={<><PinIcon fontSize="small" /> Enter verification code</>} value={otp} onChange={(e) => setOtp(e.target.value)} inputMode="numeric" autoComplete="one-time-code" maxLength={6} required />
            {error && <p className="error"><WarningIcon fontSize="small" /> {error}</p>}
            <button disabled={busy}>{busy ? <><HourglassEmptyIcon fontSize="small" /> Verifying...</> : <><CheckCircleIcon fontSize="small" /> Verify</>}</button>
            <button type="button" className="link" onClick={onBack}><><ArrowBackIcon fontSize="small" /> Back</></button>
          </form>
        </>
      )}
    </Card>
  );
}

function SMSOTPSetup({ onDone, onBack }) {
  const [phone, setPhone] = useState("");
  const [otp, setOtp] = useState("");
  const [sent, setSent] = useState(false);
  const [maskedPhone, setMaskedPhone] = useState("");
  const { error, busy, run } = useAction();

  const sendOTP = (e) => {
    e.preventDefault();
    run(async () => {
      const r = await api("/auth/mfa/sms/setup/", { method: "POST", body: { phone_number: phone } });
      setMaskedPhone(r.phone_masked);
      setSent(true);
    });
  };

  const verifyOTP = (e) => {
    e.preventDefault();
    run(async () => {
      await api("/auth/mfa/sms/verify/", { method: "POST", body: { otp } });
      onDone();
    });
  };

  return (
    <Card title={<><PhoneIcon fontSize="small" /> Set up SMS verification</>}>
      {!sent ? (
        <>
          <p><PhoneIcon fontSize="small" /> Enter your phone number to receive a verification code via SMS.</p>
          <form onSubmit={sendOTP}>
            <Field label={<><PhoneIcon fontSize="small" /> Phone number</>} type="tel" value={phone} onChange={(e) => setPhone(e.target.value)} placeholder="+1234567890" required />
            {error && <p className="error"><WarningIcon fontSize="small" /> {error}</p>}
            <button disabled={busy}>{busy ? <><HourglassEmptyIcon fontSize="small" /> Sending...</> : <><UploadIcon fontSize="small" /> Send code</>}</button>
            <button type="button" className="link" onClick={onBack}><><ArrowBackIcon fontSize="small" /> Back</></button>
          </form>
        </>
      ) : (
        <>
          <p><PhoneIcon fontSize="small" /> We sent a 6-digit code to {maskedPhone}</p>
          <form onSubmit={verifyOTP}>
            <Field label={<><PinIcon fontSize="small" /> Enter verification code</>} value={otp} onChange={(e) => setOtp(e.target.value)} inputMode="numeric" autoComplete="one-time-code" maxLength={6} required />
            {error && <p className="error"><WarningIcon fontSize="small" /> {error}</p>}
            <button disabled={busy}>{busy ? <><HourglassEmptyIcon fontSize="small" /> Verifying...</> : <><CheckCircleIcon fontSize="small" /> Verify</>}</button>
            <button type="button" className="link" onClick={() => setSent(false)}><><RefreshIcon fontSize="small" /> Change phone</></button>
          </form>
        </>
      )}
    </Card>
  );
}

function SetupChoice({ user, onDone, onLogout }) {
  const [choice, setChoice] = useState(null);
  const [codes, setCodes] = useState(null);

  if (codes) return <BackupCodes codes={codes} onDone={onDone} />;
  if (choice === "face") {
    return (
      <Card title={<><CameraAltIcon fontSize="small" /> Record your face</>}>
        <FaceCapture mode="enroll" onCancel={() => setChoice(null)}
          onDone={(r) => (r.backup_codes ? setCodes(r.backup_codes) : onDone())} />
      </Card>
    );
  }
  if (choice === "app") return <AuthenticatorSetup onDone={onDone} onBack={() => setChoice(null)} />;
  if (choice === "email") return <EmailOTPSetup email={user?.email} onDone={onDone} onBack={() => setChoice(null)} />;
  if (choice === "sms") return <SMSOTPSetup onDone={onDone} onBack={() => setChoice(null)} />;
  return (
    <Card title={<><PersonIcon fontSize="small" /> Set up your second step</>}>
      <p><LockIcon fontSize="small" /> For your security, two-factor authentication is required.</p>
      {user?.grace_until && (
        <p className="hint">Required by {new Date(user.grace_until).toLocaleDateString([], { dateStyle: "long" })}</p>
      )}
      <button onClick={() => setChoice("app")}><><PhoneIcon fontSize="small" /> Use authenticator app (recommended)</></button>
      <button className="secondary" onClick={() => setChoice("email")}><><EmailIcon fontSize="small" /> Use email verification</></button>
      <button className="secondary" onClick={() => setChoice("sms")}><><PhoneIcon fontSize="small" /> Use SMS verification</></button>
      <button className="secondary" onClick={() => setChoice("face")}><><CameraAltIcon fontSize="small" /> Use my face (optional)</></button>
      <button className="link" onClick={onLogout}><><LogoutIcon fontSize="small" /> Sign out</></button>
    </Card>
  );
}

function decodeBase64Url(value) {
  const base64 = value.replace(/-/g, "+").replace(/_/g, "/");
  const padded = base64.padEnd(Math.ceil(base64.length / 4) * 4, "=");
  return Uint8Array.from(atob(padded), (char) => char.charCodeAt(0)).buffer;
}

function encodeBase64Url(value) {
  const bytes = new Uint8Array(value);
  let binary = "";
  bytes.forEach((byte) => { binary += String.fromCharCode(byte); });
  return btoa(binary).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/g, "");
}

function PasskeyCheck({ onDone, onLogout, graceUntil }) {
  const { error, busy, run } = useAction();
  const verify = () => run(async () => {
    if (!window.isSecureContext || !navigator.credentials?.get) {
      throw new Error("Passkeys require a supported browser on a secure connection.");
    }
    const options = await api("/auth/passkey/login/options/", { method: "POST" });
    const credential = await navigator.credentials.get({
      publicKey: {
        ...options,
        challenge: decodeBase64Url(options.challenge),
        allowCredentials: (options.allowCredentials || []).map((item) => ({
          ...item,
          id: decodeBase64Url(item.id),
        })),
      },
    });
    if (!credential) throw new Error("No passkey was selected.");
    const response = credential.response;
    await api("/auth/passkey/login/verify/", {
      method: "POST",
      body: {
        id: credential.id,
        rawId: encodeBase64Url(credential.rawId),
        type: credential.type,
        response: {
          clientDataJSON: encodeBase64Url(response.clientDataJSON),
          authenticatorData: encodeBase64Url(response.authenticatorData),
          signature: encodeBase64Url(response.signature),
          userHandle: response.userHandle ? encodeBase64Url(response.userHandle) : null,
          transports: response.getTransports?.() || [],
        },
      },
    });
    await onDone();
  });

  return (
    <Card title="Sign in with a passkey">
      {graceUntil && <p className="hint">Required by {new Date(graceUntil).toLocaleDateString([], { dateStyle: "long" })}</p>}
      {error && <p className="error">{error}</p>}
      <button onClick={verify} disabled={busy}>{busy ? "Verifying..." : "Use passkey"}</button>
      <button className="link" onClick={onLogout}>Sign out</button>
    </Card>
  );
}

function CodeCheck({ method, onDone, onLogout, onBack, graceUntil }) {
  const [token, setToken] = useState("");
  const [destination, setDestination] = useState("");
  const [sent, setSent] = useState(method !== "email" && method !== "sms");
  const { error, busy, run } = useAction();
  useEffect(() => {
    setToken("");
    setDestination("");
    setSent(method !== "email" && method !== "sms");
  }, [method]);
  const sendCode = () => run(async () => {
    const result = await api("/auth/mfa/challenge/", { method: "POST", body: { method } });
    setDestination(result.destination);
    setSent(true);
  });
  const submit = (e) => {
    e.preventDefault();
    run(async () => {
      await api("/auth/mfa/verify/", { method: "POST", body: { token } });
      await onDone();
    });
  };
  return (
    <Card title="Enter your code">
      <form onSubmit={submit}>
        {graceUntil && (
          <p className="hint">Required by {new Date(graceUntil).toLocaleDateString([], { dateStyle: "long" })}</p>
        )}
        {(method === "email" || method === "sms") && (
          <>
            <p>{destination ? `Code sent to ${destination}.` : "Send a one-time code to your registered contact."}</p>
            <button type="button" className="secondary" onClick={sendCode} disabled={busy}>
              {busy ? "Sending..." : destination ? "Resend code" : "Send code"}
            </button>
          </>
        )}
        {sent && (
          <Field
            label={method === "email" || method === "sms" ? "6-digit verification code" : "Authenticator code or backup code"}
            value={token}
            onChange={(e) => setToken(e.target.value)}
            autoComplete="one-time-code"
            autoFocus
            required
          />
        )}
        {error && <p className="error">{error}</p>}
        {sent && <button disabled={busy}>{busy ? "Checking..." : "Verify"}</button>}
        {onBack && <button type="button" className="link" onClick={onBack}>Back to sign-in methods</button>}
        <button type="button" className="link" onClick={onLogout}>Sign out</button>
      </form>
    </Card>
  );
}

function SecondStep({ user, onDone, onLogout }) {
  const methods = user.methods || [];
  const initialMethod = ["face", "passkey", "totp", "backup", "email", "sms"].find((item) => methods.includes(item));
  const [method, setMethod] = useState(initialMethod || "totp");
  const codeMethods = methods.filter((item) => ["totp", "backup", "email", "sms"].includes(item));

  if (method === "face") {
    return (
      <Card title="Face check">
        <FaceCapture
          mode="verify"
          onDone={() => onDone()}
          onCancel={methods.length > 1 ? () => setMethod(codeMethods[0] || methods.find((item) => item !== "face")) : undefined}
        />
        {user.grace_until && (
          <p className="hint">Required by {new Date(user.grace_until).toLocaleDateString([], { dateStyle: "long" })}</p>
        )}
        {methods.filter((item) => item !== "face").map((item) => (
          <button key={item} className="link" onClick={() => setMethod(item)}>Use {item === "totp" ? "authenticator" : item}</button>
        ))}
        <button className="link" onClick={onLogout}>Sign out</button>
      </Card>
    );
  }
  if (method === "passkey") {
    return (
      <>
        <PasskeyCheck onDone={onDone} onLogout={onLogout} graceUntil={user.grace_until} />
        {methods.filter((item) => item !== "passkey").map((item) => (
          <button key={item} className="link" onClick={() => setMethod(item)}>Use {item === "totp" ? "authenticator" : item}</button>
        ))}
      </>
    );
  }
  return (
    <>
      <CodeCheck
        method={method === "backup" ? "totp" : method}
        onDone={onDone}
        onLogout={onLogout}
        graceUntil={user.grace_until}
        onBack={methods.length > 1 ? () => setMethod(methods.find((item) => item !== method) || "totp") : null}
      />
      {methods.filter((item) => item !== method).map((item) => (
        <button key={item} className="link" onClick={() => setMethod(item)}>Use {item === "totp" ? "authenticator" : item}</button>
      ))}
    </>
  );
}

export default function App() {
  const [user, setUser] = useState(null);
  const [ready, setReady] = useState(false);
  const [screen, setScreen] = useState("login");
  const [resetParams, setResetParams] = useState(null);
  const [verifyParams, setVerifyParams] = useState(null);

  const refresh = async () => {
    try {
      setUser(await api("/auth/me/"));
    } catch {
      setUser(null);
    }
  };

  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    if (window.location.pathname === "/reset-password" && params.get("uid") && params.get("token")) {
      setResetParams({ uid: params.get("uid"), token: params.get("token") });
    }
    if (window.location.pathname === "/verify-email" && params.get("uid") && params.get("token")) {
      setVerifyParams({ uid: params.get("uid"), token: params.get("token") });
    }
    (async () => {
      await ensureCsrf().catch(() => { });
      await refresh();
      setReady(true);
    })();
  }, []);

  const logout = async () => {
    try { await api("/auth/logout/", { method: "POST" }); } catch { /* already signed out */ }
    setUser(null);
    setScreen("login");
    await ensureCsrf().catch(() => { });
  };

  if (!ready) return <Card title="Loading..." />;

  if (verifyParams) {
    return (
      <VerifyEmail
        uid={verifyParams.uid}
        token={verifyParams.token}
        onDone={() => {
          window.history.replaceState({}, "", "/");
          setVerifyParams(null);
          setScreen("login");
        }}
      />
    );
  }

  if (resetParams) {
    return (
      <ResetPassword
        uid={resetParams.uid}
        token={resetParams.token}
        onDone={() => {
          window.history.replaceState({}, "", "/");
          setResetParams(null);
          setScreen("login");
        }}
      />
    );
  }

  if (!user) {
    if (screen === "forgot") return <ForgotPassword onBack={() => setScreen("login")} />;
    if (screen === "register") {
      return (
        <Register
          onRegistered={() => setScreen("pending-email")}
          onBack={() => setScreen("login")}
        />
      );
    }
    if (screen === "pending-email") {
      return (
        <Card title="Registration received">
          <p>We've sent a verification link to your email. Click it to verify your address.</p>
          <p className="hint">
            An administrator will also review your account. You can sign in once your email
            is verified and your account is approved.
          </p>
          <button onClick={() => setScreen("login")}>Back to sign in</button>
        </Card>
      );
    }
    return (
      <Login
        onUser={setUser}
        onRegister={() => setScreen("register")}
        onForgot={() => setScreen("forgot")}
        onNeedsVerification={async () => { await refresh(); }}
      />
    );
  }

  if (user.email_verified === false) {
    return <PendingVerification onSignOut={logout} />;
  }

  if (user.mfa === "setup_required") return <SetupChoice user={user} onDone={refresh} onLogout={logout} />;
  if (user.mfa === "verify_required") return <SecondStep user={user} onDone={refresh} onLogout={logout} />;
  return <Home user={user} onLogout={logout} />;
}