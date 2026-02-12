import { useEffect, useRef } from 'react'
import { DataSet } from 'vis-data'
import { Network } from 'vis-network'

export function TopologyMap({ nodes: rawNodes, edges: rawEdges, onNodeClick }) {
  const containerRef = useRef(null)
  const networkRef = useRef(null)

  useEffect(() => {
    if (!containerRef.current || !rawNodes?.length) return

    const nodes = new DataSet(
      rawNodes.map((n) => ({
        id: n.id,
        label: n.label || n.id,
        title: n.id,
        shape: 'dot',
        size: 20,
        color: {
          background: '#3fb950',
          border: '#238636',
        },
        font: {
          color: '#e6edf3',
          size: 12,
          face: 'JetBrains Mono',
        },
      }))
    )

    const edges = new DataSet(
      (rawEdges || []).map((e, i) => ({
        id: i,
        from: e.from ?? e.source,
        to: e.to ?? e.target,
      }))
    )

    const data = { nodes, edges }
    const options = {
      nodes: {
        borderWidth: 2,
      },
      edges: {
        color: { color: '#30363d' },
        width: 1,
      },
      physics: {
        enabled: true,
        forceAtlas2Based: {
          gravitationalConstant: -50,
          centralGravity: 0.01,
          springLength: 150,
          springConstant: 0.08,
        },
        solver: 'forceAtlas2Based',
        stabilization: { iterations: 150 },
      },
      interaction: {
        hover: true,
        tooltipDelay: 100,
      },
    }

    const net = new Network(containerRef.current, data, options)
    networkRef.current = net

    // Stop physics after layout stabilizes so the graph doesn't keep moving
    net.on('stabilizationIterationsDone', () => {
      net.setOptions({ physics: false })
    })

    net.on('click', (params) => {
      if (params.nodes.length) {
        const id = params.nodes[0]
        const node = rawNodes.find((n) => n.id === id)
        if (node?.data) onNodeClick?.(node.data)
        else onNodeClick?.({ ip: id, hostname: null, ports: [] })
      }
    })

    return () => {
      net.destroy()
      networkRef.current = null
    }
  }, [rawNodes, rawEdges, onNodeClick])

  if (!rawNodes?.length) {
    return (
      <div className="topology-empty" ref={containerRef}>
        <p>No hosts yet. Import an Nmap XML file to populate the topology.</p>
        <p className="hint">Run: <code>nmap -sV -oX scan.xml &lt;target&gt;</code></p>
      </div>
    )
  }

  return <div className="topology-map" ref={containerRef} />
}
