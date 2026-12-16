import { BackendStatus } from "@/components/backend-status";

export default function Home() {
  return (
    <main className="mx-auto flex w-full max-w-2xl flex-1 flex-col justify-center gap-4 px-6 py-24">
      <h1 className="text-2xl font-semibold tracking-tight">TokenFlow — Foundation</h1>
      <p className="text-sm text-zinc-600 dark:text-zinc-400">
        Phase 0 local development scaffold. No product modules are implemented yet.
      </p>
      <BackendStatus />
    </main>
  );
}
