import { useCallback, useEffect, useState } from "react";
import { api } from "./apiClient";
import { fullName, when } from "./Messages";
import {
    AttachFileIcon,
    CheckCircleIcon,
    CloseIcon,
    DeleteIcon,
    DescriptionIcon,
    HistoryIcon,
    HourglassEmptyIcon,
    LockIcon,
    SendIcon,
    UploadIcon,
    VisibilityIcon,
    WarningIcon,
} from "../components/Icons";

const MAX_MB = 25;

function sizeLabel(bytes) {
    if (!bytes) return "0 KB";
    if (bytes < 1024 * 1024) return `${Math.max(1, Math.round(bytes / 1024))} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

function ScanBadge({ status }) {
    if (status === "infected") {
        return <span className="hint"><WarningIcon fontSize="inherit" /> Blocked</span>;
    }
    if (status === "clean") {
        return <span className="hint"><CheckCircleIcon fontSize="inherit" /> Clean</span>;
    }
    return <span className="hint"><HourglassEmptyIcon fontSize="inherit" /> Scanning</span>;
}

/* ---------------- Upload ---------------- */
function Upload({ onDone }) {
    const [file, setFile] = useState(null);
    const [description, setDescription] = useState("");
    const [classification, setClassification] = useState("PUBLIC");
    const [msg, setMsg] = useState({ ok: true, text: "" });
    const [busy, setBusy] = useState(false);

    async function submit(e) {
        e.preventDefault();
        if (!file) return;
        setBusy(true);
        setMsg({ ok: true, text: "" });
        try {
            const form = new FormData();
            form.append("file", file);
            if (description.trim()) form.append("description", description.trim());
            form.append("classification", classification);
            await api("/files/", { method: "POST", body: form, isForm: true });
            setFile(null);
            setDescription("");
            setClassification("PUBLIC");
            setMsg({ ok: true, text: "File uploaded." });
            onDone();
        } catch (err) {
            setMsg({ ok: false, text: err.message });
        } finally {
            setBusy(false);
        }
    }

    return (
        <form className="panel" onSubmit={submit}>
            <h2><UploadIcon fontSize="small" /> Upload a file</h2>
            <p className="hint">Up to {MAX_MB} MB. Images, PDFs, documents, spreadsheets, audio and zip files.</p>
            <div className="grid2">
                <label>File
                    <input type="file" onChange={(e) => setFile(e.target.files[0] || null)} />
                </label>
                <label>Description (optional)
                    <input value={description} onChange={(e) => setDescription(e.target.value)} maxLength={500} placeholder="What is this file?" />
                </label>
                <label>Classification
                    <select value={classification} onChange={(e) => setClassification(e.target.value)}>
                        <option value="PUBLIC">Public</option>
                        <option value="RESTRICTED">Restricted</option>
                        <option value="CONFIDENTIAL">Confidential</option>
                    </select>
                </label>
            </div>
            {msg.text && <p className={msg.ok ? "notice" : "error"}>{msg.text}</p>}
            <button disabled={busy || !file}>{busy ? "Uploading..." : "Upload"}</button>
        </form>
    );
}

/* ---------------- Share modal ---------------- */
function ShareModal({ file, onClose, onShared }) {
    const [query, setQuery] = useState("");
    const [results, setResults] = useState([]);
    const [recipient, setRecipient] = useState(null);
    const [access, setAccess] = useState("download");
    const [days, setDays] = useState("");
    const [share, setShare] = useState(null);
    const [error, setError] = useState("");
    const [busy, setBusy] = useState(false);

    useEffect(() => {
        const t = setTimeout(() => {
            api(`/auth/users/?q=${encodeURIComponent(query)}`)
                .then(setResults)
                .catch(() => setResults([]));
        }, 250);
        return () => clearTimeout(t);
    }, [query]);

    async function create() {
        setBusy(true);
        setError("");
        try {
            const body = { file_id: file.id, access };
            if (recipient) body.user_id = recipient.id;
            if (days) body.expires_in_days = Number(days);
            const created = await api("/files/shares/", { method: "POST", body });
            setShare(created);
            onShared();
        } catch (e) {
            setError(e.message);
        } finally {
            setBusy(false);
        }
    }

    const link = share ? `${window.location.origin}/api/files/link/${share.token}/` : "";

    return (
        <div className="modal-backdrop" onClick={(e) => { if (e.target === e.currentTarget) onClose(); }}>
            <div className="modal">
                <header className="modal-head">
                    <h2>Share “{file.original_name}”</h2>
                    <button type="button" className="ghost" onClick={onClose}><CloseIcon fontSize="small" /></button>
                </header>
                <div className="modal-body">
                    {share ? (
                        <>
                            <p className="notice">Share created.</p>
                            {share.shared_with
                                ? <p>Shared with <strong>{share.shared_with}</strong>.</p>
                                : (
                                    <>
                                        <p className="hint">Anyone signed in with this link can retrieve the file:</p>
                                        <input readOnly value={link} onFocus={(e) => e.target.select()} />
                                        <button
                                            type="button"
                                            className="small"
                                            onClick={() => { navigator.clipboard?.writeText(link); }}
                                        >
                                            Copy link
                                        </button>
                                    </>
                                )}
                            {share.expires_at && <p className="hint">Expires {when(share.expires_at)}.</p>}
                            <button type="button" onClick={onClose}>Done</button>
                        </>
                    ) : (
                        <>
                            <label>Share with (leave empty to create a link)
                                <input value={recipient ? fullName(recipient) : query} onChange={(e) => { setRecipient(null); setQuery(e.target.value); }} placeholder="Search people" />
                            </label>
                            {!recipient && query.trim().length >= 1 && results.length > 0 && (
                                <ul className="conversation-list">
                                    {results.map((u) => (
                                        <li key={u.id}>
                                            <button type="button" className="conv-item" onClick={() => { setRecipient(u); setResults([]); }}>
                                                <strong>{fullName(u)}</strong>
                                                <small>{u.username}</small>
                                            </button>
                                        </li>
                                    ))}
                                </ul>
                            )}
                            <div className="grid2">
                                <label>Access
                                    <select value={access} onChange={(e) => setAccess(e.target.value)}>
                                        <option value="download">Download</option>
                                        <option value="view">View only</option>
                                    </select>
                                </label>
                                <label>Expires in (days, optional)
                                    <input type="number" min="1" max="30" value={days} onChange={(e) => setDays(e.target.value)} />
                                </label>
                            </div>
                            {error && <p className="error">{error}</p>}
                            <button disabled={busy} onClick={create}>{busy ? "Sharing..." : "Create share"}</button>
                        </>
                    )}
                </div>
            </div>
        </div>
    );
}

/* ---------------- Version history ---------------- */
function HistoryModal({ file, onClose, onRestored }) {
    const [versions, setVersions] = useState(null);
    const [error, setError] = useState("");
    const [busy, setBusy] = useState(false);

    const load = useCallback(
        () => api(`/files/${file.id}/versions/`).then(setVersions).catch((e) => setError(e.message)),
        [file.id]
    );
    useEffect(() => { load(); }, [load]);

    async function restore(v) {
        if (!window.confirm(`Restore version ${v.version} of “${file.original_name}”?`)) return;
        setBusy(true);
        setError("");
        try {
            await api(`/files/${file.id}/versions/${v.version}/restore/`, { method: "POST" });
            load();
            onRestored();
        } catch (e) {
            setError(e.message);
        } finally {
            setBusy(false);
        }
    }

    return (
        <div className="modal-backdrop" onClick={(e) => { if (e.target === e.currentTarget) onClose(); }}>
            <div className="modal">
                <header className="modal-head">
                    <h2>History — {file.original_name}</h2>
                    <button type="button" className="ghost" onClick={onClose}><CloseIcon fontSize="small" /></button>
                </header>
                <div className="modal-body">
                    {error && <p className="error">{error}</p>}
                    {!versions && !error && <p className="hint">Loading versions…</p>}
                    {versions && versions.length === 0 && <p className="hint">No versions recorded.</p>}
                    {versions && versions.length > 0 && (
                        <div className="tablewrap">
                            <table>
                                <thead><tr><th>Version</th><th>Size</th><th>By</th><th>When</th><th>Note</th><th></th></tr></thead>
                                <tbody>
                                    {versions.map((v) => (
                                        <tr key={v.version}>
                                            <td>v{v.version}{v.is_current ? " (current)" : ""}</td>
                                            <td>{sizeLabel(v.size)}</td>
                                            <td>{v.uploaded_by}</td>
                                            <td>{when(v.created_at)}</td>
                                            <td>{v.note || "—"}</td>
                                            <td>
                                                {!v.is_current && (
                                                    <button className="small secondary" disabled={busy} onClick={() => restore(v)}>
                                                        Restore
                                                    </button>
                                                )}
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </div>
                    )}
                    <button type="button" onClick={onClose}>Close</button>
                </div>
            </div>
        </div>
    );
}

/* ---------------- Shares ---------------- */
function Shares({ reloadKey }) {
    const [shares, setShares] = useState(null);
    const [error, setError] = useState("");

    const load = useCallback(
        () => api("/files/shares/").then(setShares).catch((e) => setError(e.message)),
        []
    );
    useEffect(() => { load(); }, [load, reloadKey]);

    async function revoke(s) {
        if (!window.confirm(`Revoke the share of “${s.file_name}”?`)) return;
        try {
            await api(`/files/shares/${s.id}/`, { method: "DELETE" });
            load();
        } catch (e) {
            setError(e.message);
        }
    }

    return (
        <section className="panel">
            <h2><SendIcon fontSize="small" /> Active shares</h2>
            {error && <p className="error">{error}</p>}
            {shares && shares.length === 0 && <p className="hint">You have not shared any files yet.</p>}
            {shares && shares.length > 0 && (
                <div className="tablewrap">
                    <table>
                        <thead><tr><th>File</th><th>Shared with</th><th>Access</th><th>Expires</th><th>Opens</th><th></th></tr></thead>
                        <tbody>
                            {shares.map((s) => (
                                <tr key={s.id}>
                                    <td>{s.file_name}</td>
                                    <td>{s.shared_with || "Anyone with link"}</td>
                                    <td>{s.access === "view" ? "View only" : "Download"}</td>
                                    <td>{s.expires_at ? when(s.expires_at) : "Never"}{s.is_expired ? " (expired)" : ""}</td>
                                    <td>{s.accessed_count}</td>
                                    <td><button className="small danger" onClick={() => revoke(s)}>Revoke</button></td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            )}
        </section>
    );
}

/* ---------------- Screen ---------------- */
export default function Files() {
    const [files, setFiles] = useState(null);
    const [error, setError] = useState("");
    const [sharing, setSharing] = useState(null);
    const [history, setHistory] = useState(null);
    const [version, setVersion] = useState(0);

    const load = useCallback(
        () => api("/files/").then(setFiles).catch((e) => setError(e.message)),
        []
    );
    useEffect(() => { load(); }, [load]);

    function bump() { setVersion((v) => v + 1); load(); }

    async function remove(f) {
        if (!window.confirm(`Delete “${f.original_name}”?`)) return;
        try {
            await api(`/files/${f.id}/`, { method: "DELETE" });
            load();
        } catch (e) {
            setError(e.message);
        }
    }

    async function download(f) {
        try {
            const { url } = await api(`/files/${f.id}/signed/`);
            window.open(url, "_blank");
        } catch {
            window.open(`/api/files/${f.id}/download/`, "_blank");
        }
    }

    return (
        <div className="settings">
            <Upload onDone={bump} />

            <section className="panel">
                <h2><DescriptionIcon fontSize="small" /> Secure files</h2>
                <p className="hint">Files above your clearance are hidden. View-only shares cannot be downloaded.</p>
                {error && <p className="error">{error}</p>}
                {files && files.length === 0 && <p className="hint">No files yet. Upload one above.</p>}
                {files && files.length > 0 && (
                    <div className="tablewrap">
                        <table>
                            <thead><tr><th>Name</th><th>Classification</th><th>Size</th><th>Scan</th><th>Owner</th><th>Added</th><th></th></tr></thead>
                            <tbody>
                                {files.map((f) => (
                                    <tr key={f.id}>
                                        <td>
                                            <AttachFileIcon fontSize="small" /> {f.original_name}
                                            {f.shared_with_me && <span className="hint"> · shared with you <LockIcon fontSize="inherit" /></span>}
                                            {f.description && <div className="hint">{f.description}</div>}
                                        </td>
                                        <td>{f.classification}</td>
                                        <td>{sizeLabel(f.size)}</td>
                                        <td><ScanBadge status={f.scan_status} /></td>
                                        <td>{f.is_owner ? "You" : f.owner}</td>
                                        <td>{when(f.created_at)}</td>
                                        <td className="file-actions">
                                            <button className="small" onClick={() => download(f)}>
                                                <VisibilityIcon fontSize="small" /> Download
                                            </button>
                                            {f.is_owner && (
                                                <>
                                                    <button className="small secondary" onClick={() => setSharing(f)}>Share</button>
                                                    <button className="small secondary" onClick={() => setHistory(f)}>
                                                        <HistoryIcon fontSize="small" /> History
                                                    </button>
                                                    <button className="small danger" onClick={() => remove(f)}>
                                                        <DeleteIcon fontSize="small" /> Delete
                                                    </button>
                                                </>
                                            )}
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                )}
            </section>

            <Shares reloadKey={version} />

            {sharing && (
                <ShareModal file={sharing} onClose={() => setSharing(null)} onShared={bump} />
            )}
            {history && (
                <HistoryModal file={history} onClose={() => setHistory(null)} onRestored={bump} />
            )}
        </div>
    );
}
