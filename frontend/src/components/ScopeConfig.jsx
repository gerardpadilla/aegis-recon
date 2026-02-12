import { useState, useEffect } from 'react'
import { api } from '../api'

export function ScopeConfig({ ranges, onUpdate }) {
  const [open, setOpen] = useState(false)
  const [input, setInput] = useState(ranges.join(', '))

  useEffect(() => {
    if (open) setInput(ranges.join(', '))
  }, [open, ranges])
  const [error, setError] = useState('')

  const handleSave = async () => {
    const parsed = input
      .split(/[,\s]+/)
      .map((s) => s.trim())
      .filter(Boolean)
    if (!parsed.length) {
      setError('At least one CIDR range required')
      return
    }
    try {
      await api.setScope(parsed)
      onUpdate(parsed)
      setError('')
      setOpen(false)
    } catch (e) {
      setError(e.message || 'Invalid scope')
    }
  }

  return (
    <div className="scope-config">
      <button className="btn btn-secondary" onClick={() => setOpen(!open)}>
        Scope: {ranges[0]}{ranges.length > 1 ? ` +${ranges.length - 1}` : ''}
      </button>
      {open && (
        <div className="scope-modal">
          <div className="scope-content">
            <h4>In-Scope CIDR Ranges</h4>
            <p className="hint">All scan targets must fall within these ranges.</p>
            <textarea
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="192.168.1.0/24, 10.0.0.0/8"
              rows={3}
            />
            {error && <p className="error">{error}</p>}
            <div className="scope-actions">
              <button className="btn btn-primary" onClick={handleSave}>
                Save
              </button>
              <button className="btn btn-secondary" onClick={() => setOpen(false)}>
                Cancel
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
