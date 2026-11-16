import { useCallback, useEffect, useState } from "react";
import {
    ResponsiveContainer, LineChart, Line, XAxis, YAxis, Tooltip, CartesianGrid,
} from "recharts";
import { api } from "./apiClient";
import { when } from "./Messages";
import { SecurityIcon, WarningIcon, HistoryIcon, RefreshIcon } from "../components/Icons";

const SEVERITY_LABELS = { low: "Low", medium: "Medium", high: "High", critical: "Critical" };
const ALERT_STATUSES = [["open", "Open"], ["investigating", "Investigating"], ["resolved", "Resolved"], ["dismissed", "Dismissed"]];

export default function Security() {
    const [data, setData] = useState(null);
    const [alerts, setAlerts] = useState([]);
    const [attempts, setAttempts] = useState([]);
    const [error, setError] = useState("");
    const [busy, setBusy] = useState("");

    const load = useCallback(() => {
        Promise.all([
            api("/audit/security/dashboard/"),
            api("/audit/security/alerts/?limit=100"),
            api("/audit/security/login-attempts/?limit=100"),
        ])
            .then(([d, a, l]) => { setData(d); setAlerts(a); setAttempts(l); setError(""); })
            .catch((e) => setError(e.message));
    }, []);

    useEffect(() => { load(); }, [load]);

    async function setStatus(alert, status) {
        setBusy(String(alert.id));
        try {
            await api(`/audit/security/alerts/${alert.id}/`, { method: "PATCH", body: { status } });
            load();
        } catch (e) {
            setError(e.message);
        } finally {
            setBusy("");
        }
    }

    if (error) return <p className="error">{error}</p>;
    if (!data) return <p className="hint">Loading...</p>;

    const trend = data.failed_logins_trend.map((d) => ({ day: d.date, count: d.count }));

    return (
        <div className="analytics">
            <div className="filters">
                <button className="small secondary" onClick={load}><RefreshIcon fontSize="small" /> Refresh</button>
            </div>

            <div className="tiles">
                <div className="tile"><b>{data.alerts.open}</b><span>Open alerts</span></div>
                <div className="tile"><b>{data.alerts.critical}</b><span>Critical</span></div>
                <div className="tile"><b>{data.alerts.high}</b><span>High severity</span></div>
                <div className="tile"><b>{data.logins.failed_24h}</b><span>Failed sign-ins (24h)</span></div>
                <div className="tile"><b>{data.logins.success_24h}</b><span>Successful sign-ins (24h)</span></div>
                <div className="tile"><b>{data.logins.suspicious_ips}</b><span>IPs with 5+ failures</span></div>
            </div>

            <section className="panel">
                <h2><WarningIcon fontSize="small" /> Failed sign-ins (last 7 days)</h2>
                <ResponsiveContainer width="100%" height={240}>
                    <LineChart data={trend}>
                        <CartesianGrid strokeDasharray="3 3" />
                        <XAxis dataKey="day" />
                        <YAxis allowDecimals={false} />
                        <Tooltip />
                        <Line type="monotone" dataKey="count" name="Failed" stroke="#b42318" dot={false} />
                    </LineChart>
                </ResponsiveContainer>
            </section>

            <section className="panel">
                <h2><SecurityIcon fontSize="small" /> Security alerts</h2>
                <p className="hint">Triage alerts as you investigate them.</p>
                <div className="tablewrap">
                    <table>
                        <thead>
                            <tr><th>Raised</th><th>Alert</th><th>Severity</th><th>User</th><th>IP</th><th>Status</th></tr>
                        </thead>
                        <tbody>
                            {alerts.length === 0 && (
                                <tr><td colSpan={6} className="hint">No security alerts recorded.</td></tr>
                            )}
                            {alerts.map((a) => (
                                <tr key={a.id}>
                                    <td>{when(a.created_at)}</td>
                                    <td>
                                        <strong>{a.title}</strong>
                                        {a.description && <div className="hint">{a.description}</div>}
                                    </td>
                                    <td><span className="role-badge">{SEVERITY_LABELS[a.severity] || a.severity}</span></td>
                                    <td>{a.user || "-"}</td>
                                    <td>{a.ip_address || "-"}</td>
                                    <td>
                                        <select
                                            value={a.status}
                                            disabled={busy === String(a.id)}
                                            onChange={(e) => setStatus(a, e.target.value)}
                                        >
                                            {ALERT_STATUSES.map(([k, label]) => <option key={k} value={k}>{label}</option>)}
                                        </select>
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            </section>

            <section className="panel">
                <h2><HistoryIcon fontSize="small" /> Recent sign-in attempts</h2>
                <div className="tablewrap">
                    <table>
                        <thead>
                            <tr><th>When</th><th>Username</th><th>Result</th><th>IP</th><th>User agent</th></tr>
                        </thead>
                        <tbody>
                            {attempts.length === 0 && (
                                <tr><td colSpan={5} className="hint">No sign-in attempts recorded.</td></tr>
                            )}
                            {attempts.map((a) => (
                                <tr key={a.id}>
                                    <td>{when(a.created_at)}</td>
                                    <td>{a.username}</td>
                                    <td>{a.success ? "Success" : "Failed"}</td>
                                    <td>{a.ip_address}</td>
                                    <td className="detail">{a.user_agent}</td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            </section>
        </div>
    );
}
