import { useEffect, useRef, useState } from "react";
import { api } from "../api/client.js";

export default function ChatPanel({ target }) {
  const [messages, setMessages] = useState([]);
  const [suggestions, setSuggestions] = useState([]);
  const [input, setInput] = useState("");
  const [sessionId, setSessionId] = useState(null);
  const [loading, setLoading] = useState(false);
  const scrollRef = useRef(null);

  useEffect(() => {
    api.chatSuggestions().then(setSuggestions).catch(() => {});
  }, []);

  useEffect(() => {
    scrollRef.current?.scrollTo(0, scrollRef.current.scrollHeight);
  }, [messages, loading]);

  async function send(question) {
    const q = (question ?? input).trim();
    if (!q || loading) return;
    setInput("");
    setMessages((m) => [...m, { role: "user", content: q }]);
    setLoading(true);
    try {
      const res = await api.chat(target, q, sessionId);
      setSessionId(res.session_id);
      setMessages((m) => [
        ...m,
        {
          role: "assistant",
          content: res.answer,
          refused: res.refused,
          citations: res.citations,
        },
      ]);
    } catch (e) {
      setMessages((m) => [
        ...m,
        { role: "assistant", content: `Error: ${e.message}`, refused: true },
      ]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="chat">
      <div className="chat-scroll" ref={scrollRef}>
        {messages.length === 0 && (
          <div className="chat-intro">
            <p className="muted">
              Ask anything about <strong>{target}</strong>. Answers are grounded
              in Orbit graph queries with source citations.
            </p>
            <div className="suggestions">
              {suggestions.map((s) => (
                <button key={s} className="chip" onClick={() => send(s)}>
                  {s}
                </button>
              ))}
            </div>
          </div>
        )}

        {messages.map((m, i) => (
          <div key={i} className={`bubble ${m.role}`}>
            <div className={`bubble-body ${m.refused ? "refused" : ""}`}>
              {m.content}
            </div>
            {m.citations?.length > 0 && (
              <div className="citations">
                {m.citations.map((c, j) => (
                  <a
                    key={j}
                    href={c.url || "#"}
                    target="_blank"
                    rel="noreferrer"
                    className={`cite cite-${c.type}`}
                  >
                    {c.type === "file" ? "📄" : c.type === "merge_request" ? "🔀" : "⚙"}{" "}
                    {c.label}
                  </a>
                ))}
              </div>
            )}
          </div>
        ))}

        {loading && (
          <div className="bubble assistant">
            <div className="bubble-body">
              <span className="dots"><i /><i /><i /></span>
            </div>
          </div>
        )}
      </div>

      <form
        className="chat-input"
        onSubmit={(e) => {
          e.preventDefault();
          send();
        }}
      >
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask the codebase…"
        />
        <button className="btn" type="submit" disabled={loading}>
          Send
        </button>
      </form>
    </div>
  );
}
