"""
AI Analytical Module - Junior Pentest Mentor.
Provides service-specific recommendations and vulnerability correlation.
"""
from typing import List, Dict, Any, Optional
import os
from dataclasses import dataclass

# Knowledge base of service -> recommended tools and CVE hints (Low-Hanging Fruit)
SERVICE_RECOMMENDATIONS = {
    "smb": {
        "tools": ["enum4linux-ng", "smbclient", "crackmapexec"],
        "hint": "Check for anonymous shares, null sessions, and SMB signing",
        "cve_keywords": ["eternalblue", "samba", "smb", "ms17-010"],
    },
    "ftp": {
        "tools": ["hydra", "ftp client anonymous login"],
        "hint": "Try anonymous login first; check for writable directories",
        "cve_keywords": ["vsftpd", "proftpd", "filezilla"],
    },
    "ssh": {
        "tools": ["hydra", "ssh-audit", "crowbar"],
        "hint": "Check for weak keys, default creds, outdated algorithms",
        "cve_keywords": ["openssh", "libssh"],
    },
    "http": {"tools": ["nikto", "gobuster", "dirb", "nuclei"], "hint": "Enumerate directories, check for default credentials", "cve_keywords": ["apache", "nginx", "iis", "tomcat"]},
    "https": {"tools": ["nikto", "sslscan", "testssl.sh", "nuclei"], "hint": "Check SSL/TLS config, certificate validity", "cve_keywords": ["apache", "nginx", "ssl", "heartbleed"]},
    "rdp": {"tools": ["hydra", "crowbar", "xfreerdp"], "hint": "Test for weak credentials; check if NLA is disabled", "cve_keywords": ["rdp", "bluekeep", "ms12-020"]},
    "mysql": {"tools": ["hydra", "mysql client"], "hint": "Test default creds (root:root); check for public access", "cve_keywords": ["mysql", "mariadb"]},
    "postgresql": {"tools": ["hydra", "psql"], "hint": "Check for default postgres user; test null password", "cve_keywords": ["postgresql"]},
    "telnet": {"tools": ["hydra", "telnet client"], "hint": "Credentials sent in cleartext; try default creds", "cve_keywords": []},
    "redis": {"tools": ["redis-cli"], "hint": "Check for unauthenticated access; can lead to RCE", "cve_keywords": ["redis"]},
    "mongodb": {"tools": ["mongo", "mongosh"], "hint": "Often runs without auth; check for exposed instances", "cve_keywords": ["mongodb"]},
    "rpcbind": {"tools": ["rpcinfo", "nfs-enum"], "hint": "Enumerate NFS exports; check for world-readable shares", "cve_keywords": []},
    "netbios-ssn": {"tools": ["enum4linux-ng", "nbtscan"], "hint": "Same as SMB - enumerate users, shares, groups", "cve_keywords": ["netbios", "smb"]},
    "vnc": {"tools": ["hydra", "vncviewer"], "hint": "Often uses weak or no password", "cve_keywords": ["vnc", "realvnc"]},
    "ldap": {"tools": ["ldapsearch", "windapsearch"], "hint": "Anonymous bind; enumerate users and structure", "cve_keywords": ["ldap", "active directory"]},
}


@dataclass
class AIRecommendation:
    port: int
    service: str
    version: str
    message: str
    recommended_tools: List[str]
    cve_note: Optional[str] = None


def get_ai_recommendations(host: Dict[str, Any]) -> List[AIRecommendation]:
    """
    Process a host's open ports and return AI-style recommendations.
    Acts as Junior Pentest Mentor.
    """
    recommendations: List[AIRecommendation] = []
    ip = host.get("ip", "unknown")

    for port in host.get("ports", []):
        if port.get("state") != "open":
            continue

        port_num = port.get("port", 0)
        service = (port.get("service_name") or "").lower()
        product = (port.get("product") or "")
        version = (port.get("version") or "")
        service_key = service.split("-")[0] if service else ""

        rec = SERVICE_RECOMMENDATIONS.get(service_key) or SERVICE_RECOMMENDATIONS.get(service)

        if rec:
            tools_str = ", ".join(rec["tools"])
            msg = (
                f"I've detected Port {port_num} ({service.upper() or 'unknown'}) "
                f"is open on {ip}."
            )
            if version or product:
                msg += f" Given the version is {product} {version}".strip() + ","
            else:
                msg += " Given the service,"
            msg += f" I recommend running {tools_str} to {rec['hint'].lower()}."

            cve_note = None
            if rec.get("cve_keywords"):
                cve_note = (
                    f"Consider checking CVEs for: {', '.join(rec['cve_keywords'])}. "
                    "Low-hanging fruit may exist."
                )

            recommendations.append(AIRecommendation(
                port=port_num,
                service=service or "unknown",
                version=version or product,
                message=msg,
                recommended_tools=rec["tools"],
                cve_note=cve_note,
            ))
        else:
            msg = (
                f"Port {port_num} ({service or 'unknown'}) is open on {ip}. "
                "No specific recommendation in knowledge base — consider manual enumeration "
                "or running a generic scanner like nmap -sV -sC."
            )
            recommendations.append(AIRecommendation(
                port=port_num,
                service=service or "unknown",
                version=version or product,
                message=msg,
                recommended_tools=["nmap", "nikto", "searchsploit"],
                cve_note="Check CVE databases for the service version.",
            ))

    return recommendations


def recommendations_to_dict(recs: List[AIRecommendation]) -> List[Dict[str, Any]]:
    """Serialize recommendations for API."""
    return [
        {
            "port": r.port,
            "service": r.service,
            "version": r.version,
            "message": r.message,
            "recommended_tools": r.recommended_tools,
            "cve_note": r.cve_note,
        }
        for r in recs
    ]
