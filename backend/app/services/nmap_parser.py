"""Nmap XML output parser - imports scan results into the platform."""
import xml.etree.ElementTree as ET
from typing import List, Dict, Any, Optional
from pathlib import Path
from dataclasses import dataclass, field


@dataclass
class PortInfo:
    port: int
    protocol: str
    state: str
    service_name: str
    product: str
    version: str
    extra_info: str


@dataclass
class HostInfo:
    ip: str
    hostname: Optional[str] = None
    state: str = "unknown"
    os_name: Optional[str] = None
    ports: List[PortInfo] = field(default_factory=list)


def parse_nmap_xml(file_path: str | Path) -> Dict[str, Any]:
    """
    Parse Nmap XML output and return structured data for the dashboard.
    Supports both nmap -oX output formats.
    """
    tree = ET.parse(file_path)
    root = tree.getroot()

    hosts: List[HostInfo] = []
    scan_info = {
        "scanner": "unknown",
        "args": "",
        "start_time": None,
        "total_hosts": 0,
        "up_hosts": 0,
    }

    # Parse scan metadata
    if root.attrib.get("scanner"):
        scan_info["scanner"] = root.attrib["scanner"]
    if root.attrib.get("args"):
        scan_info["args"] = root.attrib["args"]
    if root.attrib.get("start"):
        scan_info["start_time"] = root.attrib["start"]

    for host_elem in root.findall(".//host"):
        host = _parse_host(host_elem)
        if host:
            hosts.append(host)

    scan_info["total_hosts"] = len(hosts)
    scan_info["up_hosts"] = sum(1 for h in hosts if h.state == "up")

    return {
        "scan_info": scan_info,
        "hosts": [_host_to_dict(h) for h in hosts],
        "topology_nodes": _build_topology_nodes(hosts),
        "topology_edges": _build_topology_edges(hosts),
    }


def _parse_host(host_elem: ET.Element) -> Optional[HostInfo]:
    """Parse a single host element."""
    status_elem = host_elem.find("status")
    if status_elem is None:
        return None

    state = status_elem.attrib.get("state", "unknown")

    # Get IP address
    addr_elem = host_elem.find(".//address[@addrtype='ipv4']")
    if addr_elem is None:
        addr_elem = host_elem.find(".//address[@addrtype='ipv6']")
    if addr_elem is None:
        return None

    ip = addr_elem.attrib.get("addr", "")
    if not ip:
        return None

    # Hostname
    hostname = None
    hostnames_elem = host_elem.find("hostnames")
    if hostnames_elem is not None:
        hn = hostnames_elem.find("hostname")
        if hn is not None and hn.attrib.get("name"):
            hostname = hn.attrib["name"]

    # OS
    os_name = None
    os_elem = host_elem.find(".//osmatch")
    if os_elem is not None and os_elem.attrib.get("name"):
        os_name = os_elem.attrib["name"]

    # Ports
    ports: List[PortInfo] = []
    ports_elem = host_elem.find("ports")
    if ports_elem is not None:
        for port_elem in ports_elem.findall("port"):
            port_info = _parse_port(port_elem)
            if port_info:
                ports.append(port_info)

    return HostInfo(
        ip=ip,
        hostname=hostname,
        state=state,
        os_name=os_name,
        ports=ports,
    )


def _parse_port(port_elem: ET.Element) -> Optional[PortInfo]:
    """Parse a single port element."""
    port_id = port_elem.attrib.get("portid")
    protocol = port_elem.attrib.get("protocol", "tcp")
    if not port_id or not port_id.isdigit():
        return None

    state_elem = port_elem.find("state")
    state = state_elem.attrib.get("state", "unknown") if state_elem is not None else "unknown"

    service_elem = port_elem.find("service")
    service_name = ""
    product = ""
    version = ""
    extra_info = ""

    if service_elem is not None:
        service_name = service_elem.attrib.get("name", "")
        product = service_elem.attrib.get("product", "")
        version = service_elem.attrib.get("version", "")
        extra_info = service_elem.attrib.get("extrainfo", "")

    return PortInfo(
        port=int(port_id),
        protocol=protocol,
        state=state,
        service_name=service_name,
        product=product,
        version=version,
        extra_info=extra_info,
    )


def _host_to_dict(host: HostInfo) -> Dict[str, Any]:
    """Convert HostInfo to API-serializable dict."""
    return {
        "ip": host.ip,
        "hostname": host.hostname,
        "state": host.state,
        "os_name": host.os_name,
        "ports": [
            {
                "port": p.port,
                "protocol": p.protocol,
                "state": p.state,
                "service_name": p.service_name,
                "product": p.product,
                "version": p.version,
                "extra_info": p.extra_info,
            }
            for p in host.ports
        ],
    }


def _build_topology_nodes(hosts: List[HostInfo]) -> List[Dict[str, Any]]:
    """Build Vis.js nodes for topology map."""
    return [
        {
            "id": h.ip,
            "label": h.hostname or h.ip,
            "title": h.ip,
            "group": "host",
            "data": _host_to_dict(h),
        }
        for h in hosts
    ]


def _build_topology_edges(hosts: List[HostInfo]) -> List[Dict[str, Any]]:
    """Build edges - for now, connect hosts to a central 'scan' node if desired."""
    return []  # Force-directed graph can work with just nodes
