// Same-origin API client. The backend serves this app, so relative paths work.

export const getMe = async (): Promise<string | null> => {
  const response = await fetch("/api/me", { credentials: "same-origin" });
  if (response.status === 200) {
    const data = await response.json();
    return data.user as string;
  }
  return null;
};

export const login = async (
  username: string,
  password: string
): Promise<boolean> => {
  const response = await fetch("/api/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    credentials: "same-origin",
    body: JSON.stringify({ username, password }),
  });
  return response.ok;
};

export const logout = async (): Promise<void> => {
  await fetch("/api/logout", {
    method: "POST",
    credentials: "same-origin",
  });
};
