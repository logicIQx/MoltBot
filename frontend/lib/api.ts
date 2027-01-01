export type HealthResponse = {
  status: string;
  app: string;
  database: string;
};

export type StatusCheck = {
  id: string;
  client_name: string;
  timestamp: string;
};

export function getBackendUrl(): string {
  return (process.env.EXPO_PUBLIC_BACKEND_URL ?? "").replace(/\/$/, "");
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const baseUrl = getBackendUrl();
  if (!baseUrl) {
    throw new Error("EXPO_PUBLIC_BACKEND_URL is not set");
  }

  const response = await fetch(`${baseUrl}${path}`, {
    ...init,
    headers: {
      Accept: "application/json",
      "Content-Type": "application/json",
      ...(init?.headers ?? {}),
    },
  });

  if (!response.ok) {
    throw new Error(`Request failed with status ${response.status}`);
  }

  return (await response.json()) as T;
}

export function fetchHealth(): Promise<HealthResponse> {
  return request<HealthResponse>("/api/health");
}

export function fetchStatusChecks(): Promise<StatusCheck[]> {
  return request<StatusCheck[]>("/api/status");
}

export function createStatusCheck(clientName: string): Promise<StatusCheck> {
  return request<StatusCheck>("/api/status", {
    method: "POST",
    body: JSON.stringify({ client_name: clientName }),
  });
}
