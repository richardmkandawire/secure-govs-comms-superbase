import { useCallback, useEffect, useRef, useState } from "react";
import { api } from "./apiClient";
import Messages, { Avatar, fullName } from "./Messages";
import Settings from "./Settings";
import NotificationBell from "../components/NotificationBell";
import { AuditLog, AllSessions, Departments, Registrations, Users } from "./AdminPanels";
import Analytics from "./Analytics";
import Security from "./Security";
import Permissions from "./Permissions";
import Files from "./Files";
import {
  AnalyticsIcon,
  BusinessIcon,
  ChatIcon,
  DescriptionIcon,
  DevicesIcon,
  GroupsIcon,
  HistoryIcon,
  HomeIcon,
  LockIcon,
  SecurityIcon,
  SettingsIcon,
  ViewListIcon,
} from "../components/Icons";
import {
  AdminDashboard,
  CitizenDashboard,
  DeptHeadDashboard,
  StaffDashboard,
} from "./Dashboards";

const ROLE_LABELS = { admin: "Administrator", dept_head: "Department head", staff: "Staff", citizen: "Citizen" };

const NAV_ICONS = {
  overview: HomeIcon,
  messages: ChatIcon,
  files: DescriptionIcon,
  registrations: ViewListIcon,
  users: GroupsIcon,
  permissions: LockIcon,
  departments: BusinessIcon,
  audit: HistoryIcon,
  analytics: AnalyticsIcon,
  security: SecurityIcon,
  sessions: DevicesIcon,
  settings: SettingsIcon,
};

export default function Home({ user, onLogout }) {
  const [me, setMe] = useState(user);
  const [theme, setTheme] = useState(() => localStorage.getItem("securecomms-theme") === "dark" ? "dark" : "light");
  const isAdmin = me.role === "admin";
  const isDeptHead = me.role === "dept_head";
  const isStaff = me.role === "staff";
  const isCitizen = me.role === "citizen";
  const canMessage = isAdmin || isDeptHead || isStaff;

  const [tab, setTab] = useState(user.role === "staff" ? "messages" : "overview");
  const [start, setStart] = useState(null);
  const [convs, setConvs] = useState(null);
  const [pending, setPending] = useState(0);
  const [menu, setMenu] = useState(false);

  const sidebarRef = useRef(null);
  const menuBtnRef = useRef(null);

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    localStorage.setItem("securecomms-theme", theme);
  }, [theme]);

  const handleProfileUpdate = useCallback((p) => {
    setMe((prev) => ({ ...prev, ...p }));
  }, []);

  const loadConvs = useCallback(
    () => canMessage && api("/messaging/conversations/").then(setConvs).catch(() => { }),
    [canMessage]
  );

  useEffect(() => {
    if (!canMessage) return undefined;
    loadConvs();
    const id = setInterval(loadConvs, 15000);
    return () => clearInterval(id);
  }, [canMessage, loadConvs]);

  useEffect(() => {
    if (!isAdmin) return undefined;
    const load = () => api("/admin/summary/").then((s) => setPending(s.pending_registrations)).catch(() => { });
    load();
    const id = setInterval(load, 30000);
    return () => clearInterval(id);
  }, [isAdmin, tab]);

  useEffect(() => {
    function handleClickOutside(event) {
      if (
        menu &&
        sidebarRef.current &&
        !sidebarRef.current.contains(event.target) &&
        menuBtnRef.current &&
        !menuBtnRef.current.contains(event.target)
      ) {
        setMenu(false);
      }
    }
    document.addEventListener("mousedown", handleClickOutside);
    return () => {
      document.removeEventListener("mousedown", handleClickOutside);
    };
  }, [menu]);

  const unread = (convs || []).filter((c) => c.unread).length;
  const nav = buildNav({ isAdmin, isDeptHead, isStaff, isCitizen, canMessage, unread, pending });
  const labels = Object.fromEntries(nav.flatMap((g) => g.items).map((i) => [i.id, i.label]));

  const go = (id) => { setStart(null); setTab(id); setMenu(false); };
  const openMessages = (initial) => {
    setStart(initial?.name === "list" ? null : initial);
    setTab("messages");
    setMenu(false);
  };

  const openMessageNotification = async (conversationId) => {
    const conversation = await api(`/messaging/conversations/${conversationId}/`);
    openMessages({ name: "thread", conversation });
  };

  const dashboardProps = { me, convs, unread, openMessages, go };

  return (
    <div className="app">
      <aside ref={sidebarRef} className={menu ? "sidebar open" : "sidebar"}>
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
          </div>
        </div>
        <nav>
          {nav.map((g) => (
            <div key={g.group} className="nav-group">
              <small>{g.group}</small>
              {g.items.map((i) => {
                const NavIcon = NAV_ICONS[i.id];
                return (
                  <button
                    key={i.id}
                    data-id={i.id}
                    className={tab === i.id ? "nav-item on" : "nav-item"}
                    onClick={() => go(i.id)}
                  >
                    <span className={`nav-icon${i.badge > 0 ? " has-badge" : ""}`}>
                      <NavIcon aria-hidden="true" focusable="false" />
                    </span>
                    <span className="nav-label">{i.label}</span>
                    {i.badge > 0 && <span className="badge">{i.badge}</span>}
                  </button>
                );
              })}
            </div>
          ))}
        </nav>
        <div className="side-user">
          <Avatar name={fullName(me)} src={me.profile_picture} />
          <div><strong>{fullName(me)}</strong><small>{ROLE_LABELS[me.role]}</small></div>
          <button className="signout" onClick={onLogout}>Sign out</button>
        </div>
      </aside>

      <div className="main">
        <header className="top">
          <button ref={menuBtnRef} className="menu-btn" onClick={() => setMenu(!menu)}>Menu</button>
          <h1>{labels[tab]}</h1>
          <button
            type="button"
            className="theme-toggle"
            onClick={() => setTheme((current) => current === "dark" ? "light" : "dark")}
            aria-label={`Switch to ${theme === "dark" ? "light" : "dark"} mode`}
            aria-pressed={theme === "dark"}
            title={`Switch to ${theme === "dark" ? "light" : "dark"} mode`}
          >
            <span aria-hidden="true">{theme === "dark" ? "☀" : "☾"}</span>
            <span className="theme-toggle-label">{theme === "dark" ? "Light mode" : "Dark mode"}</span>
          </button>
          <NotificationBell onOpenMessage={openMessageNotification} />
        </header>
        <div className={tab === "messages" ? "content flush" : "content"}>
          {tab === "overview" && isAdmin && <AdminDashboard {...dashboardProps} />}
          {tab === "overview" && isDeptHead && <DeptHeadDashboard {...dashboardProps} />}
          {tab === "overview" && isStaff && <StaffDashboard {...dashboardProps} />}
          {tab === "overview" && isCitizen && <CitizenDashboard {...dashboardProps} />}

          {tab === "registrations" && isAdmin && <section className="panel"><Registrations /></section>}
          {tab === "users" && isAdmin && <section className="panel"><Users me={me} /></section>}
          {tab === "departments" && isAdmin && <section className="panel"><Departments /></section>}
          {tab === "audit" && isAdmin && <section className="panel"><AuditLog /></section>}
          {tab === "analytics" && isAdmin && <section className="panel"><Analytics /></section>}
          {tab === "security" && isAdmin && <Security />}
          {tab === "permissions" && isAdmin && <Permissions />}
          {tab === "sessions" && isAdmin && <section className="panel"><AllSessions /></section>}

          {tab === "files" && <Files />}

          {tab === "messages" && canMessage && (
            <Messages
              key={`${start?.name || "list"}-${start?.conversation?.id || ""}`}
              user={me}
              initial={start}
              onChanged={setConvs}
            />
          )}

          {tab === "settings" && <Settings onUpdated={handleProfileUpdate} />}
        </div>
      </div>
    </div>
  );
}

function buildNav({ isAdmin, isDeptHead, isStaff, isCitizen, canMessage, unread, pending }) {
  const workspace = [];
  if (!isStaff) workspace.push({ id: "overview", label: isAdmin ? "Admin overview" : "Overview" });
  if (canMessage) workspace.push({ id: "messages", label: "Messages", badge: unread });
  workspace.push({ id: "files", label: "Secure files" });

  const admin = isAdmin
    ? [{
      group: "Administration", items: [
        { id: "registrations", label: "Registrations", badge: pending },
        { id: "users", label: "Users" },
        { id: "permissions", label: "Permissions" },
        { id: "departments", label: "Departments" },
        { id: "audit", label: "Audit log" },
        { id: "analytics", label: "Analytics" },
        { id: "security", label: "Security" },
        { id: "sessions", label: "Sessions" },
      ]
    }]
    : [];

  return [
    { group: "Workspace", items: workspace },
    ...admin,
    { group: "Account", items: [{ id: "settings", label: "Settings" }] },
  ];
}