import { useState, useMemo } from 'react'

export function AssetTable({ hosts, onSelectHost }) {
  const [search, setSearch] = useState('')
  const [sortBy, setSortBy] = useState('ip')
  const [sortDir, setSortDir] = useState('asc')

  const filtered = useMemo(() => {
    if (!search.trim()) return hosts
    const s = search.toLowerCase()
    return hosts.filter(
      (h) =>
        h.ip?.toLowerCase().includes(s) ||
        h.hostname?.toLowerCase().includes(s) ||
        h.ports?.some(
          (p) =>
            p.service_name?.toLowerCase().includes(s) ||
            String(p.port).includes(s)
        )
    )
  }, [hosts, search])

  const sorted = useMemo(() => {
    return [...filtered].sort((a, b) => {
      let va = a[sortBy] ?? ''
      let vb = b[sortBy] ?? ''
      if (typeof va === 'string') va = va.toLowerCase()
      if (typeof vb === 'string') vb = vb.toLowerCase()
      const cmp = va < vb ? -1 : va > vb ? 1 : 0
      return sortDir === 'asc' ? cmp : -cmp
    })
  }, [filtered, sortBy, sortDir])

  const toggleSort = (col) => {
    if (sortBy === col) setSortDir((d) => (d === 'asc' ? 'desc' : 'asc'))
    else {
      setSortBy(col)
      setSortDir('asc')
    }
  }

  return (
    <div className="asset-table-wrap">
      <div className="table-toolbar">
        <input
          type="search"
          placeholder="Search IP, hostname, service..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="search-input"
        />
      </div>
      <div className="table-scroll">
        <table className="asset-table">
          <thead>
            <tr>
              <th onClick={() => toggleSort('ip')} className="sortable">
                IP {sortBy === 'ip' && (sortDir === 'asc' ? '↑' : '↓')}
              </th>
              <th onClick={() => toggleSort('hostname')} className="sortable">
                Hostname {sortBy === 'hostname' && (sortDir === 'asc' ? '↑' : '↓')}
              </th>
              <th>State</th>
              <th>Ports</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {sorted.map((h) => (
              <tr key={h.ip}>
                <td className="mono">{h.ip}</td>
                <td>{h.hostname || '—'}</td>
                <td>
                  <span className={`badge badge-${h.state === 'up' ? 'success' : 'muted'}`}>
                    {h.state}
                  </span>
                </td>
                <td>
                  <div className="ports-cell">
                    {(h.ports || [])
                      .filter((p) => p.state === 'open')
                      .slice(0, 5)
                      .map((p) => (
                        <span key={p.port} className="port-tag">
                          {p.port}/{p.protocol} {p.service_name}
                        </span>
                      ))}
                    {(h.ports || []).filter((p) => p.state === 'open').length > 5 && (
                      <span className="port-more">+{h.ports.filter((p) => p.state === 'open').length - 5}</span>
                    )}
                  </div>
                </td>
                <td>
                  <button
                    className="btn-link"
                    onClick={() => onSelectHost?.(h)}
                  >
                    View AI
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {!hosts.length && (
        <div className="table-empty">No assets. Import Nmap XML to get started.</div>
      )}
    </div>
  )
}
