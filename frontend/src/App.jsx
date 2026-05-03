import { Moon, Sun } from "lucide-react";
import { useEffect, useState } from "react";
import { fetchResumeProfile } from "./api/chatClient.js";
import ChatPanel from "./components/ChatPanel.jsx";
import ProfilePanel from "./components/ProfilePanel.jsx";

export default function App() {
  const [profileState, setProfileState] = useState({
    data: null,
    isLoading: true,
    error: "",
  });
  const [theme, setTheme] = useState(() => {
    const storedTheme = localStorage.getItem("resume-chatbot-theme");
    if (storedTheme) {
      return storedTheme;
    }
    return window.matchMedia("(prefers-color-scheme: dark)").matches
      ? "dark"
      : "light";
  });

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    localStorage.setItem("resume-chatbot-theme", theme);
  }, [theme]);

  useEffect(() => {
    if (profileState.data?.name) {
      document.title = `${profileState.data.name} | Resume Chatbot`;
    } else {
      document.title = "Resume Chatbot";
    }
  }, [profileState.data]);

  useEffect(() => {
    let isActive = true;

    async function loadProfile() {
      try {
        const profile = await fetchResumeProfile();
        if (isActive) {
          setProfileState({
            data: profile,
            isLoading: false,
            error: "",
          });
        }
      } catch (error) {
        if (isActive) {
          setProfileState({
            data: null,
            isLoading: false,
            error: error.message,
          });
        }
      }
    }

    loadProfile();

    return () => {
      isActive = false;
    };
  }, []);

  function toggleTheme() {
    setTheme((currentTheme) => (currentTheme === "dark" ? "light" : "dark"));
  }

  const ThemeIcon = theme === "dark" ? Sun : Moon;
  const profile = profileState.data;
  const displayName = profile?.name || "Resume Chatbot";
  const initials = profile?.initials || "RC";

  return (
    <div className="page-shell">
      <header className="topbar">
        <a className="brand-mark" href="/" aria-label={`${displayName} home`}>
          <span>{initials}</span>
          <div>
            <strong>{displayName}</strong>
            <small>Resume Chatbot</small>
          </div>
        </a>
        <button
          type="button"
          className="theme-toggle"
          onClick={toggleTheme}
          aria-label={`Switch to ${theme === "dark" ? "light" : "dark"} mode`}
          title={`Switch to ${theme === "dark" ? "light" : "dark"} mode`}
        >
          <ThemeIcon size={18} strokeWidth={2.2} />
        </button>
      </header>

      <main className="app-shell">
        <ProfilePanel
          profile={profile}
          isLoading={profileState.isLoading}
          error={profileState.error}
        />
        <ChatPanel profile={profile} />
      </main>
    </div>
  );
}
