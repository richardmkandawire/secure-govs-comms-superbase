import { useCallback, useEffect, useRef, useState } from "react";
import { api } from "../services/api";
import { NotificationsIcon } from "./Icons";

const LABELS = {
  message: "New message",
  approved: "Registration approved",
  rejected: "Registration rejected",
  mfa_reset: "Your second step was reset",
};

function describe(n) {
  if (n.kind === "message") {
    const from = n.payload?.from ? `${n.payload.from}: ` : "";
    const subject = n.payload?.subject ? `"${n.payload.subject}"` : "a conversation";
    return `${from}${subject}`;
  }
  if (n.kind === "approved") {
    return n.payload?.role ? `You are now ${n.payload.role}.` : "Your account was approved.";
  }
  if (n.kind === "rejected") return "Your registration was not approved.";
  if (n.kind === "mfa_reset") return "An administrator reset your second step. Set it up again.";
  return "";
}

export default function NotificationBell({ onOpenMessage }) {
  const [data, setData] = useState({ unread: 0, items: [] });
  const [open, setOpen] = useState(false);
  const [error, setError] = useState("");
  const bellRef = useRef(null);

  const load = useCallback(
    () => api("/notifications/").then((d) => { setData(d); setError(""); }).catch((e) => setError(e.message)),
    []
  );

  useEffect(() => {
    load();
    const id = setInterval(load, 60000);
    return () => clearInterval(id);
  }, [load]);

  useEffect(() => {
    function handleClickOutside(event) {
      if (bellRef.current && !bellRef.current.contains(event.target)) {
        setOpen(false);
      }
    }
    document.addEventListener("mousedown", handleClickOutside);
    return () => {
      document.removeEventListener("mousedown", handleClickOutside);
    };
  }, []);

  const markAllRead = async () => {
    try {
      await api("/notifications/read/", { method: "POST", body: {} });
      load();
    } catch (e) {
      setError(e.message);
    }
  };

  const openMessage = async (notification) => {
    try {
      await onOpenMessage(notification.payload.conversation_id);
      if (!notification.read_at) {
        await api("/notifications/read/", {
          method: "POST",
          body: { ids: [notification.id] },
        });
      }
      setOpen(false);
      load();
    } catch (e) {
      setError(e.message);
    }
  };

  return (
    <div className="bell" ref={bellRef}>
      <button
        type="button"
        className="icon-btn"
        aria-label={`Notifications (${data.unread} unread)`}
        onClick={() => { setOpen(!open); if (!open) load(); }}
      >
        <NotificationsIcon aria-hidden="true" />
        {data.unread > 0 && <span className="badge">{data.unread}</span>}
      </button>

      {open && (
        <div className="popover" role="dialog" aria-label="Notifications">
          <div className="popover-head">
            <strong>Notifications</strong>
            {data.unread > 0 && (
              <button type="button" className="ghost" onClick={markAllRead}>
                Mark all read
              </button>
            )}
          </div>
          {error && <p className="error" style={{ margin: "8px 14px" }}>{error}</p>}
          <ul className="notif-list">
            {data?.items?.length === 0 && <li className="hint" style={{ padding: "16px" }}>Nothing yet.</li>}
            {data?.items?.map((n) => (
              <li key={n.id} className={n.read_at ? "notif" : "notif unread"}>
                {n.kind === "message" && n.payload?.conversation_id ? (
                  <button type="button" className="notif-action" onClick={() => openMessage(n)}>
                    <strong>{LABELS[n.kind] || n.kind}</strong>
                    <small>{describe(n)}</small>
                    <small className="when">{new Date(n.created_at).toLocaleString()}</small>
                  </button>
                ) : (
                  <>
                    <strong>{LABELS[n.kind] || n.kind}</strong>
                    <small>{describe(n)}</small>
                    <small className="when">{new Date(n.created_at).toLocaleString()}</small>
                  </>
                )}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}