// API calls are kept separate from the page and modal behavior.
const API_BASE_URL = '';
const GOOGLE_CALLBACK_URL = 'http://127.0.0.1:8000';

async function readResponse(response) {
  if (response.status === 204) return null;
  const contentType = response.headers.get('content-type') || '';
  return contentType.includes('application/json')
    ? response.json().catch(() => null)
    : null;
}

async function apiRequest(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    credentials: 'include',
    ...options,
  });
  const payload = await readResponse(response);
  if (!response.ok) {
    const detail = Array.isArray(payload?.detail)
      ? payload.detail.map((item) => item.msg).join(' ')
      : payload?.detail;
    throw new Error(detail || `Ошибка запроса (${response.status})`);
  }
  return { response, payload };
}

const authApi = {
  async login(email, password) {
    return apiRequest('/auth/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: new URLSearchParams({ username: email, password }),
    });
  },
  async register(email, password) {
    return apiRequest('/auth/register', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password }),
    });
  },
  async googleAuthorize() {
    const query = new URLSearchParams({ redirect_url: GOOGLE_CALLBACK_URL });
    const { payload } = await apiRequest(`/auth/google/authorize?${query}`);
    if (!payload?.authorization_url) throw new Error('Сервер не вернул ссылку авторизации Google.');
     window.location.href = '/auth/google/authorize?redirect_url=http://127.0.0.1:8000';
  },
  async googleCallback(code, state) {
    return apiRequest('/auth/google/callback', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ code, state }),
    });
  },
  async me() {
    const { payload } = await apiRequest('/auth/me');
    return payload;
  },
  async logout() {
    return apiRequest('/auth/logout', { method: 'POST' });
  },
};
