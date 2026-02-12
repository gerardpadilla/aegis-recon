const BASE = '/api'

async function handleRes(r) {
  if (!r.ok) {
    const err = await r.json().catch(() => ({ detail: r.statusText }))
    throw new Error(err.detail || err.message || 'Request failed')
  }
  const ct = r.headers.get('content-type')
  if (ct?.includes('application/json')) return r.json()
  return r.blob()
}

export const api = {
  async getScanData() {
    return handleRes(await fetch(`${BASE}/scan/data`))
  },
  async getScope() {
    return handleRes(await fetch(`${BASE}/scope`))
  },
  async setScope(cidrRanges) {
    return handleRes(await fetch(`${BASE}/scope`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ cidr_ranges: cidrRanges }),
    }))
  },
  async importNmap(file) {
    const fd = new FormData()
    fd.append('file', file)
    const r = await fetch(`${BASE}/scan/import`, { method: 'POST', body: fd })
    return handleRes(r)
  },
  async getAIRecommendations(ip) {
    return handleRes(await fetch(`${BASE}/ai/recommendations/${ip}`))
  },
  async clearScanData() {
    return handleRes(await fetch(`${BASE}/scan/clear`, { method: 'POST' }))
  },
  async killAll() {
    return handleRes(await fetch(`${BASE}/safety/kill`, { method: 'POST' }))
  },
  async getConsoleLogs() {
    return handleRes(await fetch(`${BASE}/console/logs`))
  },
  async exportData(data, format) {
    const r = await fetch(`${BASE}/export`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ format, data }),
    })
    return r.blob()
  },
}
