import { useEffect, useState } from 'react'
import { api } from '../api'

export function AISidebar({ host, onClose }) {
  const [recs, setRecs] = useState([])

  useEffect(() => {
    if (!host?.ip) return
    const existing = host.ai_recommendations
    if (existing?.length) {
      setRecs(existing)
      return
    }
    api.getAIRecommendations(host.ip)
      .then((r) => setRecs(r.recommendations || []))
      .catch(() => setRecs([]))
  }, [host])

  if (!host) return null

  return (
    <aside className="ai-sidebar">
      <div className="sidebar-header">
        <h3>AI Advisor — {host.ip}</h3>
        <button className="btn-close" onClick={onClose}>×</button>
      </div>
      <div className="sidebar-body">
        <div className="host-details">
          <p><strong>Hostname:</strong> {host.hostname || '—'}</p>
          <p><strong>State:</strong> {host.state}</p>
          <p><strong>OS:</strong> {host.os_name || '—'}</p>
        </div>
        <h4>Open Ports</h4>
        <ul className="ports-list">
          {(host.ports || [])
            .filter((p) => p.state === 'open')
            .map((p) => (
              <li key={p.port}>
                <span className="mono">{p.port}/{p.protocol}</span>{' '}
                {p.service_name} {p.product} {p.version}
              </li>
            ))}
        </ul>
        <h4>AI Recommendations</h4>
        <div className="recommendations">
          {recs.map((r, i) => (
            <div key={i} className="rec-card">
              <p className="rec-message">{r.message}</p>
              <div className="rec-tools">
                {r.recommended_tools?.map((t) => (
                  <span key={t} className="tool-tag">{t}</span>
                ))}
              </div>
              {r.cve_note && (
                <p className="rec-cve">⚠ {r.cve_note}</p>
              )}
            </div>
          ))}
        </div>
      </div>
    </aside>
  )
}
