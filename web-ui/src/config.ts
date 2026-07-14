export const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

// Ensure no trailing slash
export const getApiUrl = (path: string) => {
  const base = API_BASE_URL.replace(/\/$/, "");
  const cleanPath = path.replace(/^\//, "");
  return `${base}/${cleanPath}`;
};

export const getWsUrl = (path: string) => {
  const base = API_BASE_URL.replace(/\/$/, "").replace(/^http/, "ws");
  const cleanPath = path.replace(/^\//, "");
  return `${base}/${cleanPath}`;
};

export const getAuthToken = (): string => {
  if (typeof window !== "undefined") {
    return localStorage.getItem("cerebro_token") || "";
  }
  return "";
};

export const logout = () => {
  if (typeof window !== "undefined") {
    localStorage.removeItem("cerebro_token");
    localStorage.removeItem("cerebro_name");
    localStorage.removeItem("cerebro_interests");
    window.location.reload();
  }
};

export const authFetch = async (url: string, options: RequestInit = {}): Promise<Response> => {
  const token = getAuthToken();
  const headers = new Headers(options.headers || {});
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }
  return fetch(url, { ...options, headers });
};

