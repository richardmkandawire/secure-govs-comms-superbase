import { useCallback, useEffect, useState } from "react";
import { api } from "./apiClient";
import { when } from "./Messages";
import { forgetIdentity, publicKeyId } from "../utils/e2e";
import {
  EmailIcon,
  PhoneIcon,
  LockIcon,
  PersonIcon,
  CheckIcon,
  ArrowBackIcon,
  HourglassEmptyIcon,
  UploadIcon,
  CheckCircleIcon,
  RemoveCircleOutlineIcon,
  RefreshIcon,
  DevicesIcon,
  SecurityIcon,
} from "../components/Icons";

const METHODS = { face: "Face check", passkey: "Passkey", totp: "Authenticator app", email: "Email verification", sms: "SMS verification", backup: "Backup codes" };
const ROLE_LABELS = { admin: "Administrator", dept_head: "Department head", staff: "Staff", citizen: "Citizen" };
const ROLE_KEYS = ["admin", "dept_head", "staff", "citizen"];
const LABELS = { first_name: "First name", last_name: "Last name", email: "Email", department: "Department" };

function Notice({ ok, children }) {
  return children ? <p className={ok ? "notice" : "error"}>{children}</p> : null;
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

function PasskeySetup({ onDone }) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [backupCodes, setBackupCodes] = useState(null);
  const [savedCodes, setSavedCodes] = useState(false);

  async function register() {
    setBusy(true);
    setError("");
    try {
      if (!window.isSecureContext || !navigator.credentials?.create) {
        throw new Error("Passkeys require a supported browser on a secure connection.");
      }
      const options = await api("/auth/passkey/register/options/", { method: "POST" });
      const credential = await navigator.credentials.create({
        publicKey: {
          ...options,
          challenge: decodeBase64Url(options.challenge),
          user: { ...options.user, id: decodeBase64Url(options.user.id) },
          excludeCredentials: (options.excludeCredentials || []).map((item) => ({
            ...item,
            id: decodeBase64Url(item.id),
          })),
        },
      });
      if (!credential) throw new Error("Passkey registration was cancelled.");
      const response = credential.response;
      const result = await api("/auth/passkey/register/verify/", {
        method: "POST",
        body: {
          id: credential.id,
          rawId: encodeBase64Url(credential.rawId),
          type: credential.type,
          response: {
            attestationObject: encodeBase64Url(response.attestationObject),
            clientDataJSON: encodeBase64Url(response.clientDataJSON),
            transports: response.getTransports?.() || [],
          },
        },
      });
      if (result.backup_codes?.length) {
        setBackupCodes(result.backup_codes);
        setSavedCodes(false);
      }
      else onDone();
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="panel">
      <h2>Set up a passkey</h2>
      {backupCodes ? (
        <>
          <p>Save these recovery codes now. They will not be shown again.</p>
          <ul className="codes">{backupCodes.map((code) => <li key={code}>{code}</li>)}</ul>
          <label className="check">
            <input type="checkbox" checked={savedCodes} onChange={(e) => setSavedCodes(e.target.checked)} />
            I have saved these codes somewhere safe
          </label>
          <button onClick={onDone} disabled={!savedCodes}>Continue</button>
        </>
      ) : (
        <>
          <p>Use your device's passkey to sign in without entering an authenticator code.</p>
          {error && <Notice ok={false}>{error}</Notice>}
          <button onClick={register} disabled={busy}>{busy ? "Registering..." : "Create passkey"}</button>
          <button className="link" onClick={onDone}>Cancel</button>
        </>
      )}
    </section>
  );
}

function NotificationPreferences() {
  const [preferences, setPreferences] = useState(null);
  const [msg, setMsg] = useState({ ok: true, text: "" });
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    api("/notifications/preferences/")
      .then(setPreferences)
      .catch((err) => setMsg({ ok: false, text: err.message }));
  }, []);

  async function save(e) {
    e.preventDefault();
    setBusy(true);
    setMsg({ ok: true, text: "" });
    try {
      const saved = await api("/notifications/preferences/", {
        method: "PATCH",
        body: preferences,
      });
      setPreferences(saved);
      setMsg({ ok: true, text: "Notification preferences saved." });
    } catch (err) {
      setMsg({ ok: false, text: err.message });
    } finally {
      setBusy(false);
    }
  }

  return (
    <form className="panel" onSubmit={save}>
      <h2>Notification preferences</h2>
      <p className="hint">Choose which routine updates appear in your notifications.</p>
      {!preferences && msg.ok && <p className="hint">Loading preferences...</p>}
      {preferences && (
        <>
          <label className="row">
            <input
              type="checkbox"
              checked={preferences.messages_enabled}
              onChange={(e) => setPreferences({ ...preferences, messages_enabled: e.target.checked })}
            />
            <span className="grow">New message notifications</span>
          </label>
          <label className="row">
            <input
              type="checkbox"
              checked={preferences.account_updates_enabled}
              onChange={(e) => setPreferences({ ...preferences, account_updates_enabled: e.target.checked })}
            />
            <span className="grow">Account approval updates</span>
          </label>
          <p className="hint">Security notifications, such as administrator MFA resets, cannot be disabled.</p>
        </>
      )}
      <Notice ok={msg.ok}>{msg.text}</Notice>
      <button disabled={busy || !preferences}>{busy ? "Saving..." : "Save preferences"}</button>
    </form>
  );
}

/* ---------------- Profile ---------------- */
function ProfileForm({ profile, onSaved }) {
  const [f, setF] = useState({ first_name: profile.first_name, last_name: profile.last_name, email: profile.email, department: profile.department });
  const [pw, setPw] = useState("");
  const [picture, setPicture] = useState(null);
  const [picturePreview, setPicturePreview] = useState(profile.profile_picture);
  const [msg, setMsg] = useState({ ok: true, text: "" });
  const [busy, setBusy] = useState(false);
  const editable = (k) => profile.editable_fields.includes(k);
  const changed = Object.keys(f).filter((k) => editable(k) && f[k] !== profile[k]);
  const emailChanged = changed.includes("email");

  useEffect(() => {
    if (!picture) {
      setPicturePreview(profile.profile_picture);
      return;
    }
    const preview = URL.createObjectURL(picture);
    setPicturePreview(preview);
    return () => URL.revokeObjectURL(preview);
  }, [picture, profile.profile_picture]);

  async function savePicture(remove = false) {
    setBusy(true);
    setMsg({ ok: true, text: "" });
    try {
      const body = new FormData();
      if (picture && !remove) body.append("profile_picture", picture);
      if (remove) body.append("remove_profile_picture", "true");
      const res = await api("/auth/profile/", { method: "PATCH", body, isForm: true });
      setPicture(null);
      onSaved(res);
      setMsg({ ok: true, text: remove ? "Profile picture removed." : "Profile picture saved." });
    } catch (err) {
      setMsg({ ok: false, text: err.message });
    } finally {
      setBusy(false);
    }
  }

  async function submit(e) {
    e.preventDefault();
    setBusy(true);
    setMsg({ ok: true, text: "" });
    try {
      const body = Object.fromEntries(changed.map((k) => [k, f[k]]));
      if (emailChanged) body.current_password = pw;
      const res = await api("/auth/profile/", { method: "PATCH", body });
      onSaved(res);
      setPw("");
      setMsg({ ok: true, text: "Your details were saved." });
    } catch (err) {
      setMsg({ ok: false, text: err.message });
    } finally {
      setBusy(false);
    }
  }

  return (
    <form className="panel" onSubmit={submit}>
      <h2>Profile</h2>
      <div className="profile-picture-row">
        {picturePreview
          ? <img className="profile-picture-preview" src={picturePreview} alt="Profile" />
          : <span className="profile-picture-preview profile-picture-fallback">{profile.first_name?.[0] || profile.username?.[0] || "?"}</span>}
        <div>
          <label>Profile picture
            <input
              type="file"
              accept="image/jpeg,image/png,image/webp"
              onChange={(e) => {
                setPicture(e.target.files?.[0] || null);
                e.target.value = "";
              }}
            />
          </label>
          <div className="row">
            <button type="button" className="small" disabled={busy || !picture} onClick={() => savePicture()}>
              {busy ? "Saving..." : "Upload picture"}
            </button>
            {profile.profile_picture && (
              <button type="button" className="small secondary" disabled={busy || !!picture} onClick={() => savePicture(true)}>
                Remove picture
              </button>
            )}
          </div>
        </div>
      </div>
      <div className="grid2">
        {Object.keys(LABELS).map((k) => (
          <label key={k}>{LABELS[k]}
            <input type={k === "email" ? "email" : "text"} value={f[k]} disabled={!editable(k)}
              onChange={(e) => setF({ ...f, [k]: e.target.value })} />
          </label>
        ))}
      </div>
      {!editable("department") && <p className="hint">Your department can only be changed by an administrator.</p>}
      {emailChanged && (
        <label>Current password (needed to change your email)
          <input type="password" value={pw} onChange={(e) => setPw(e.target.value)} autoComplete="current-password" required />
        </label>
      )}
      <Notice ok={msg.ok}>{msg.text}</Notice>
      <button disabled={busy || changed.length === 0}>{busy ? "Saving..." : "Save changes"}</button>
    </form>
  );
}

/* ---------------- Password ---------------- */
function PasswordForm() {
  const empty = { current_password: "", new_password: "", new_password_confirm: "" };
  const [f, setF] = useState(empty);
  const [msg, setMsg] = useState({ ok: true, text: "" });
  const [busy, setBusy] = useState(false);
  const set = (k) => (e) => setF({ ...f, [k]: e.target.value });

  async function submit(e) {
    e.preventDefault();
    setBusy(true);
    setMsg({ ok: true, text: "" });
    try {
      const res = await api("/auth/profile/password/", { method: "POST", body: f });
      setF(empty);
      setMsg({ ok: true, text: res.detail });
    } catch (err) {
      setMsg({ ok: false, text: err.message });
    } finally {
      setBusy(false);
    }
  }

  return (
    <form className="panel" onSubmit={submit}>
      <h2>Change password</h2>
      <label>Current password<input type="password" value={f.current_password} onChange={set("current_password")} autoComplete="current-password" required /></label>
      <div className="grid2">
        <label>New password (at least 12 characters)<input type="password" value={f.new_password} onChange={set("new_password")} autoComplete="new-password" required /></label>
        <label>Confirm new password<input type="password" value={f.new_password_confirm} onChange={set("new_password_confirm")} autoComplete="new-password" required /></label>
      </div>
      <Notice ok={msg.ok}>{msg.text}</Notice>
      <button disabled={busy}>{busy ? "Changing..." : "Change password"}</button>
    </form>
  );
}

/* ---------------- Security methods ---------------- */
function SecurityMethods({ profile, onChanged }) {
  const [busy, setBusy] = useState("");
  const [msg, setMsg] = useState({ ok: true, text: "" });
  const [showSetup, setShowSetup] = useState(null);
  const methods = profile.security.methods;
  const backupRemaining = profile.security.backup_codes_remaining;

  const canRemove = (key) => {
    const real = methods.filter((m) => m !== "backup");
    return real.length > 1 || methods.filter((m) => m === key && m !== "backup").length === 0;
  };

  async function remove(key) {
    if (!window.confirm(`Remove ${METHODS[key]}? You can set it up again later.`)) return;
    setBusy(key);
    setMsg({ ok: true, text: "" });
    try {
      const res = await api("/auth/mfa/remove/", { method: "POST", body: { method: key } });
      setMsg({ ok: true, text: `${METHODS[key]} removed.` });
      onChanged(res.methods);
    } catch (e) {
      setMsg({ ok: false, text: e.message });
    } finally {
      setBusy("");
    }
  }

  async function regenerate() {
    const code = window.prompt("Enter a current authenticator code to regenerate backup codes:");
    if (!code) return;
    setBusy("backup");
    setMsg({ ok: true, text: "" });
    try {
      const res = await api("/auth/mfa/backup-codes/regenerate/", { method: "POST", body: { token: code } });
      setMsg({ ok: true, text: `New backup codes generated (${res.backup_codes.length}). Save them somewhere safe.` });
      onChanged(methods);
    } catch (e) {
      setMsg({ ok: false, text: e.message });
    } finally {
      setBusy("");
    }
  }

  if (showSetup === "email") return <EmailOTPSetup email={profile.email} onDone={() => { setShowSetup(null); onChanged(); }} />;
  if (showSetup === "sms") return <SMSOTPSetup onDone={() => { setShowSetup(null); onChanged(); }} />;
  if (showSetup === "passkey") return <PasskeySetup onDone={() => { setShowSetup(null); onChanged(); }} />;

  return (
    <section className="panel">
      <h2>Sign-in methods</h2>
      <p className="hint">You need at least one second step. These are the methods you can use after entering your password.</p>
      <ul className="methods">
        {Object.entries(METHODS).map(([key, label]) => {
          const has = methods.includes(key);
          const locked = has && !canRemove(key);
          return (
            <li key={key} className="row">
              <span className="grow">
                {label} {has ? <span className="ok"><CheckCircleIcon fontSize="small" /> enabled</span> : <span className="hint"><RemoveCircleOutlineIcon fontSize="small" /> not set up</span>}
                {key === "backup" && has && <small className="hint"> ({backupRemaining} left)</small>}
              </span>
              {!has && (key === "email" || key === "sms" || key === "passkey") && (
                <button
                  className="small"
                  disabled={busy === key}
                  onClick={() => setShowSetup(key)}
                >
                  {busy === key ? "Setting up..." : "Set up"}
                </button>
              )}
              {has && key !== "backup" && (
                <button
                  className="small danger"
                  disabled={busy === key || locked}
                  title={locked ? "You cannot remove your only remaining second step" : ""}
                  onClick={() => remove(key)}
                >
                  {busy === key ? "Removing..." : "Remove"}
                </button>
              )}
              {has && key === "backup" && (
                <button
                  className="small secondary"
                  disabled={busy === "backup"}
                  onClick={() => remove("backup")}
                >
                  {busy === "backup" ? "Removing..." : "Remove"}
                </button>
              )}
            </li>
          );
        })}
      </ul>
      {methods.includes("totp") && (
        <button
          className="small secondary"
          disabled={busy === "backup"}
          onClick={regenerate}
        >
          Regenerate backup codes
        </button>
      )}
      <Notice ok={msg.ok}>{msg.text}</Notice>
      <p className="hint">
        Set up face verification during initial MFA enrollment. You can register a passkey here at
        any time while signed in.
      </p>
    </section>
  );
}

/* ---------------- Account facts ---------------- */
function AccountFacts({ profile }) {
  const methods = profile.security.methods.filter((m) => m !== "backup");
  return (
    <section className="panel">
      <h2><SecurityIcon fontSize="small" /> Account and security</h2>
      <dl className="facts">
        <dt>Username</dt><dd>{profile.username}</dd>
        <dt>Role</dt><dd><span className="role-badge">{ROLE_LABELS[profile.role]}</span></dd>
        <dt>Member since</dt><dd>{new Date(profile.date_joined).toLocaleDateString([], { dateStyle: "long" })}</dd>
        <dt>Second step</dt><dd>{methods.map((m) => METHODS[m]).join(", ") || "None set up"}</dd>
        <dt>Backup codes left</dt><dd>{profile.security.backup_codes_remaining}</dd>
      </dl>
      <p className="hint">
        Your role and username can only be changed by an administrator. If you lose your phone or
        camera access, an administrator can reset your second step.
      </p>
    </section>
  );
}

/* ---------------- Email OTP Setup ---------------- */
function EmailOTPSetup({ email, onDone }) {
  const [otp, setOtp] = useState("");
  const [sent, setSent] = useState(false);
  const [maskedEmail, setMaskedEmail] = useState("");
  const [msg, setMsg] = useState({ ok: true, text: "" });
  const [busy, setBusy] = useState(false);

  const sendOTP = async (e) => {
    e.preventDefault();
    setBusy(true);
    setMsg({ ok: true, text: "" });
    try {
      const r = await api("/auth/mfa/email/setup/", { method: "POST", body: {} });
      setMaskedEmail(r.email_masked);
      setSent(true);
      setMsg({ ok: true, text: "Verification code sent to your email." });
    } catch (e) {
      setMsg({ ok: false, text: e.message });
    } finally {
      setBusy(false);
    }
  };

  const verifyOTP = async (e) => {
    e.preventDefault();
    setBusy(true);
    setMsg({ ok: true, text: "" });
    try {
      await api("/auth/mfa/email/verify/", { method: "POST", body: { otp } });
      setMsg({ ok: true, text: "Email verification enabled!" });
      setTimeout(onDone, 1000);
    } catch (e) {
      setMsg({ ok: false, text: e.message });
    } finally {
      setBusy(false);
    }
  };

  return (
    <section className="panel">
      <h2><EmailIcon fontSize="small" /> Set up email verification</h2>
      {!sent ? (
        <>
          <p>A verification code will be sent to your account email: {email || "No email address is set."}</p>
          <form onSubmit={sendOTP}>
            <Notice ok={msg.ok}>{msg.text}</Notice>
            <button disabled={busy}>{busy ? "Sending..." : "Send code"}</button>
            <button type="button" className="link" onClick={onDone}>Cancel</button>
          </form>
        </>
      ) : (
        <>
          <p>We sent a 6-digit code to {maskedEmail}</p>
          <form onSubmit={verifyOTP}>
            <label>Enter verification code
              <input type="text" value={otp} onChange={(e) => setOtp(e.target.value)} inputMode="numeric" maxLength={6} required />
            </label>
            <Notice ok={msg.ok}>{msg.text}</Notice>
            <button disabled={busy}>{busy ? "Verifying..." : "Verify"}</button>
            <button type="button" className="link" onClick={onDone}>Cancel</button>
          </form>
        </>
      )}
    </section>
  );
}

/* ---------------- SMS OTP Setup ---------------- */
function SMSOTPSetup({ onDone }) {
  const [phone, setPhone] = useState("");
  const [otp, setOtp] = useState("");
  const [sent, setSent] = useState(false);
  const [maskedPhone, setMaskedPhone] = useState("");
  const [msg, setMsg] = useState({ ok: true, text: "" });
  const [busy, setBusy] = useState(false);

  const sendOTP = async (e) => {
    e.preventDefault();
    setBusy(true);
    setMsg({ ok: true, text: "" });
    try {
      const r = await api("/auth/mfa/sms/setup/", { method: "POST", body: { phone_number: phone } });
      setMaskedPhone(r.phone_masked);
      setSent(true);
      setMsg({ ok: true, text: "Verification code sent to your phone." });
    } catch (e) {
      setMsg({ ok: false, text: e.message });
    } finally {
      setBusy(false);
    }
  };

  const verifyOTP = async (e) => {
    e.preventDefault();
    setBusy(true);
    setMsg({ ok: true, text: "" });
    try {
      await api("/auth/mfa/sms/verify/", { method: "POST", body: { otp } });
      setMsg({ ok: true, text: "SMS verification enabled!" });
      setTimeout(onDone, 1000);
    } catch (e) {
      setMsg({ ok: false, text: e.message });
    } finally {
      setBusy(false);
    }
  };

  return (
    <section className="panel">
      <h2><PhoneIcon fontSize="small" /> Set up SMS verification</h2>
      {!sent ? (
        <>
          <p>Enter your phone number to receive a verification code via SMS.</p>
          <form onSubmit={sendOTP}>
            <label>Phone number
              <input type="tel" value={phone} onChange={(e) => setPhone(e.target.value)} placeholder="+1234567890" required />
            </label>
            <Notice ok={msg.ok}>{msg.text}</Notice>
            <button disabled={busy}>{busy ? "Sending..." : "Send code"}</button>
            <button type="button" className="link" onClick={onDone}>Cancel</button>
          </form>
        </>
      ) : (
        <>
          <p>We sent a 6-digit code to {maskedPhone}</p>
          <form onSubmit={verifyOTP}>
            <label>Enter verification code
              <input type="text" value={otp} onChange={(e) => setOtp(e.target.value)} inputMode="numeric" maxLength={6} required />
            </label>
            <Notice ok={msg.ok}>{msg.text}</Notice>
            <button disabled={busy}>{busy ? "Verifying..." : "Verify"}</button>
            <button type="button" className="link" onClick={() => setSent(false)}>Change phone</button>
          </form>
        </>
      )}
    </section>
  );
}

/* ---------------- Active sessions ---------------- */
function EncryptionDevices() {
  const [devices, setDevices] = useState(null);
  const [msg, setMsg] = useState({ ok: true, text: "" });
  const [busy, setBusy] = useState("");

  const load = useCallback(() => {
    api("/auth/encryption/keys/")
      .then(setDevices)
      .catch((e) => setMsg({ ok: false, text: e.message }));
  }, []);

  useEffect(() => { load(); }, [load]);

  async function revoke(device) {
    if (!window.confirm(`Revoke encryption key ${device.key_id.slice(0, 12)}…? This device will not be able to decrypt messages sent after revocation.`)) return;
    setBusy(device.key_id);
    setMsg({ ok: true, text: "" });
    try {
      await api(`/auth/encryption/keys/${encodeURIComponent(device.key_id)}/revoke/`, { method: "DELETE" });
      if (device.key_id === publicKeyId()) forgetIdentity();
      setMsg({ ok: true, text: "Encryption device revoked." });
      load();
    } catch (e) {
      setMsg({ ok: false, text: e.message });
    } finally {
      setBusy("");
    }
  }

  return (
    <section className="panel">
      <h2><DevicesIcon fontSize="small" /> Encryption devices</h2>
      <p className="hint">Revoking a device prevents future messages from being encrypted to its key. It does not erase messages that device already decrypted.</p>
      {!devices && <p className="hint">Loading...</p>}
      {devices && devices.length === 0 && <p className="hint">No active encryption devices.</p>}
      {devices && devices.length > 0 && (
        <ul className="methods">
          {devices.map((device) => (
            <li key={device.key_id} className="row">
              <span className="grow">
                <DevicesIcon fontSize="small" /> Key {device.key_id.slice(0, 12)}…
                <div className="hint">Registered {when(device.created_at)}</div>
              </span>
              <button
                className="small danger"
                disabled={busy !== ""}
                onClick={() => revoke(device)}
              >
                {busy === device.key_id ? "Revoking..." : "Revoke"}
              </button>
            </li>
          ))}
        </ul>
      )}
      <Notice ok={msg.ok}>{msg.text}</Notice>
    </section>
  );
}

function ActiveSessions() {
  const [sessions, setSessions] = useState(null);
  const [msg, setMsg] = useState({ ok: true, text: "" });
  const [busy, setBusy] = useState("");

  const load = useCallback(() => {
    api("/auth/sessions/")
      .then((s) => setSessions(s))
      .catch((e) => setMsg({ ok: false, text: e.message }));
  }, []);

  useEffect(() => { load(); }, [load]);

  async function revoke(s) {
    if (!window.confirm(`Sign out of "${s.device_name || s.device_type}"?`)) return;
    setBusy(String(s.id));
    setMsg({ ok: true, text: "" });
    try {
      await api(`/auth/sessions/${s.id}/revoke/`, { method: "DELETE" });
      setMsg({ ok: true, text: "That device was signed out." });
      load();
    } catch (e) {
      setMsg({ ok: false, text: e.message });
    } finally {
      setBusy("");
    }
  }

  async function revokeAll() {
    if (!window.confirm("Sign out of every device except this one?")) return;
    setBusy("all");
    setMsg({ ok: true, text: "" });
    try {
      const res = await api("/auth/sessions/revoke-all/", { method: "POST" });
      setMsg({ ok: true, text: res.detail });
      load();
    } catch (e) {
      setMsg({ ok: false, text: e.message });
    } finally {
      setBusy("");
    }
  }

  return (
    <section className="panel">
      <h2><DevicesIcon fontSize="small" /> Active sessions</h2>
      <p className="hint">Devices currently signed in to your account. Sign out any you do not recognise.</p>
      {!sessions && <p className="hint">Loading...</p>}
      {sessions && sessions.length === 0 && <p className="hint">No active sessions.</p>}
      {sessions && sessions.length > 0 && (
        <ul className="methods">
          {sessions.map((s) => (
            <li key={s.id} className="row">
              <span className="grow">
                <DevicesIcon fontSize="small" /> {s.device_name || s.device_type}
                <div className="hint">{s.ip_address}{s.location ? ` - ${s.location}` : ""}</div>
                <div className="hint">Last active {when(s.last_activity)}</div>
              </span>
              <button className="small danger" disabled={busy === String(s.id)} onClick={() => revoke(s)}>
                {busy === String(s.id) ? "Signing out..." : "Sign out"}
              </button>
            </li>
          ))}
        </ul>
      )}
      <div className="filters">
        <button className="small secondary" disabled={busy !== ""} onClick={load}>
          <RefreshIcon fontSize="small" /> Refresh
        </button>
        <button
          className="small secondary"
          disabled={!sessions || sessions.length <= 1 || busy !== ""}
          onClick={revokeAll}
        >
          {busy === "all" ? "Signing out..." : "Sign out of all other devices"}
        </button>
      </div>
      <Notice ok={msg.ok}>{msg.text}</Notice>
    </section>
  );
}

/* ---------------- Two-factor enforcement (admins) ---------------- */
function MfaEnforcement({ role }) {
  const [org, setOrg] = useState(null);
  const [form, setForm] = useState({ mfa_enforced: false, mfa_required_roles: [], mfa_grace_days: 7 });
  const [msg, setMsg] = useState({ ok: true, text: "" });
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    if (role !== "admin") return;
    api("/auth/organizations/")
      .then((orgs) => {
        const first = orgs[0];
        if (!first) return;
        setOrg(first);
        setForm({
          mfa_enforced: !!first.mfa_enforced,
          mfa_required_roles: first.mfa_required_roles || [],
          mfa_grace_days: first.mfa_grace_days ?? 7,
        });
      })
      .catch((e) => setMsg({ ok: false, text: e.message }));
  }, [role]);

  if (role !== "admin" || !org) return null;

  const toggleRole = (r) => setForm((f) => ({
    ...f,
    mfa_required_roles: f.mfa_required_roles.includes(r)
      ? f.mfa_required_roles.filter((x) => x !== r)
      : [...f.mfa_required_roles, r],
  }));

  async function save(e) {
    e.preventDefault();
    setBusy(true);
    setMsg({ ok: true, text: "" });
    try {
      await api(`/auth/organizations/${org.id}/`, { method: "PATCH", body: form });
      setMsg({ ok: true, text: "Two-factor enforcement updated." });
    } catch (err) {
      setMsg({ ok: false, text: err.message });
    } finally {
      setBusy(false);
    }
  }

  return (
    <form className="panel" onSubmit={save}>
      <h2><SecurityIcon fontSize="small" /> Two-factor enforcement</h2>
      <p className="hint">Require a second sign-in step for the selected roles in {org.name}.</p>
      <label className="row">
        <input type="checkbox" checked={form.mfa_enforced}
          onChange={(e) => setForm({ ...form, mfa_enforced: e.target.checked })} />
        <span className="grow">Enforce two-factor authentication</span>
      </label>
      <fieldset className="filters" disabled={!form.mfa_enforced}>
        {ROLE_KEYS.map((r) => (
          <label key={r} className="row">
            <input type="checkbox" checked={form.mfa_required_roles.includes(r)} onChange={() => toggleRole(r)} />
            <span>{ROLE_LABELS[r]}</span>
          </label>
        ))}
      </fieldset>
      <label>Grace period (days)
        <input type="number" min="0" value={form.mfa_grace_days}
          onChange={(e) => setForm({ ...form, mfa_grace_days: e.target.value })} />
      </label>
      <Notice ok={msg.ok}>{msg.text}</Notice>
      <button disabled={busy}>{busy ? "Saving..." : "Save enforcement"}</button>
    </form>
  );
}

/* ---------------- Screen ---------------- */
export default function Settings({ onUpdated }) {
  const [profile, setProfile] = useState(null);
  const [error, setError] = useState("");

  const reload = useCallback(() => {
    api("/auth/profile/")
      .then((p) => { setProfile(p); onUpdated(p); })
      .catch((e) => setError(e.message));
  }, [onUpdated]);

  useEffect(() => { reload(); }, [reload]);

  if (error) return <p className="error">{error}</p>;
  if (!profile) return <p className="hint">Loading...</p>;

  const saved = (p) => { setProfile(p); onUpdated(p); };

  return (
    <div className="settings">
      <ProfileForm key={profile.email + profile.first_name + profile.last_name} profile={profile} onSaved={saved} />
      <NotificationPreferences />
      <PasswordForm />
      <SecurityMethods profile={profile} onChanged={reload} />
      <MfaEnforcement role={profile.role} />
      <EncryptionDevices />
      <ActiveSessions />
      <AccountFacts profile={profile} />
    </div>
  );
}