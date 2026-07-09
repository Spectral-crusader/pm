"use client";

import { useEffect, useRef, useState, type FormEvent } from "react";
import { sendChat, type ChatTurn } from "@/lib/api";
import type { BoardData } from "@/lib/kanban";

type ChatSidebarProps = {
  onBoardChange: (board: BoardData) => void;
};

export const ChatSidebar = ({ onBoardChange }: ChatSidebarProps) => {
  const [messages, setMessages] = useState<ChatTurn[]>([]);
  const [input, setInput] = useState("");
  const [pending, setPending] = useState(false);
  const [error, setError] = useState(false);
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    scrollRef.current?.scrollTo?.({ top: scrollRef.current.scrollHeight });
  }, [messages, pending]);

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const message = input.trim();
    if (!message || pending) {
      return;
    }

    const history = messages;
    setMessages([...history, { role: "user", content: message }]);
    setInput("");
    setError(false);
    setPending(true);

    try {
      const result = await sendChat(message, history);
      setMessages((prev) => [...prev, { role: "assistant", content: result.reply }]);
      if (result.board_updated) {
        onBoardChange(result.board);
      }
    } catch {
      setError(true);
    } finally {
      setPending(false);
    }
  };

  return (
    <aside className="flex h-screen w-[360px] shrink-0 flex-col border-l border-[var(--stroke)] bg-white/80 backdrop-blur">
      <div className="border-b border-[var(--stroke)] px-6 py-5">
        <p className="text-xs font-semibold uppercase tracking-[0.35em] text-[var(--gray-text)]">
          Assistant
        </p>
        <h2 className="mt-1 font-display text-xl font-semibold text-[var(--navy-dark)]">
          Board copilot
        </h2>
        <p className="mt-1 text-sm text-[var(--gray-text)]">
          Ask it to add, edit, or move cards.
        </p>
      </div>

      <div ref={scrollRef} className="flex flex-1 flex-col gap-3 overflow-y-auto px-6 py-5">
        {messages.length === 0 && !pending && (
          <p className="text-sm leading-6 text-[var(--gray-text)]">
            Try: &ldquo;Add a card called Launch checklist to Backlog&rdquo;.
          </p>
        )}
        {messages.map((message, index) => (
          <div
            key={index}
            data-role={message.role}
            className={
              message.role === "user"
                ? "self-end rounded-2xl rounded-br-sm bg-[var(--secondary-purple)] px-4 py-2 text-sm text-white"
                : "self-start rounded-2xl rounded-bl-sm border border-[var(--stroke)] bg-white px-4 py-2 text-sm text-[var(--navy-dark)]"
            }
          >
            {message.content}
          </div>
        ))}
        {pending && (
          <div className="self-start rounded-2xl rounded-bl-sm border border-[var(--stroke)] bg-white px-4 py-2 text-sm text-[var(--gray-text)]">
            Thinking...
          </div>
        )}
      </div>

      {error && (
        <p role="alert" className="px-6 pb-2 text-sm font-medium text-[var(--secondary-purple)]">
          Something went wrong. Please try again.
        </p>
      )}

      <form onSubmit={handleSubmit} className="flex gap-2 border-t border-[var(--stroke)] p-4">
        <input
          value={input}
          onChange={(event) => setInput(event.target.value)}
          placeholder="Message the assistant"
          aria-label="Message the assistant"
          disabled={pending}
          className="flex-1 rounded-full border border-[var(--stroke)] bg-white px-4 py-2 text-sm text-[var(--navy-dark)] outline-none transition focus:border-[var(--primary-blue)] disabled:opacity-60"
        />
        <button
          type="submit"
          disabled={pending}
          className="rounded-full bg-[var(--secondary-purple)] px-4 py-2 text-xs font-semibold uppercase tracking-wide text-white transition hover:brightness-110 disabled:opacity-60"
        >
          Send
        </button>
      </form>
    </aside>
  );
};
