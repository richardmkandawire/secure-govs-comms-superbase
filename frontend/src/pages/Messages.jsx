import { useCallback, useEffect, useRef, useState } from "react";
import { api } from "./apiClient";
import {
  AttachFileIcon,
  SentimentSatisfiedIcon,
  LockIcon,
  EditIcon,
  DeleteIcon,
  StarIcon,
  StarBorderIcon,
  PushPinIcon,
  ChatIcon,
  ArrowDropDownIcon,
  ReplyIcon,
  ForwardIcon,
  DoneIcon,
  DoneAllIcon,
  CheckCircleIcon,
  CloseIcon,
  ArrowBackIcon,
  SendIcon,
  MicIcon,
  StopIcon,
  FiberManualRecordIcon,
  LockOpenIcon,
} from "../components/Icons";
import {
  buildEncryptedPayload,
  buildPassphrasePayload,
  ensureIdentity,
  hasStoredKey,
  isPassphrasePayload,
  isSupported,
  isUnlocked,
  PASSPHRASE_MIN_LENGTH,
  publicKeyId,
  readEncryptedPayload,
  readPassphrasePayload,
  unlockIdentity,
} from "../utils/e2e";

export const fullName = (u) => `${u.first_name} ${u.last_name}`.trim() || u.username;
export const when = (iso) => new Date(iso).toLocaleString([], { dateStyle: "medium", timeStyle: "short" });
const clock = (iso) => new Date(iso).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
const initials = (name) => name.split(/\s+/).map((w) => w[0]).slice(0, 2).join("").toUpperCase();
const conversationTime = (iso) => {
  const date = new Date(iso);
  const today = new Date();
  if (date.toDateString() === today.toDateString()) {
    return date.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
  }
  const daysAgo = (today.setHours(0, 0, 0, 0) - new Date(date).setHours(0, 0, 0, 0)) / 86400000;
  return daysAgo < 7
    ? date.toLocaleDateString([], { weekday: "short" })
    : date.toLocaleDateString([], { month: "short", day: "numeric" });
};

export const Avatar = ({ name, small, src }) => {
  const [imageFailed, setImageFailed] = useState(false);
  useEffect(() => setImageFailed(false), [src]);
  return (
    <span className={small ? "avatar sm" : "avatar"}>
      {src && !imageFailed
        ? <img src={src} alt="" onError={() => setImageFailed(true)} />
        : initials(name)}
    </span>
  );
};

function usePoll(load, ms) {
  useEffect(() => {
    load();
    const id = setInterval(load, ms);
    return () => clearInterval(id);
  }, [load, ms]);
}

function SearchBar({ onPick }) {
  const [q, setQ] = useState("");
  const [results, setResults] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    if (q.trim().length < 2) { setResults(null); setError(""); return undefined; }
    setBusy(true);
    const t = setTimeout(() => {
      api(`/messaging/search/?q=${encodeURIComponent(q.trim())}`)
        .then((r) => { setResults(r); setError(""); })
        .catch((e) => setError(e.message))
        .finally(() => setBusy(false));
    }, 300);
    return () => { clearTimeout(t); setBusy(false); };
  }, [q]);

  return (
    <div className="search-wrap">
      <input className="search" value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search messages…" />
      {busy && <p className="hint pad">Searching…</p>}
      {error && <p className="error">{error}</p>}
      {results && results.results.length === 0 && !busy && <p className="hint pad">No messages match.</p>}
      {results && results.results.length > 0 && (
        <ul className="search-results">
          {results.results.map((r) => (
            <li key={r.message_id}>
              <button className="search-hit" onClick={() => { onPick(r.conversation_id); setQ(""); }}>
                <strong>{r.conversation_subject}</strong>
                <small>{r.sender}: {r.body}</small>
                <small className="when">{new Date(r.created_at).toLocaleDateString()}</small>
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

function Attachment({ a }) {
  if (a.content_type?.startsWith("image/")) {
    return (
      <a href={a.url} target="_blank" rel="noreferrer" className="attachment image">
        <img src={a.url} alt={a.original_name} loading="lazy" />
      </a>
    );
  }
  return (
    <a href={a.url} download={a.original_name} className="attachment file">
      <AttachFileIcon fontSize="small" /> {a.original_name} <small>({Math.round(a.size / 1024)} KB)</small>
    </a>
  );
}

const REACTION_EMOJIS = ["👍", "❤️", "😂", "😮", "😢", "😡", "🎉", "🤔"];

function ReactionPicker({ onSelect, onClose }) {
  return (
    <div className="reaction-picker">
      {REACTION_EMOJIS.map((emoji) => (
        <button
          key={emoji}
          className="reaction-btn"
          onClick={() => onSelect(emoji)}
          title={emoji}
        >
          {emoji}
        </button>
      ))}
    </div>
  );
}

function Chat({ conversation, me, meId, onBack, onRead }) {
  const id = conversation.id;
  const [messages, setMessages] = useState([]);
  const [text, setText] = useState("");
  const [files, setFiles] = useState([]);
  const [error, setError] = useState("");
  const [sending, setSending] = useState(false);
  const [wsConnected, setWsConnected] = useState(false);
  const [typingUsers, setTypingUsers] = useState([]);
  const [reactionPickerMsg, setReactionPickerMsg] = useState(null);
  const [messageMenu, setMessageMenu] = useState(null);
  const [replyToMsg, setReplyToMsg] = useState(null);
  const [editingMsg, setEditingMsg] = useState(null);
  const [forwardMsg, setForwardMsg] = useState(null);
  const [allConversations, setAllConversations] = useState([]);
  const [isRecording, setIsRecording] = useState(false);
  const [recordingTime, setRecordingTime] = useState(0);
  const [audioBlob, setAudioBlob] = useState(null);
  const [quotedMessages, setQuotedMessages] = useState([]);
  const [secure, setSecure] = useState(false);
  const [secureMode, setSecureMode] = useState("phrase"); // "phrase" | "device"
  const [phrase, setPhrase] = useState("");
  const [phraseMessage, setPhraseMessage] = useState(null);
  const [phraseInput, setPhraseInput] = useState("");
  const [phraseError, setPhraseError] = useState("");
  const [phraseBusy, setPhraseBusy] = useState(false);
  const [secureMenu, setSecureMenu] = useState(false);
  const [myPublicKey, setMyPublicKey] = useState(() => localStorage.getItem("e2e_public_key"));
  const [decrypted, setDecrypted] = useState({});
  const [unlocked, setUnlocked] = useState(isUnlocked());
  const [classification, setClassification] = useState("PUBLIC");
  const [officialRecord, setOfficialRecord] = useState(false);
  const bottom = useRef(null);
  const messageMenuRef = useRef(null);
  const fileInput = useRef(null);
  const socketRef = useRef(null);
  const typingTimeoutRef = useRef(null);
  const mediaRecorderRef = useRef(null);
  const recordingIntervalRef = useRef(null);
  const attemptedRef = useRef(new Set());
  const rememberedPhraseRef = useRef("");

  useEffect(() => {
    if (messageMenu === null) return undefined;
    function closeMenu(event) {
      if (!messageMenuRef.current?.contains(event.target)) {
        setMessageMenu(null);
      }
    }
    function closeOnEscape(event) {
      if (event.key === "Escape") setMessageMenu(null);
    }
    document.addEventListener("mousedown", closeMenu);
    document.addEventListener("keydown", closeOnEscape);
    return () => {
      document.removeEventListener("mousedown", closeMenu);
      document.removeEventListener("keydown", closeOnEscape);
    };
  }, [messageMenu]);

  useEffect(() => {
    const storedPub = localStorage.getItem("e2e_public_key");
    if (storedPub && !myPublicKey) setMyPublicKey(storedPub);
    if (isUnlocked()) {
      setUnlocked(true);
      attemptedRef.current.clear();
    }
  }, [myPublicKey]);

  const load = useCallback(
    () => api(`/messaging/conversations/${id}/messages/`).then((msgs) => {
      setMessages(msgs);
      if (socketRef.current?.readyState === WebSocket.OPEN) {
        socketRef.current.send(JSON.stringify({ type: "mark_read" }));
      }
    }).catch((e) => setError(e.message)),
    [id]
  );

  const loadConversations = useCallback(
    () => api("/messaging/conversations/").then(setAllConversations).catch(() => { }),
    []
  );

  useEffect(() => {
    const proto = window.location.protocol === "https:" ? "wss" : "ws";
    const url = `${proto}://${window.location.host}/ws/messaging/conversations/${id}/`;
    let closed = false;
    let retryTimer = null;

    function connect() {
      if (closed) return;
      const ws = new WebSocket(url);
      socketRef.current = ws;

      ws.onopen = () => {
        setWsConnected(true);
        ws._ping = setInterval(() => {
          if (ws.readyState === WebSocket.OPEN) ws.send(JSON.stringify({ type: "ping" }));
        }, 25000);
      };

      ws.onmessage = (ev) => {
        try {
          const data = JSON.parse(ev.data);
          if (data.type === "message" && data.message) {
            setMessages((prev) => (
              prev.some((m) => m.id === data.message.id) ? prev : [...prev, data.message]
            ));
            if (ws.readyState === WebSocket.OPEN) {
              ws.send(JSON.stringify({ type: "mark_read" }));
            }
          } else if (data.type === "typing") {
            setTypingUsers((prev) => {
              if (data.is_typing) return [...new Set([...prev, data.username])];
              return prev.filter((u) => u !== data.username);
            });
          } else if (data.type === "read_receipt") {
            setMessages((prev) => prev.map(m => {
              const currentReads = m.read_by || [];
              if (m.sender === me && !currentReads.includes(data.username)) {
                return { ...m, read_by: [...currentReads, data.username] };
              }
              return m;
            }));
          } else if (data.type === "reaction") {
            setMessages((prev) => prev.map(m => {
              if (m.id === data.message_id) {
                const grouped = {};
                data.reaction.forEach(r => {
                  if (!grouped[r.emoji]) {
                    grouped[r.emoji] = { emoji: r.emoji, count: 0, users: [] };
                  }
                  grouped[r.emoji].count += 1;
                  grouped[r.emoji].users.push(r.user);
                });
                return { ...m, reactions: Object.values(grouped) };
              }
              return m;
            }));
          } else if (data.type === "message_edited") {
            setMessages((prev) => prev.map(m => {
              if (m.id === data.message_id) {
                return { ...m, ...data.message };
              }
              return m;
            }));
          } else if (data.type === "message_deleted") {
            setMessages((prev) => prev.filter(m => m.id !== data.message_id));
          } else if (data.type === "message_pinned") {
            setMessages((prev) => prev.map(m => {
              if (m.id === data.message_id) {
                return { ...m, pinned: data.pinned };
              }
              return m;
            }));
          }
        } catch { /* ignore */ }
      };

      ws.onclose = () => {
        setWsConnected(false);
        if (ws._ping) clearInterval(ws._ping);
        if (!closed) retryTimer = setTimeout(connect, 3000);
      };
      ws.onerror = () => { /* onclose fires next */ };
    }

    connect();
    return () => {
      closed = true;
      if (retryTimer) clearTimeout(retryTimer);
      if (socketRef.current?._ping) clearInterval(socketRef.current._ping);
      socketRef.current?.close();
    };
  }, [id, me]);

  useEffect(() => {
    load();
    loadConversations();
    if (wsConnected) return undefined;
    const interval = setInterval(load, 8000);
    return () => clearInterval(interval);
  }, [wsConnected, load, loadConversations]);

  useEffect(() => {
    bottom.current?.scrollIntoView({ block: "end" });
  }, [messages.length, typingUsers.length]);

  useEffect(() => {
    if (messages.length > 0) onRead();
  }, [messages.length, onRead]);

  const hasEncrypted = messages.some((m) => m.is_encrypted && !isPassphrasePayload(m.encrypted_payload));

  useEffect(() => {
    if (!unlocked) return undefined;
    let cancelled = false;
    (async () => {
      const found = {};
      for (const m of messages) {
        if (!m.is_encrypted || !m.encrypted_payload) continue;
        if (isPassphrasePayload(m.encrypted_payload)) {
          // If a passphrase was previously remembered for this session, try it
          if (rememberedPhraseRef.current && decrypted[m.id] === undefined) {
            const plain = await readPassphrasePayload(m.encrypted_payload, rememberedPhraseRef.current);
            if (plain != null) found[m.id] = plain;
          }
          continue;
        }
        if (decrypted[m.id] !== undefined || attemptedRef.current.has(m.id)) continue;
        attemptedRef.current.add(m.id);
        const plain = await readEncryptedPayload(m.encrypted_payload, meId);
        if (plain != null) {
          found[m.id] = plain;
        } else {
          // Don't permanently block retry if unlocking happened right during fetch
          attemptedRef.current.delete(m.id);
        }
      }
      if (!cancelled && Object.keys(found).length) {
        setDecrypted((prev) => ({ ...prev, ...found }));
      }
    })();
    return () => { cancelled = true; };
  }, [messages, unlocked, decrypted, meId]);

  function toggleSecure() {
    if (secure) { setSecure(false); return; }
    setSecureMenu(true);
  }

  function enablePassphrase() {
    setSecureMenu(false);
    setSecureMode("phrase");
    setSecure(true);
    setError("");
  }

  async function enableDeviceKeys() {
    setSecureMenu(false);
    if (!isSupported()) { setError("This browser does not support end-to-end encryption."); return; }
    try {
      const publicKey = await ensureIdentity();
      if (!publicKey) return;
      attemptedRef.current.clear();
      setMyPublicKey(publicKey);
      setUnlocked(true);
      setSecureMode("device");
      setSecure(true);
      setError("");
    } catch (e) {
      setError(e.message || "Could not set up secure messaging. Please try again.");
    }
  }

  function unlockWithPhrase(message) {
    setPhraseMessage(message);
    setPhraseInput("");
    setPhraseError("");
  }

  async function submitPhrase(event) {
    event.preventDefault();
    if (!phraseMessage || !phraseInput || phraseBusy) return;

    setPhraseBusy(true);
    setPhraseError("");
    try {
      const plain = await readPassphrasePayload(phraseMessage.encrypted_payload, phraseInput);
      if (plain == null) {
        setPhraseError("That phrase did not decrypt this message.");
        return;
      }
      rememberedPhraseRef.current = phraseInput;
      const batch = { [phraseMessage.id]: plain };
      for (const other of messages) {
        if (other.id !== phraseMessage.id && other.is_encrypted && isPassphrasePayload(other.encrypted_payload)) {
          const otherPlain = await readPassphrasePayload(other.encrypted_payload, phraseInput);
          if (otherPlain != null) batch[other.id] = otherPlain;
        }
      }
      setDecrypted((prev) => ({ ...prev, ...batch }));
      setPhraseMessage(null);
      setPhraseInput("");
      setPhraseError("");
    } catch (e) {
      setPhraseError(e.message || "Could not decrypt this message. Please try again.");
    } finally {
      setPhraseBusy(false);
    }
  }

  async function unlockMessages() {
    const ready = hasStoredKey() ? await unlockIdentity() : await ensureIdentity();
    if (ready) {
      attemptedRef.current.clear();
      setUnlocked(true);
      setMyPublicKey(localStorage.getItem("e2e_public_key") || ready);
    }
  }

  const handleTextChange = (e) => {
    setText(e.target.value);
    if (wsConnected && socketRef.current?.readyState === WebSocket.OPEN) {
      socketRef.current.send(JSON.stringify({ type: "typing", is_typing: true }));
      clearTimeout(typingTimeoutRef.current);
      typingTimeoutRef.current = setTimeout(() => {
        if (socketRef.current?.readyState === WebSocket.OPEN) {
          socketRef.current.send(JSON.stringify({ type: "typing", is_typing: false }));
        }
      }, 2000);
    }
  };

  async function send() {
    if ((!text.trim() && files.length === 0 && quotedMessages.length === 0) || sending) return;
    setSending(true);
    setError("");
    try {
      let body = text.trim();
      if (classification !== "PUBLIC" && (!secure || files.length > 0)) {
        setError("Restricted and confidential messages must be encrypted and cannot include unencrypted attachments.");
        return;
      }
      if (officialRecord && (!secure || !body || files.length > 0)) {
        setError("Official records must be an encrypted message with no unencrypted attachments.");
        return;
      }
      if (quotedMessages.length > 0) {
        const quotes = quotedMessages.map(q => `> ${q.sender}: ${q.body}`).join("\n");
        body = `${quotes}\n\n${body}`;
      }

      const form = new FormData();
      if (secure && secureMode === "phrase") {
        if (phrase.length < PASSPHRASE_MIN_LENGTH) {
          setError(`Choose a shared phrase of at least ${PASSPHRASE_MIN_LENGTH} characters.`);
          return;
        }
        rememberedPhraseRef.current = phrase;
        form.append("encrypted_payload", await buildPassphrasePayload(body, phrase));
        form.append("is_encrypted", "true");
        form.append("encryption_key_id", "passphrase-v1");
      } else if (secure) {
        const participantIds = (conversation.participants || []).map((p) => p.id);
        const payload = await buildEncryptedPayload(body, participantIds, meId);
        if (!payload) {
          setError("Secure mode needs a registered public key for every participant.");
          return;
        }
        form.append("encrypted_payload", payload);
        form.append("is_encrypted", "true");
        form.append("encryption_key_id", publicKeyId() || "aes-rsa-v1");
      } else if (body) {
        form.append("body", body);
      }
      form.append("classification", classification);
      if (officialRecord) form.append("is_official_record", "true");
      files.forEach((f) => form.append("attachments", f));
      if (replyToMsg) form.append("reply_to_id", replyToMsg.id);
      const res = await api(`/messaging/conversations/${id}/messages/`, {
        method: "POST",
        body: form,
        isForm: true,
      });
      if (res?.id && secure && body) {
        setDecrypted((prev) => ({ ...prev, [res.id]: body }));
      }
      setText("");
      setFiles([]);
      setReplyToMsg(null);
      setQuotedMessages([]);
      setOfficialRecord(false);
      if (fileInput.current) fileInput.current.value = "";
      if (!wsConnected) await load();
    } catch (e) {
      setError(e.message);
    } finally {
      setSending(false);
    }
  }

  async function addReaction(messageId, emoji) {
    try {
      await api(`/messaging/messages/${messageId}/react/`, {
        method: "POST",
        body: { emoji },
      });
      setReactionPickerMsg(null);
    } catch (e) {
      setError(e.message);
    }
  }

  async function editMessage(messageId, newBody) {
    try {
      const updated = await api(`/messaging/messages/${messageId}/edit/`, {
        method: "PATCH",
        body: { body: newBody },
      });
      setMessages((prev) => prev.map(m => m.id === messageId ? { ...m, ...updated } : m));
      setEditingMsg(null);
    } catch (e) {
      setError(e.message);
    }
  }

  async function deleteMessage(messageId) {
    if (!confirm("Are you sure you want to delete this message?")) return;
    try {
      await api(`/messaging/messages/${messageId}/delete/`, {
        method: "DELETE",
      });
      setMessages((prev) => prev.filter(m => m.id !== messageId));
    } catch (e) {
      setError(e.message);
    }
  }

  function startEdit(message) {
    setEditingMsg(message);
    setText(message.body);
    setReplyToMsg(null);
  }

  function toggleQuote(message) {
    if (quotedMessages.some(m => m.id === message.id)) {
      setQuotedMessages(quotedMessages.filter(m => m.id !== message.id));
    } else {
      if (quotedMessages.length >= 3) {
        setError("You can quote up to 3 messages at once.");
        return;
      }
      setQuotedMessages([...quotedMessages, message]);
    }
  }

  function cancelEdit() {
    setEditingMsg(null);
    setText("");
  }

  async function forwardMessage(messageId, targetConvId) {
    try {
      await api(`/messaging/messages/${messageId}/forward/`, {
        method: "POST",
        body: { target_conversation_id: targetConvId },
      });
      setForwardMsg(null);
      setError("");
    } catch (e) {
      setError(e.message);
    }
  }

  async function toggleStar(messageId) {
    try {
      await api(`/messaging/messages/${messageId}/star/`, {
        method: "POST",
      });
      setMessages((prev) => prev.map(m => {
        if (m.id === messageId) {
          return { ...m, is_starred: !m.is_starred };
        }
        return m;
      }));
    } catch (e) {
      setError(e.message);
    }
  }

  async function togglePin(messageId) {
    try {
      await api(`/messaging/messages/${messageId}/pin/`, {
        method: "POST",
      });
    } catch (e) {
      setError(e.message);
    }
  }

  async function startRecording() {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const chunks = [];
      mediaRecorderRef.current = new MediaRecorder(stream);

      mediaRecorderRef.current.ondataavailable = (e) => {
        if (e.data.size > 0) chunks.push(e.data);
      };

      mediaRecorderRef.current.onstop = () => {
        const blob = new Blob(chunks, { type: "audio/webm" });
        setAudioBlob(blob);
        stream.getTracks().forEach((track) => track.stop());
      };

      mediaRecorderRef.current.start();
      setIsRecording(true);
      setRecordingTime(0);

      recordingIntervalRef.current = setInterval(() => {
        setRecordingTime((prev) => prev + 1);
      }, 1000);
    } catch (e) {
      setError("Could not access microphone. Please allow microphone access.");
    }
  }

  function stopRecording() {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      setIsRecording(false);
      if (recordingIntervalRef.current) {
        clearInterval(recordingIntervalRef.current);
      }
    }
  }

  function cancelRecording() {
    stopRecording();
    setAudioBlob(null);
    setRecordingTime(0);
  }

  async function sendAudio() {
    if (!audioBlob || sending) return;
    setSending(true);
    setError("");
    try {
      const form = new FormData();
      const audioFile = new File([audioBlob], "voice-note.webm", { type: "audio/webm" });
      form.append("attachments", audioFile);
      if (replyToMsg) form.append("reply_to_id", replyToMsg.id);
      await api(`/messaging/conversations/${id}/messages/`, {
        method: "POST",
        body: form,
        isForm: true,
      });
      setAudioBlob(null);
      setReplyToMsg(null);
      if (!wsConnected) await load();
    } catch (e) {
      setError(e.message);
    } finally {
      setSending(false);
    }
  }

  return (
    <>
      <header className="chat-head">
        <button className="back" onClick={onBack}><ArrowBackIcon fontSize="small" /></button>
        {(() => {
          const others = conversation.participants?.filter((p) => p.username !== me) || [];
          const name = others.map(fullName).join(", ") || "You";
          const avatarName = others[0] ? fullName(others[0]) : name;
          return (
            <div className="chat-head-identity">
              <Avatar name={avatarName} src={others[0]?.profile_picture} small />
              <div>
                <strong>{name} <span className={wsConnected ? "ws-dot" : "ws-dot off"} /></strong>
                {others.length > 1 && <div className="hint">{others.map(fullName).join(", ")}</div>}
              </div>
            </div>
          );
        })()}
      </header>

      <div className="chat-body">
        {messages.length === 0 && (
          <div className="chat-empty-thread">
            <strong>Start the conversation</strong>
            <span>Send a message to get things going.</span>
          </div>
        )}
        {messages.map((m) => (
          <div
            key={m.id}
            className={m.sender === me ? "msg mine" : "msg"}
            ref={messageMenu === m.id ? messageMenuRef : null}
          >
            {m.sender !== me && <small className="who">{m.sender}</small>}
            <div className="message-hover-actions">
              <button
                type="button"
                className="message-hover-btn"
                onClick={() => {
                  setMessageMenu(null);
                  setReactionPickerMsg(reactionPickerMsg === m.id ? null : m.id);
                }}
                aria-label="Add reaction"
                title="Add reaction"
              >
                <SentimentSatisfiedIcon fontSize="small" />
              </button>
              <button
                type="button"
                className="message-hover-btn"
                onClick={() => {
                  setReactionPickerMsg(null);
                  setMessageMenu(messageMenu === m.id ? null : m.id);
                }}
                aria-label="More message actions"
                title="More actions"
                aria-expanded={messageMenu === m.id}
              >
                <ArrowDropDownIcon fontSize="small" />
              </button>
              {messageMenu === m.id && (
                <div className="message-action-menu" role="menu">
                  <button type="button" role="menuitem" onClick={() => {
                    setReplyToMsg(m);
                    setMessageMenu(null);
                  }}>
                    <ReplyIcon fontSize="small" /> Reply
                  </button>
                  {m.sender === me && !m.is_encrypted && (
                    <button type="button" role="menuitem" onClick={() => {
                      startEdit(m);
                      setMessageMenu(null);
                    }}>
                      <EditIcon fontSize="small" /> Edit
                    </button>
                  )}
                  <button type="button" role="menuitem" onClick={() => {
                    setForwardMsg(m);
                    setMessageMenu(null);
                  }}>
                    <ForwardIcon fontSize="small" /> Forward
                  </button>
                  <button type="button" role="menuitem" onClick={() => {
                    toggleStar(m.id);
                    setMessageMenu(null);
                  }}>
                    {m.is_starred ? <StarIcon fontSize="small" /> : <StarBorderIcon fontSize="small" />}
                    {m.is_starred ? "Unstar" : "Star"}
                  </button>
                  <button type="button" role="menuitem" onClick={() => {
                    togglePin(m.id);
                    setMessageMenu(null);
                  }}>
                    <PushPinIcon fontSize="small" /> {m.pinned ? "Unpin" : "Pin"}
                  </button>
                  <button type="button" role="menuitem" onClick={() => {
                    toggleQuote(m);
                    setMessageMenu(null);
                  }}>
                    <ChatIcon fontSize="small" />
                    {quotedMessages.some((q) => q.id === m.id) ? "Remove quote" : "Quote"}
                  </button>
                  {m.sender === me && (
                    <button type="button" role="menuitem" className="danger" onClick={() => {
                      deleteMessage(m.id);
                      setMessageMenu(null);
                    }}>
                      <DeleteIcon fontSize="small" /> Delete
                    </button>
                  )}
                </div>
              )}
            </div>
            <div className="bubble">
              {(m.classification !== "PUBLIC" || m.is_official_record) && (
                <small className="hint">
                  {m.classification}
                  {m.is_official_record ? " · Official record" : ""}
                </small>
              )}
              {m.reply_to && (
                <div className="reply-preview">
                  <small><ReplyIcon fontSize="inherit" /> Replying to {m.reply_to.sender}:</small>
                  <p className="reply-text">{m.reply_to.body}</p>
                </div>
              )}
              {m.body && <p>{m.body}</p>}
              {m.is_encrypted && (
                <p className="encrypted-body">
                  {decrypted[m.id] !== undefined ? (
                    decrypted[m.id]
                  ) : isPassphrasePayload(m.encrypted_payload) ? (
                    <button type="button" className="link" onClick={() => unlockWithPhrase(m)}>
                      <LockIcon fontSize="small" /> Encrypted with a shared phrase — click to enter it
                    </button>
                  ) : (
                    <span className="hint">{unlocked ? "Unable to decrypt this message." : "Encrypted — unlock to read."}</span>
                  )}
                </p>
              )}
              {m.attachments?.length > 0 && (
                <div className="attachments">
                  {m.attachments.map((a) => <Attachment key={a.id} a={a} />)}
                </div>
              )}
              {m.reactions?.length > 0 && (
                <div className="reactions">
                  {m.reactions.map((r, idx) => (
                    <button
                      key={idx}
                      className="reaction-chip"
                      onClick={() => addReaction(m.id, r.emoji)}
                      title={r.users.join(", ")}
                    >
                      {r.emoji} {r.count}
                    </button>
                  ))}
                </div>
              )}
            </div>
            <div className="msg-meta">
              <small className="time">{clock(m.created_at)}</small>
              {m.edited && <small className="edited-badge">(edited)</small>}
              {isSupported() && (
                <span
                  className={m.is_encrypted ? "encryption-indicator on" : "encryption-indicator"}
                  title={m.is_encrypted ? "End-to-end encrypted" : "Not encrypted"}
                >
                  {m.is_encrypted ? <LockIcon fontSize="small" /> : <LockOpenIcon fontSize="small" />}
                </span>
              )}
              {m.sender === me && (
                <small className={(m.read_by?.length || 0) > 0 ? "read-receipt read" : "read-receipt"}>
                  {(m.read_by?.length || 0) > 0 ? <DoneAllIcon fontSize="small" /> : <DoneIcon fontSize="small" />}
                </small>
              )}
            </div>
            {reactionPickerMsg === m.id && (
              <ReactionPicker
                onSelect={(emoji) => addReaction(m.id, emoji)}
                onClose={() => setReactionPickerMsg(null)}
              />
            )}
          </div>
        ))}

        {typingUsers.length > 0 && (
          <div className="typing-indicator">
            <span className="dot-pulse" />
            {typingUsers.join(", ")} {typingUsers.length === 1 ? "is" : "are"} typing...
          </div>
        )}
        <div ref={bottom} />
      </div>

      {error && <p className="error">{error}</p>}
      {hasEncrypted && !unlocked && (
        <div className="edit-bar">
          <span><LockIcon fontSize="small" /> This conversation contains encrypted messages.</span>
          <button type="button" className="small" onClick={unlockMessages}>Unlock</button>
        </div>
      )}
      {editingMsg && (
        <div className="edit-bar">
          <span><EditIcon fontSize="small" /> Editing message:</span>
          <button type="button" className="close-reply" onClick={cancelEdit}><CloseIcon fontSize="small" /></button>
        </div>
      )}
      {quotedMessages.length > 0 && (
        <div className="quote-bar">
          <span><ChatIcon fontSize="small" /> Quoting {quotedMessages.length} message{quotedMessages.length > 1 ? "s" : ""}:</span>
          <button type="button" className="close-reply" onClick={() => setQuotedMessages([])}><CloseIcon fontSize="small" /></button>
        </div>
      )}
      {replyToMsg && (
        <div className="reply-bar">
          <span><ReplyIcon fontSize="small" /> Replying to {replyToMsg.sender}:</span>
          <p>{replyToMsg.body}</p>
          <button type="button" className="close-reply" onClick={() => setReplyToMsg(null)}><CloseIcon fontSize="small" /></button>
        </div>
      )}
      {secure && secureMode === "phrase" && (
        <div className="secure-bar">
          <span><LockIcon fontSize="small" /> Shared phrase</span>
          <input
            type="password"
            value={phrase}
            onChange={(e) => setPhrase(e.target.value)}
            placeholder={`At least ${PASSPHRASE_MIN_LENGTH} characters — give it to the other person separately`}
            autoComplete="new-password"
          />
          {files.length > 0 && (
            <small className="hint">Attachments are sent unencrypted; only the message text is protected.</small>
          )}
        </div>
      )}

      <div className="secure-bar">
        <label>Classification
          <select value={classification} onChange={(e) => setClassification(e.target.value)}>
            <option value="PUBLIC">Public</option>
            <option value="RESTRICTED">Restricted</option>
            <option value="CONFIDENTIAL">Confidential</option>
          </select>
        </label>
        <label className="row">
          <input
            type="checkbox"
            checked={officialRecord}
            onChange={(e) => setOfficialRecord(e.target.checked)}
          />
          <span>Archive as official record</span>
        </label>
        {(classification !== "PUBLIC" || officialRecord) && (
          <small className="hint">Use end-to-end encryption. Attachments are not included in the archive.</small>
        )}
      </div>

      {files.length > 0 && (
        <div className="chips">
          {files.map((f, i) => (
            <button type="button" key={`${f.name}-${i}`} className="chip" onClick={() => setFiles(files.filter((_, j) => j !== i))}>
              {f.name} <CloseIcon fontSize="inherit" />
            </button>
          ))}
        </div>
      )}

      <div className="composer">
        <input ref={fileInput} type="file" multiple hidden onChange={(e) => setFiles(Array.from(e.target.files).slice(0, 3))} />
        <button type="button" className="attach" onClick={() => fileInput.current?.click()} title="Attach files"><AttachFileIcon fontSize="small" /></button>
        {isSupported() && (
          <button
            type="button"
            className={secure ? "attach secure on" : "attach secure"}
            onClick={toggleSecure}
            title={!secure
              ? "Turn on end-to-end encryption"
              : secureMode === "phrase"
                ? "Secure mode on — messages use your shared phrase"
                : "Secure mode on — messages use each participant's device key"}
          >
            {secure ? <LockIcon fontSize="small" /> : <LockOpenIcon fontSize="small" />}
          </button>
        )}
        {isRecording ? (
          <div className="recording-controls">
            <span className="recording-indicator"><FiberManualRecordIcon fontSize="small" /> {Math.floor(recordingTime / 60)}:{(recordingTime % 60).toString().padStart(2, "0")}</span>
            <button type="button" className="stop-record" onClick={stopRecording} title="Stop recording"><StopIcon fontSize="small" /></button>
            <button type="button" className="cancel-record" onClick={cancelRecording} title="Cancel"><CloseIcon fontSize="small" /></button>
          </div>
        ) : audioBlob ? (
          <div className="audio-preview">
            <span><MicIcon fontSize="small" /> Voice note ready</span>
            <button type="button" className="send-audio" onClick={sendAudio} disabled={sending}>Send</button>
            <button type="button" className="cancel-audio" onClick={() => setAudioBlob(null)}><CloseIcon fontSize="small" /></button>
          </div>
        ) : (
          <>
            <button type="button" className="record-btn" onClick={startRecording} title="Record voice note"><MicIcon fontSize="small" /></button>
            <textarea
              rows={2}
              value={text}
              maxLength={10000}
              placeholder={editingMsg ? "Edit your message..." : "Write a message (Enter to send, Shift+Enter for a new line)"}
              onChange={handleTextChange}
              onKeyDown={(e) => {
                if (e.key === "Enter" && !e.shiftKey) {
                  e.preventDefault();
                  if (editingMsg) {
                    editMessage(editingMsg.id, text);
                  } else {
                    send();
                  }
                }
              }}
            />
          </>
        )}
        {!isRecording && !audioBlob && (
          <button
            className="send"
            type="button"
            aria-label={editingMsg ? "Update message" : "Send message"}
            title={editingMsg ? "Update message" : "Send message"}
            onClick={() => editingMsg ? editMessage(editingMsg.id, text) : send()}
            disabled={sending || (!text.trim() && files.length === 0)}
          >
            {sending ? "..." : editingMsg ? <CheckCircleIcon fontSize="small" /> : <SendIcon fontSize="small" />}
          </button>
        )}
      </div>

      {forwardMsg && (
        <div className="modal-backdrop" onClick={(e) => { if (e.target === e.currentTarget) setForwardMsg(null); }}>
          <div className="modal">
            <header className="modal-head">
              <h2>Forward Message</h2>
              <button type="button" className="ghost" onClick={() => setForwardMsg(null)}><CloseIcon fontSize="small" /></button>
            </header>
            <div className="modal-body">
              <p className="hint">Select a conversation to forward this message to:</p>
              <div className="forward-preview">
                <strong>From:</strong> {forwardMsg.sender}
                <p>{forwardMsg.body}</p>
              </div>
              <ul className="conversation-list">
                {allConversations.filter(c => c.id !== id).map((c) => (
                  <li key={c.id}>
                    <button
                      className="conv-item"
                      onClick={() => forwardMessage(forwardMsg.id, c.id)}
                    >
                      <strong>{c.subject}</strong>
                      <small>{c.participants?.map(fullName).join(", ")}</small>
                    </button>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </div>
      )}

      {phraseMessage && (
        <div
          className="modal-backdrop"
          onClick={(e) => {
            if (e.target === e.currentTarget && !phraseBusy) {
              setPhraseMessage(null);
              setPhraseInput("");
              setPhraseError("");
            }
          }}
        >
          <div className="modal" role="dialog" aria-modal="true" aria-labelledby="shared-phrase-title">
            <header className="modal-head">
              <h2 id="shared-phrase-title">Decrypt message</h2>
              <button
                type="button"
                className="ghost"
                onClick={() => {
                  setPhraseMessage(null);
                  setPhraseInput("");
                  setPhraseError("");
                }}
                disabled={phraseBusy}
                aria-label="Close"
              >
                <CloseIcon fontSize="small" />
              </button>
            </header>
            <form className="shared-phrase-form" onSubmit={submitPhrase}>
              <label htmlFor="shared-message-phrase">Enter the shared phrase for this message</label>
              <input
                id="shared-message-phrase"
                type="password"
                value={phraseInput}
                onChange={(e) => setPhraseInput(e.target.value)}
                autoComplete="off"
                autoFocus
                disabled={phraseBusy}
              />
              {phraseError && <p className="error" role="alert">{phraseError}</p>}
              <div className="shared-phrase-actions">
                <button
                  type="button"
                  className="secondary"
                  onClick={() => {
                    setPhraseMessage(null);
                    setPhraseInput("");
                    setPhraseError("");
                  }}
                  disabled={phraseBusy}
                >
                  Cancel
                </button>
                <button type="submit" disabled={!phraseInput || phraseBusy}>
                  {phraseBusy ? "Decrypting…" : "Decrypt"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {secureMenu && (
        <div className="modal-backdrop" onClick={(e) => { if (e.target === e.currentTarget) setSecureMenu(false); }}>
          <div className="modal">
            <header className="modal-head">
              <h2>Secure this conversation</h2>
              <button type="button" className="ghost" onClick={() => setSecureMenu(false)}><CloseIcon fontSize="small" /></button>
            </header>
            <div className="modal-body">
              <button type="button" onClick={enablePassphrase}>
                <LockIcon fontSize="small" /> Shared passphrase
              </button>
              <p className="hint">
                You and the other person type the same phrase, which you share outside this app.
                No setup needed on their side.
              </p>
              <button type="button" className="secondary" onClick={enableDeviceKeys} disabled={!isSupported()}>
                <LockIcon fontSize="small" /> Device keys
              </button>
              <p className="hint">
                Encrypts to each participant's registered key. Everyone must have set up secure
                messaging first, and each person unlocks with their own device phrase — never a
                phrase you give them.
              </p>
            </div>
          </div>
        </div>
      )}
    </>
  );
}

function NewMessageModal({ onCreated, onClose }) {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState([]);
  const [chosen, setChosen] = useState([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    const t = setTimeout(() => {
      api(`/auth/users/?q=${encodeURIComponent(query)}`)
        .then((data) => setResults(data))
        .catch(() => setResults([]));
    }, 250);
    return () => clearTimeout(t);
  }, [query]);

  const toggle = (u) => {
    setChosen((current) =>
      current.some((x) => x.id === u.id)
        ? current.filter((x) => x.id !== u.id)
        : [...current, u]
    );
  };

  async function startChat() {
    if (chosen.length === 0) return;
    setBusy(true);
    setError("");

    try {
      const defaultSubject = chosen.length === 1
        ? `Chat with ${fullName(chosen[0])}`
        : `Group Chat (${chosen.length})`;

      const conv = await api("/messaging/conversations/", {
        method: "POST",
        body: {
          subject: defaultSubject,
          participant_ids: chosen.map((u) => u.id)
        }
      });
      onCreated(conv);
    } catch (err) {
      setError(err.message);
      setBusy(false);
    }
  }

  return (
    <div className="modal-backdrop" onClick={(e) => { if (e.target === e.currentTarget) onClose(); }}>
      <div className="modal snapchat-compose">
        <header className="modal-head">
          <button type="button" className="ghost" onClick={onClose}>Cancel</button>
          <h2>New Chat</h2>
          <button type="button" className="send-arrow" onClick={startChat} disabled={busy || chosen.length === 0} title="Start chat">
            {busy ? "..." : <SendIcon fontSize="small" />}
          </button>
        </header>

        <div className="modal-body no-pad">
          <div className="compose-search">
            <input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Search friends" autoFocus />
          </div>

          {chosen.length > 0 && (
            <div className="compose-chips">
              {chosen.map((u) => (
                <button type="button" key={u.id} className="chip" onClick={() => toggle(u)}>
                  {fullName(u)} <CloseIcon fontSize="inherit" />
                </button>
              ))}
            </div>
          )}

          <ul className="friend-grid">
            {results.map((u) => {
              const isSelected = chosen.some((c) => c.id === u.id);
              return (
                <li key={u.id}>
                  <button type="button" className={`friend-item ${isSelected ? "selected" : ""}`} onClick={() => toggle(u)}>
                    <Avatar name={fullName(u)} src={u.profile_picture} />
                    <span>{fullName(u)}</span>
                  </button>
                </li>
              );
            })}
          </ul>

          {error && <p className="error" style={{ padding: "0 20px" }}>{error}</p>}
        </div>
      </div>
    </div>
  );
}

function OfficialRecordArchive() {
  const [archive, setArchive] = useState(null);
  const [error, setError] = useState("");

  const load = useCallback(() => {
    api("/messaging/records/")
      .then(setArchive)
      .catch((e) => setError(e.message));
  }, []);

  useEffect(() => { load(); }, [load]);

  return (
    <div className="settings">
      <section className="panel">
        <h2>Official records archive</h2>
        <p className="hint">The archive stores encrypted message snapshots and a tamper-evident hash chain. It does not expose plaintext to the server.</p>
        {error && <p className="error">{error}</p>}
        {archive && (
          <>
            <p className={archive.chain_verified ? "notice" : "error"}>
              {archive.chain_verified ? "Archive integrity verified." : "Archive integrity check failed."}
            </p>
            {archive.records.length === 0 && <p className="hint">No official records have been archived.</p>}
            {archive.records.length > 0 && (
              <div className="tablewrap">
                <table>
                  <thead>
                    <tr><th>Sender</th><th>Classification</th><th>Recorded</th><th>Hash</th></tr>
                  </thead>
                  <tbody>
                    {archive.records.map((record) => (
                      <tr key={record.id}>
                        <td>{record.sender}</td>
                        <td>{record.classification}</td>
                        <td>{when(record.archived_at)}</td>
                        <td title={record.chain_hash}>{record.chain_hash.slice(0, 16)}…</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
            {archive.records.length === 1000 && <p className="hint">Showing the first 1,000 records. Integrity is checked across the complete archive.</p>}
          </>
        )}
        <button type="button" className="secondary" onClick={load}>Refresh archive</button>
      </section>
    </div>
  );
}

export default function Messages({ user, initial, onChanged }) {
  const [items, setItems] = useState(null);
  const [error, setError] = useState("");
  const [view, setView] = useState(initial || { name: "none" });
  const [showNewModal, setShowNewModal] = useState(false);
  const [deletingConversationId, setDeletingConversationId] = useState(null);

  const load = useCallback(
    () => api("/messaging/conversations/").then((d) => { setItems(d); onChanged?.(d); }).catch((e) => setError(e.message)),
    [onChanged]
  );
  usePoll(load, 8000);

  const open = (conversation) => { setView({ name: "thread", conversation }); load(); };
  const deleteConversation = async (conversation) => {
    if (!confirm("Delete this chat for you? Other participants will still have the conversation.")) return;

    setDeletingConversationId(conversation.id);
    setError("");
    try {
      await api(`/messaging/conversations/${conversation.id}/`, { method: "DELETE" });
      const remaining = items.filter((item) => item.id !== conversation.id);
      setItems(remaining);
      onChanged?.(remaining);
      if (view.name === "thread" && view.conversation.id === conversation.id) {
        setView({ name: "none" });
      }
    } catch (e) {
      setError(e.message);
    } finally {
      setDeletingConversationId(null);
    }
  };
  const activeId = view.name === "thread" ? view.conversation.id : null;

  return (
    <div className={`chat${activeId ? " open" : ""}`}>
      <aside className="chat-list">
        <div className="chat-list-top">
          <div>
            <strong>Chats</strong>
            <small>Private conversations</small>
          </div>
          <button className="small" onClick={() => setShowNewModal(true)}>New Chat</button>
        </div>
        {(user.is_superuser || ["admin", "dept_head"].includes(user.role)) && (
          <button
            type="button"
            className="small secondary"
            onClick={() => setView({ name: "records" })}
          >
            Official records archive
          </button>
        )}
        <SearchBar
          onPick={(convId) => {
            const target = items?.find((c) => c.id === convId);
            if (target) open(target);
          }}
        />
        {error && <p className="error">{error}</p>}
        {items && items.length === 0 && <p className="hint pad">No conversations yet. Start one!</p>}
        <ul className="chat-conversation-list">
          {items?.map((c) => {
            const others = c.participants?.filter((p) => p.username !== user.username) || [];
            const name = others.map(fullName).join(", ") || "You";
            const title = others.length === 1 ? fullName(others[0]) : c.subject;
            return (
              <li key={c.id}>
                <div className="conv-row">
                  <button
                    className={c.id === activeId ? "conv on" : "conv"}
                    onClick={() => open(c)}
                    aria-current={c.id === activeId ? "page" : undefined}
                  >
                    <Avatar name={others[0] ? fullName(others[0]) : name} src={others[0]?.profile_picture} />
                    <span className="conv-text">
                      <strong>{title}</strong>
                      <small>{others.length > 1 ? name : "Direct message"}</small>
                    </span>
                    <span className="conv-meta">
                      <small>{conversationTime(c.updated_at)}</small>
                      {c.unread && <i className="dot" aria-label="Unread conversation" />}
                    </span>
                  </button>
                  <button
                    type="button"
                    className="conv-delete"
                    title="Delete chat for me"
                    aria-label={`Delete chat with ${title} for me`}
                    disabled={deletingConversationId === c.id}
                    onClick={() => deleteConversation(c)}
                  >
                    <DeleteIcon fontSize="small" />
                  </button>
                </div>
              </li>
            );
          })}
        </ul>
      </aside>

      <section className="chat-main">
        {view.name === "records" ? (
          <OfficialRecordArchive />
        ) : view.name === "thread" ? (
          <Chat
            key={view.conversation.id}
            conversation={view.conversation}
            me={user.username}
            meId={user.id}
            onBack={() => setView({ name: "none" })}
            onRead={load}
          />
        ) : (
          <div className="chat-welcome">
            <div className="chat-welcome-icon"><ChatIcon /></div>
            <h2>Your conversations, in one place</h2>
            <p>Select a chat to continue, or start a new private conversation.</p>
            <button type="button" className="secondary" onClick={() => setShowNewModal(true)}>
              New Chat
            </button>
            <div className="chat-welcome-security">
              <LockIcon fontSize="small" />
              <span>Private and secure communication</span>
            </div>
          </div>
        )}
      </section>

      {showNewModal && (
        <NewMessageModal
          onClose={() => setShowNewModal(false)}
          onCreated={(conv) => {
            setShowNewModal(false);
            open(conv);
          }}
        />
      )}
    </div>
  );
}