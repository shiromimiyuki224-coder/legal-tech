/**
 * API 请求封装 - 自动携带 JWT token
 */

const API_BASE = '/api/v1/auth'

// 存储和读取 token
const TOKEN_KEY = 'legalai_token'
const USER_KEY = 'legalai_user'

export function getToken() {
  return localStorage.getItem(TOKEN_KEY)
}

export function setToken(token) {
  localStorage.setItem(TOKEN_KEY, token)
}

export function removeToken() {
  localStorage.removeItem(TOKEN_KEY)
}

export function getUser() {
  try {
    const raw = localStorage.getItem(USER_KEY)
    return raw ? JSON.parse(raw) : null
  } catch {
    return null
  }
}

export function setUser(user) {
  localStorage.setItem(USER_KEY, JSON.stringify(user))
}

export function removeUser() {
  localStorage.removeItem(USER_KEY)
}

/**
 * 带超时的 fetch
 */
function fetchWithTimeout(url, options, timeout = 10000) {
  const controller = new AbortController()
  const timer = setTimeout(() => controller.abort(), timeout)
  return fetch(url, { ...options, signal: controller.signal }).finally(() => clearTimeout(timer))
}

/**
 * 发送认证请求
 */
async function authFetch(endpoint, body) {
  const token = getToken()
  const headers = { 'Content-Type': 'application/json' }
  if (token) {
    headers['Authorization'] = `Bearer ${token}`
  }

  const res = await fetchWithTimeout(`${API_BASE}${endpoint}`, {
    method: 'POST',
    headers,
    body: JSON.stringify(body)
  })

  let data
  try {
    data = await res.json()
  } catch {
    throw new Error('服务器响应异常，请稍后重试')
  }

  if (!res.ok) {
    // FastAPI 422 验证错误: detail 是数组; 业务错误: detail 是字符串
    const raw = data?.detail
    const msg = raw
      ? (Array.isArray(raw) ? (raw[0]?.msg || raw[0]?.type || JSON.stringify(raw)) : String(raw))
      : '请求失败'
    throw new Error(msg)
  }

  return data
}

/**
 * 登录
 */
export async function login(email, password) {
  const data = await authFetch('/login', { email, password })
  if (data.token) {
    setToken(data.token)
    setUser(data.user)
  }
  return data
}

/**
 * 注册
 */
export async function register(username, email, password) {
  const data = await authFetch('/register', { username, email, password })
  if (data.token) {
    setToken(data.token)
    setUser(data.user)
  }
  return data
}

/**
 * 获取当前用户信息
 */
export async function fetchMe() {
  const token = getToken()
  if (!token) return null

  try {
    const res = await fetchWithTimeout(`${API_BASE}/me`, {
      headers: {
        'Authorization': `Bearer ${token}`
      }
    }, 5000)

    if (!res.ok) {
      removeToken()
      removeUser()
      return null
    }

    const user = await res.json()
    setUser(user)
    return user
  } catch {
    // 请求超时或网络错误，不清除 token，允许重试
    return null
  }
}

/**
 * 登出
 */
export function logout() {
  removeToken()
  removeUser()
}

/**
 * 获取当前用户的合同列表
 */
export async function fetchContracts() {
  const token = getToken()
  if (!token) return []
  const headers = { 'Authorization': `Bearer ${token}` }
  const res = await fetch('/api/v1/document/list', { headers })
  if (!res.ok) return []
  const data = await res.json()
  return data.contracts || data || []
}

/**
 * 删除合同记录
 */
export async function deleteContract(contractId) {
  const token = getToken()
  if (!token) throw new Error('未登录')
  const headers = { 'Authorization': `Bearer ${token}` }
  const res = await fetch(`/api/v1/document/${contractId}`, {
    method: 'DELETE',
    headers
  })
  if (!res.ok) {
    const data = await res.json().catch(() => ({}))
    throw new Error(data.detail || '删除失败')
  }
  return true
}
