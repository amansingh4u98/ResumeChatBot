import { Bot, Loader2, Send, Sparkles, Trash2, UserRound } from "lucide-react";
import { useEffect, useMemo, useRef, useState } from "react";
import { askResumeBot } from "../api/chatClient.js";

function messageHistory(messages) {
  return messages
    .filter((message) => message.role === "user" || message.role === "assistant")
    .slice(-6)
    .map(({ role, content }) => ({ role, content }));
}

function sourceLabel(heading) {
  return heading.split(" > ").at(-1);
}

function buildQuickPrompts(profile) {
  const firstName = profile?.firstName || "the candidate";
  const currentCompany = profile?.experience?.[0]?.company;
  const hasBackendSkills = profile?.skills?.some((skill) => skill.label === "Backend");
  const hasInfrastructureSkills = profile?.skills?.some(
    (skill) => skill.label === "Infrastructure",
  );

  return [
    `What is ${firstName}'s total work experience?`,
    hasBackendSkills
      ? `What are ${firstName}'s backend skills?`
      : `What are ${firstName}'s strongest technical skills?`,
    currentCompany
      ? `Summarize ${firstName}'s ${currentCompany} experience.`
      : `Summarize ${firstName}'s recent experience.`,
    hasInfrastructureSkills
      ? `What infrastructure technologies has ${firstName} used?`
      : `What technologies has ${firstName} used?`,
  ];
}

function ChatMessage({ message }) {
  const isUser = message.role === "user";
  const Icon = isUser ? UserRound : Bot;
  const visibleSources = message.sources?.slice(0, 3) || [];
  const extraSourceCount = Math.max((message.sources?.length || 0) - visibleSources.length, 0);

  return (
    <article className={`message-row ${isUser ? "from-user" : "from-assistant"}`}>
      <span className="message-avatar" aria-hidden="true">
        <Icon size={17} strokeWidth={2.2} />
      </span>
      <div className="message-bubble">
        <p>{message.content}</p>
        {!isUser && message.sources?.length > 0 && (
          <div className="source-row" aria-label="Answer sources">
            {visibleSources.map((source) => (
              <span key={`${message.id}-${source.index}`}>{sourceLabel(source.heading)}</span>
            ))}
            {extraSourceCount > 0 && <span>+{extraSourceCount}</span>}
            {message.cached && <span>Cached</span>}
          </div>
        )}
      </div>
    </article>
  );
}

export default function ChatPanel({ profile }) {
  const [messages, setMessages] = useState([]);
  const [draft, setDraft] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState("");
  const inputRef = useRef(null);
  const messageEndRef = useRef(null);

  const canSend = draft.trim().length > 0 && !isLoading;
  const canClear = messages.length > 0 && !isLoading;
  const history = useMemo(() => messageHistory(messages), [messages]);
  const quickPrompts = useMemo(() => buildQuickPrompts(profile), [profile]);
  const firstName = profile?.firstName || "the candidate";
  const welcomeMessage = useMemo(
    () => ({
      id: "welcome",
      role: "assistant",
      content: `Hi, I’m ${firstName}'s resume chatbot. Ask me about experience, skills, projects, education, or career timeline.`,
      sources: [],
    }),
    [firstName],
  );

  useEffect(() => {
    messageEndRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [messages, isLoading]);

  async function sendMessage(text = draft) {
    const question = text.trim();
    if (!question || isLoading) {
      return;
    }

    const userMessage = {
      id: crypto.randomUUID(),
      role: "user",
      content: question,
    };

    setMessages((current) => [...current, userMessage]);
    setDraft("");
    setError("");
    setIsLoading(true);

    try {
      const response = await askResumeBot(question, history);
      setMessages((current) => [
        ...current,
        {
          id: crypto.randomUUID(),
          role: "assistant",
          content: response.answer,
          sources: response.sources || [],
          cached: response.cached,
        },
      ]);
    } catch (err) {
      setError(err.message);
    } finally {
      setIsLoading(false);
      inputRef.current?.focus();
    }
  }

  function handleSubmit(event) {
    event.preventDefault();
    sendMessage();
  }

  function handleKeyDown(event) {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      sendMessage();
    }
  }

  function clearChat() {
    if (!canClear) {
      return;
    }
    setMessages([]);
    setDraft("");
    setError("");
    inputRef.current?.focus();
  }

  return (
    <section className="chat-panel" aria-label="Resume chatbot">
      <header className="chat-header">
        <div>
          <span className="chat-kicker">Resume Chatbot</span>
          <h2>Ask about {profile?.firstName || "the resume"}</h2>
        </div>
        <div className="chat-actions">
          <span className="status-pill">
            <Sparkles size={14} strokeWidth={2.2} aria-hidden="true" />
            Local LLM
          </span>
          <button
            type="button"
            className="clear-chat-button"
            onClick={clearChat}
            disabled={!canClear}
            aria-label="Clear chat"
            title={canClear ? "Clear chat" : "Chat is already empty"}
          >
            <Trash2 size={16} strokeWidth={2.2} />
          </button>
        </div>
      </header>

      <div className="quick-prompts" aria-label="Suggested questions">
        {quickPrompts.map((prompt) => (
          <button
            type="button"
            key={prompt}
            onClick={() => sendMessage(prompt)}
            disabled={isLoading}
          >
            {prompt}
          </button>
        ))}
      </div>

      <div className="message-list" aria-live="polite">
        {[welcomeMessage, ...messages].map((message) => (
          <ChatMessage message={message} key={message.id} />
        ))}
        {isLoading && (
          <article className="message-row from-assistant">
            <span className="message-avatar" aria-hidden="true">
              <Bot size={17} strokeWidth={2.2} />
            </span>
            <div className="message-bubble loading-bubble">
              <Loader2 size={17} strokeWidth={2.2} />
              Thinking through the resume
            </div>
          </article>
        )}
        <div ref={messageEndRef} />
      </div>

      {error && <p className="error-text">{error}</p>}

      <form className="composer" onSubmit={handleSubmit}>
        <textarea
          ref={inputRef}
          value={draft}
          onChange={(event) => setDraft(event.target.value)}
          onKeyDown={handleKeyDown}
          rows={2}
          placeholder="Ask a question from the resume"
          aria-label="Ask a resume question"
        />
        <button type="submit" disabled={!canSend} title="Send message">
          <Send size={18} strokeWidth={2.4} />
        </button>
      </form>
    </section>
  );
}
