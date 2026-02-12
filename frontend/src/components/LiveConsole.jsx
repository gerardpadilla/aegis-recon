import { useState, useEffect, useRef } from 'react'
import { api } from '../api'

export function LiveConsole() {
  const [logs, setLogs] = useState([])
  const bottomRef = useRef(null)

  useEffect(() => {
    const fetchLogs = async () => {
      try {
        const res = await api.getConsoleLogs()
        setLogs(res?.logs ?? [])
      } catch (_) {}
    }
    fetchLogs()
    const id = setInterval(fetchLogs, 2000)
    return () => clearInterval(id)
  }, [])

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [logs])

  return (
    <div className="live-console terminal-matrix">
      <div className="console-header">
        <span className="blink">▌</span> Aegis-Recon Console
      </div>
      <div className="console-output">
        {logs.length ? (
          logs.map((entry, i) => (
            <div
              key={i}
              className={`log-entry ${entry.level || ''}`}
            >
              <span className="log-time">[{new Date(entry.timestamp).toLocaleTimeString()}]</span>{' '}
              {entry.message}
            </div>
          ))
        ) : (
          <div className="log-entry">
            <span className="log-time">[--:--:--]</span> Ready. Import Nmap XML or run scans to see output.
          </div>
        )}
        <div ref={bottomRef} />
      </div>
    </div>
  )
}
