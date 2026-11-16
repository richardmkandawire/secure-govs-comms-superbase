import { Fragment, useCallback, useEffect, useMemo, useState } from "react";
import { api } from "./apiClient";
import { fullName } from "./Messages";
import { BusinessIcon, PersonIcon, RefreshIcon, SecurityIcon } from "../components/Icons";

const ROLES = [
    ["admin", "Administrator"],
    ["dept_head", "Department head"],
    ["staff", "Staff"],
    ["citizen", "Citizen"],
];

function useCatalogue() {
    const [perms, setPerms] = useState(null);
    const [error, setError] = useState("");
    useEffect(() => {
        api("/auth/permissions/")
            .then((p) => { setPerms(p); setError(""); })
            .catch((e) => setError(e.message));
    }, []);
    const modules = useMemo(() => [...new Set((perms || []).map((p) => p.module))].sort(), [perms]);
    const actions = useMemo(() => [...new Set((perms || []).map((p) => p.action))].sort(), [perms]);
    return { perms, modules, actions, error };
}

/* ---------------- Role grants ---------------- */
function RoleGrants() {
    const { modules, actions, error: catError } = useCatalogue();
    const [grants, setGrants] = useState(null);
    const [error, setError] = useState("");
    const [busy, setBusy] = useState("");

    const load = useCallback(
        () => api("/auth/permissions/roles/").then(setGrants).catch((e) => setError(e.message)),
        []
    );
    useEffect(() => { load(); }, [load]);

    const granted = useMemo(
        () => new Set((grants || []).map((g) => `${g.role}|${g.permission.module}|${g.permission.action}`)),
        [grants]
    );

    async function toggle(role, module, action) {
        const key = `${role}|${module}|${action}`;
        setBusy(key);
        setError("");
        try {
            if (granted.has(key)) {
                await api(`/auth/permissions/roles/?role=${role}&module=${module}&action=${action}`, { method: "DELETE" });
            } else {
                await api("/auth/permissions/roles/", { method: "POST", body: { role, module, action } });
            }
            await load();
        } catch (e) {
            setError(e.message);
        } finally {
            setBusy("");
        }
    }

    return (
        <section className="panel">
            <h2><BusinessIcon fontSize="small" /> Role permissions</h2>
            <p className="hint">Tick a box to grant a module action to a role. Changes take effect immediately for everyone with that role.</p>
            {(error || catError) && <p className="error">{error || catError}</p>}
            {!modules.length && <p className="hint">Loading...</p>}
            {modules.length > 0 && (
                <div className="tablewrap">
                    <table>
                        <thead>
                            <tr>
                                <th>Module / action</th>
                                {ROLES.map(([k, label]) => <th key={k}>{label}</th>)}
                            </tr>
                        </thead>
                        <tbody>
                            {modules.map((module) => (
                                <Fragment key={module}>
                                    <tr className="matrix-group">
                                        <td colSpan={ROLES.length + 1}>{module}</td>
                                    </tr>
                                    {actions.map((action) => (
                                        <tr key={`${module}.${action}`}>
                                            <td>{action}</td>
                                            {ROLES.map(([role]) => {
                                                const key = `${role}|${module}|${action}`;
                                                return (
                                                    <td key={role}>
                                                        <input
                                                            type="checkbox"
                                                            checked={granted.has(key)}
                                                            disabled={busy === key}
                                                            onChange={() => toggle(role, module, action)}
                                                            aria-label={`${role} ${module} ${action}`}
                                                        />
                                                    </td>
                                                );
                                            })}
                                        </tr>
                                    ))}
                                </Fragment>
                            ))}
                        </tbody>
                    </table>
                </div>
            )}
        </section>
    );
}

/* ---------------- Per-user overrides ---------------- */
function UserOverrides() {
    const { modules, actions } = useCatalogue();
    const [users, setUsers] = useState([]);
    const [selected, setSelected] = useState("");
    const [overrides, setOverrides] = useState(null);
    const [error, setError] = useState("");
    const [busy, setBusy] = useState("");

    useEffect(() => {
        api("/admin/users/?status=approved")
            .then(setUsers)
            .catch((e) => setError(e.message));
    }, []);

    const load = useCallback((userId) => {
        if (!userId) { setOverrides(null); return; }
        api(`/auth/permissions/users/?user_id=${userId}`)
            .then((d) => { setOverrides(d); setError(""); })
            .catch((e) => setError(e.message));
    }, []);

    useEffect(() => { load(selected); }, [selected, load]);

    const state = useMemo(() => {
        const map = {};
        (overrides || []).forEach((o) => {
            map[`${o.permission.module}|${o.permission.action}`] = o.granted;
        });
        return map;
    }, [overrides]);

    async function setGrant(module, action, granted) {
        const key = `${module}|${action}`;
        setBusy(key);
        setError("");
        try {
            await api("/auth/permissions/users/", {
                method: "POST",
                body: { user_id: selected, module, action, granted },
            });
            await load(selected);
        } catch (e) {
            setError(e.message);
        } finally {
            setBusy("");
        }
    }

    return (
        <section className="panel">
            <h2><PersonIcon fontSize="small" /> User overrides</h2>
            <p className="hint">
                Allow grants a permission directly to one person; Deny explicitly blocks it even if their role
                allows it. An individual override always takes precedence over the role default.
            </p>
            <div className="filters">
                <select value={selected} onChange={(e) => setSelected(e.target.value)}>
                    <option value="">Select a user…</option>
                    {users.map((u) => <option key={u.id} value={u.id}>{fullName(u)} ({u.username})</option>)}
                </select>
                <button className="small secondary" disabled={!selected} onClick={() => load(selected)}>
                    <RefreshIcon fontSize="small" /> Refresh
                </button>
            </div>
            {error && <p className="error">{error}</p>}
            {!selected && <p className="hint">Choose a user to manage their individual permissions.</p>}
            {selected && modules.length > 0 && (
                <div className="tablewrap">
                    <table>
                        <thead><tr><th>Module / action</th><th>Override</th></tr></thead>
                        <tbody>
                            {modules.map((module) => (
                                <Fragment key={module}>
                                    <tr className="matrix-group"><td colSpan={2}>{module}</td></tr>
                                    {actions.map((action) => {
                                        const key = `${module}|${action}`;
                                        const value = state[key];
                                        return (
                                            <tr key={key}>
                                                <td>{action}</td>
                                                <td>
                                                    <button
                                                        type="button"
                                                        className={value === true ? "small" : "small secondary"}
                                                        disabled={busy === key}
                                                        onClick={() => setGrant(module, action, true)}
                                                    >
                                                        Allow
                                                    </button>{" "}
                                                    <button
                                                        type="button"
                                                        className={value === false ? "small danger" : "small secondary"}
                                                        disabled={busy === key}
                                                        onClick={() => setGrant(module, action, false)}
                                                    >
                                                        Deny
                                                    </button>
                                                    {value === undefined && <span className="hint"> inherits role</span>}
                                                </td>
                                            </tr>
                                        );
                                    })}
                                </Fragment>
                            ))}
                        </tbody>
                    </table>
                </div>
            )}
        </section>
    );
}

export default function Permissions() {
    return (
        <div className="settings">
            <section className="panel">
                <h2><SecurityIcon fontSize="small" /> Access control</h2>
                <p className="hint">
                    Roles bundle permissions; individual users can be granted or denied on top. Modules cover messaging,
                    files, users, audit, security and analytics.
                </p>
            </section>
            <RoleGrants />
            <UserOverrides />
        </div>
    );
}
