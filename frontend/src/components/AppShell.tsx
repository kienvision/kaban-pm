"use client";

import { useEffect, useState } from "react";
import { getMe, logout } from "@/lib/api";
import { LoginForm } from "@/components/LoginForm";
import { KanbanBoard } from "@/components/KanbanBoard";

type AuthState = "loading" | "out" | "in";

export const AppShell = () => {
  const [status, setStatus] = useState<AuthState>("loading");

  useEffect(() => {
    getMe().then((user) => setStatus(user ? "in" : "out"));
  }, []);

  const handleLogout = async () => {
    await logout();
    setStatus("out");
  };

  if (status === "loading") {
    return (
      <main className="grid min-h-screen place-items-center">
        <p className="text-sm font-semibold uppercase tracking-[0.3em] text-[var(--gray-text)]">
          Loading...
        </p>
      </main>
    );
  }

  if (status === "out") {
    return <LoginForm onSuccess={() => setStatus("in")} />;
  }

  return <KanbanBoard onLogout={handleLogout} />;
};
