"use client";

import { useEffect, useState } from "react";
import { getMe, logout } from "@/lib/api";
import { KanbanBoard } from "@/components/KanbanBoard";
import { LoginForm } from "@/components/LoginForm";

type AuthState = "loading" | "signed-out" | "signed-in";

export const App = () => {
  const [state, setState] = useState<AuthState>("loading");

  const refresh = async () => {
    const user = await getMe();
    setState(user ? "signed-in" : "signed-out");
  };

  useEffect(() => {
    refresh();
  }, []);

  const handleLogout = async () => {
    await logout();
    setState("signed-out");
  };

  if (state === "loading") {
    return (
      <div className="grid min-h-screen place-items-center text-sm font-semibold uppercase tracking-[0.3em] text-[var(--gray-text)]">
        Loading
      </div>
    );
  }

  if (state === "signed-out") {
    return <LoginForm onSuccess={() => setState("signed-in")} />;
  }

  return <KanbanBoard onLogout={handleLogout} />;
};
