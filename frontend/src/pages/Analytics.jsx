import { useEffect, useState } from "react";
import {
  ResponsiveContainer, LineChart, Line, XAxis, YAxis,
  Tooltip, CartesianGrid, BarChart, Bar, Legend,
} from "recharts";
import { api } from "./apiClient";

export default function Analytics() {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");
  const [days, setDays] = useState(30);

  useEffect(() => {
    api(`/admin/analytics/?days=${days}`).then(setData).catch((e) => setError(e.message));
  }, [days]);

  if (error) return <p className="error">{error}</p>;
  if (!data) return <p className="hint">Loading…</p>;

  return (
    <div className="analytics">
      <div className="filters">
        <label>Range
          <select value={days} onChange={(e) => setDays(Number(e.target.value))}>
            <option value={7}>7 days</option>
            <option value={30}>30 days</option>
            <option value={90}>90 days</option>
          </select>
        </label>
      </div>

      <section className="panel">
        <h2>Sign-ins</h2>
        <ResponsiveContainer width="100%" height={260}>
          <LineChart data={mergeByDay(data.logins_daily, data.login_failures_daily)}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="day" />
            <YAxis allowDecimals={false} />
            <Tooltip />
            <Legend />
            <Line type="monotone" dataKey="ok" name="Successful" stroke="#1d4ed8" dot={false} />
            <Line type="monotone" dataKey="failed" name="Failed" stroke="#b42318" dot={false} />
          </LineChart>
        </ResponsiveContainer>
      </section>

      <section className="panel">
        <h2>Second step</h2>
        <ResponsiveContainer width="100%" height={240}>
          <BarChart data={mergeByDay(data.mfa_success_daily, data.mfa_failures_daily)}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="day" />
            <YAxis allowDecimals={false} />
            <Tooltip />
            <Legend />
            <Bar dataKey="ok" name="Completed" fill="#1d4ed8" />
            <Bar dataKey="failed" name="Failed" fill="#b42318" />
          </BarChart>
        </ResponsiveContainer>
      </section>

      <section className="panel">
        <h2>New registrations</h2>
        <ResponsiveContainer width="100%" height={220}>
          <BarChart data={data.registrations_daily}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="day" />
            <YAxis allowDecimals={false} />
            <Tooltip />
            <Bar dataKey="count" name="Registrations" fill="#027a48" />
          </BarChart>
        </ResponsiveContainer>
      </section>

      <section className="panel">
        <h2>Most active users</h2>
        <table>
          <thead>
            <tr><th>User</th><th>Sign-ins</th></tr>
          </thead>
          <tbody>
            {data.top_users_by_logins.length === 0 && (
              <tr><td colSpan={2} className="hint">No sign-in activity yet.</td></tr>
            )}
            {data.top_users_by_logins.map((u) => (
              <tr key={u.username}>
                <td>{u.username}</td>
                <td>{u.count}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </div>
  );
}

function mergeByDay(a = [], b = []) {
  const map = new Map();
  for (const r of a) map.set(r.day, { day: r.day, ok: r.count, failed: 0 });
  for (const r of b) {
    const row = map.get(r.day) || { day: r.day, ok: 0, failed: 0 };
    row.failed = r.count;
    map.set(r.day, row);
  }
  return Array.from(map.values()).sort((x, y) => x.day.localeCompare(y.day));
}