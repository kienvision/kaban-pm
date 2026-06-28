// Client for the FastAPI backend. The frontend is served from the same origin
// as the API, so the session cookie is sent automatically.

export async function getMe(): Promise<string | null> {
  const response = await fetch("/api/me");
  if (!response.ok) {
    return null;
  }
  const data = await response.json();
  return data.user ?? null;
}

export async function login(
  username: string,
  password: string
): Promise<boolean> {
  const response = await fetch("/api/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password }),
  });
  return response.ok;
}

export async function logout(): Promise<void> {
  await fetch("/api/logout", { method: "POST" });
}
