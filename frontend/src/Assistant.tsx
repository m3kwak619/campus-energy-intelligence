import { useState } from "react";
import { Bot, Send, User } from "lucide-react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import "./Assistant.css";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

interface Message {
  role: "user" | "assistant";
  content: string;
}

function Assistant() {
  const [messages, setMessages] = useState<Message[]>([
    {
      role: "assistant",
      content:
        "Hello! I'm your Campus Energy Assistant. Ask me about campus energy demand, solar generation, scenario comparisons, or renewable energy performance.",
    },
  ]);

  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleSubmit = async (
    event: React.FormEvent<HTMLFormElement>,
  ) => {
    event.preventDefault();

    const question = input.trim();

    if (!question || loading) {
      return;
    }

    setMessages((previous) => [
      ...previous,
      { role: "user", content: question },
    ]);

    setInput("");
    setLoading(true);
    setError("");

    try {
      const response = await fetch(`${API_BASE_URL}/api/assistant/chat`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ message: question }),
      });

      if (!response.ok) {
        throw new Error("The assistant could not process your request.");
      }

      const data = await response.json();

      if (typeof data.answer !== "string") {
        throw new Error("The assistant returned an invalid response.");
      }

      setMessages((previous) => [
        ...previous,
        { role: "assistant", content: data.answer },
      ]);
    } catch {
      setError(
        "Unable to connect to the AI assistant. Make sure the backend and Ollama are running.",
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="assistant-container">
      <div className="assistant-intro">
        <div className="assistant-icon">
          <Bot size={25} />
        </div>

        <div>
          <h2>Campus Energy Assistant</h2>
          <p>
            Ask questions about energy performance and explore simulation
            results using natural language.
          </p>
        </div>
      </div>

      <div className="assistant-chat">
        <div className="message-list">
          {messages.map((message, index) => (
            <div
              className={`chat-message ${message.role}`}
              key={index}
            >
              <div className="message-avatar">
                {message.role === "assistant" ? (
                  <Bot size={17} />
                ) : (
                  <User size={17} />
                )}
              </div>

              <div className="message-content">
                <span>
                  {message.role === "assistant" ? "AI Assistant" : "You"}
                </span>
                <div className="markdown-content">
                  <ReactMarkdown remarkPlugins={[remarkGfm]}>
                    {message.content}
                  </ReactMarkdown>
                </div>
              </div>
            </div>
          ))}

          {loading && (
            <div className="chat-loading">
              <span className="status-dot" />
              Analyzing your question...
            </div>
          )}
        </div>

        {error && <div className="error-banner">{error}</div>}

        <form className="assistant-input-area" onSubmit={handleSubmit}>
          <textarea
            value={input}
            onChange={(event) => setInput(event.target.value)}
            placeholder="Ask about campus energy performance..."
            rows={2}
            disabled={loading}
          />

          <button
            type="submit"
            disabled={!input.trim() || loading}
            className="assistant-send-button"
          >
            <Send size={17} />
            Send
          </button>
        </form>

        <p className="assistant-disclaimer">
          AI-generated responses are based on the hypothetical campus
          simulation dataset.
        </p>
      </div>
    </section>
  );
}

export default Assistant;