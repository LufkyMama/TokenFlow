"use client";

import { useEffect, useState } from "react";

import { API_BASE_URL } from "@/lib/api";

type Status = "loading" | "online" | "offline";

const LABELS: Record<Status, string> = {
  loading: "Checking…",
  online: "Online",
  offline: "Offline",
};

const DOT: Record<Status, string> = {
  loading: "bg-zinc-400",
  online: "bg-emerald-500",
  offline: "bg-red-500",
};

export function BackendStatus() {
  const [status, setStatus] = useState<Status>("loading");

  useEffect(() => {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 3000);

    fetch(`${API_BASE_URL}/health`, { signal: controller.signal, cache: "no-store" })
      .then(async (res) => {
        const body: unknown = res.ok ? await res.json() : null;
        const ok =
          typeof body === "object" &&
          body !== null &&
          (body as { status?: unknown }).status === "ok";
        setStatus(ok ? "online" : "offline");
      })
      .catch(() => setStatus("offline"))
      .finally(() => clearTimeout(timer));

    return () => {
      clearTimeout(timer);
      controller.abort();
    };
  }, []);

  return (
    <p className="flex items-center gap-2 text-sm" data-testid="backend-status">
      <span className={`inline-block h-2.5 w-2.5 rounded-full ${DOT[status]}`} aria-hidden />
      <span>
        Backend health: <strong>{LABELS[status]}</strong>
      </span>
    </p>
  );
}
