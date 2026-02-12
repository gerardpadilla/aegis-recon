import { useState, useEffect, useCallback } from 'react'
import { TopologyMap } from './components/TopologyMap'
import './App.css'
import { AssetTable } from './components/AssetTable'
import { LiveConsole } from './components/LiveConsole'
import { AISidebar } from './components/AISidebar'
import { ScopeConfig } from './components/ScopeConfig'
import { api } from './api'

export default function App() {
  const [scanData, setScanData] = useState(null)
  const [selectedHost, setSelectedHost] = useState(null)
  const [scopeRanges, setScopeRanges] = useState(['192.168.1.0/24'])
  const [sidebarOpen, setSidebarOpen] = useState(false)
  const [loading, setLoading] = useState(true)

  const fetchData = useCallback(async () => {
    try {
      const [scanRes, scopeRes] = await Promise.all([
        api.getScanData(),
        api.getScope(),
      ])
      setScanData(scanRes)
      if (scopeRes?.cidr_ranges?.length) setScopeRanges(scopeRes.cidr_ranges)
    } catch (e) {
      console.error(e)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    fetchData()
    // Poll every 30s (was 5s) to avoid constant re-renders that cause layout thrashing
    const id = setInterval(fetchData, 30000)
    return () => clearInterval(id)
  }, [fetchData])

  const handleHostSelect = (host) => {
    setSelectedHost(host)
    setSidebarOpen(true)
  }

  const handleImport = async (file) => {
    setLoading(true)
    try {
      const res = await api.importNmap(file)
      setScanData(res.data)
      setSelectedHost(null)
    } catch (e) {
      alert(e.message || 'Import failed')
    } finally {
      setLoading(false)
    }
  }

  const handleKillSwitch = async () => {
    if (!confirm('Terminate all running scans?')) return
    try {
      await api.killAll()
      alert('All scans terminated.')
    } catch (e) {
      alert(e.message || 'Failed')
    }
  }

  const handleExport = async (format) => {
    const data = scanData || { hosts: [], scan_info: {} }
    try {
      const blob = await api.exportData(data, format)
      const a = document.createElement('a')
      a.href = URL.createObjectURL(blob)
      a.download = `aegis-recon-export.${format}`
      a.click()
      URL.revokeObjectURL(a.href)
    } catch (e) {
      alert(e.message || 'Export failed')
    }
  }

  const handleClear = async () => {
    if (!scanData?.hosts?.length) {
      setScanData(null)
      setSelectedHost(null)
      setSidebarOpen(false)
      return
    }
    if (!confirm('Clear all scan data from the dashboard?')) return
    try {
      await api.clearScanData()
      setScanData(null)
      setSelectedHost(null)
      setSidebarOpen(false)
      fetchData()
    } catch (e) {
      alert(e.message || 'Clear failed')
    }
  }

  return (
    <div className="app-layout">
      <header className="header">
        <div className="header-left">
          <h1 className="logo">
            <span className="logo-icon">🛡</span> Aegis-Recon
          </h1>
          <span className="version">v2.0</span>
        </div>
        <div className="header-actions">
          <ScopeConfig ranges={scopeRanges} onUpdate={setScopeRanges} />
          <label className="btn btn-secondary">
            Import Nmap XML
            <input
              type="file"
              accept=".xml"
              hidden
              onChange={(e) => {
                const f = e.target.files?.[0]
                if (f) handleImport(f)
                e.target.value = ''
              }}
            />
          </label>
          <button className="btn btn-secondary" onClick={() => handleExport('json')}>
            Export JSON
          </button>
          <button className="btn btn-secondary" onClick={() => handleExport('csv')}>
            Export CSV
          </button>
          <button className="btn btn-secondary" onClick={handleClear} title="Clear scan data">
            Clear
          </button>
          <button className="btn btn-danger kill-switch" onClick={handleKillSwitch} title="Terminate all scans">
            ⛔ Kill Switch
          </button>
        </div>
      </header>

      <main className="main">
        <section className="topology-section">
          <div className="section-header">
            <h2>Network Topology</h2>
            <span className="stat">
              {scanData?.scan_info?.up_hosts ?? 0} hosts · {scanData?.topology_nodes?.length ?? 0} nodes
            </span>
          </div>
          <div className="topology-container">
            {loading ? (
              <div className="loading">Loading...</div>
            ) : (
              <TopologyMap
                nodes={scanData?.topology_nodes ?? []}
                edges={scanData?.topology_edges ?? []}
                onNodeClick={handleHostSelect}
              />
            )}
          </div>
        </section>

        <section className="assets-section">
          <div className="section-header">
            <h2>Asset Table</h2>
          </div>
          <AssetTable
            hosts={scanData?.hosts ?? []}
            onSelectHost={handleHostSelect}
          />
        </section>

        <section className="console-section">
          <div className="section-header">
            <h2>Live Console</h2>
          </div>
          <LiveConsole />
        </section>
      </main>

      {sidebarOpen && (
        <AISidebar
          host={selectedHost}
          onClose={() => setSidebarOpen(false)}
        />
      )}
    </div>
  )
}
