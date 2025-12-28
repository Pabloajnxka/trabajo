import { API_BASE_URL } from "../config/api";

async function handleResponse(res) {
  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || "Error en la petición");
  }
  return res.json();
}

export async function fetchPackages() {
  const res = await fetch(`${API_BASE_URL}/packages`);
  return handleResponse(res);
}

export async function fetchDestinations() {
  const res = await fetch(`${API_BASE_URL}/destinations`);
  return handleResponse(res);
}

export async function fetchPackage(id) {
  const res = await fetch(`${API_BASE_URL}/packages/${id}`);
  return handleResponse(res);
}

export async function postComment(packageId, payload) {
  const res = await fetch(`${API_BASE_URL}/packages/${packageId}/comments`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return handleResponse(res);
}

export async function initWebpay(payload) {
  const res = await fetch(`${API_BASE_URL}/payments/webpay/init`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return handleResponse(res);
}

export async function confirmWebpay(token_ws) {
  const res = await fetch(`${API_BASE_URL}/payments/webpay/confirm`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ token_ws }),
  });
  return handleResponse(res);
}
