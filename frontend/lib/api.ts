// Browser-side base URL for the local backend. Public by design: never put secrets in NEXT_PUBLIC_*.
export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://127.0.0.1:8000";
