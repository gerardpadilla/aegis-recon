"""Export findings to JSON and CSV formats."""
import json
import csv
from io import StringIO
from typing import List, Dict, Any
from datetime import datetime


def export_to_json(scan_data: Dict[str, Any]) -> str:
    """Export scan data to JSON string."""
    export = {
        "exported_at": datetime.utcnow().isoformat() + "Z",
        "tool": "Aegis-Recon",
        "version": "2.0",
        **scan_data,
    }
    return json.dumps(export, indent=2)


def export_to_csv(scan_data: Dict[str, Any]) -> str:
    """
    Export hosts and ports to flat CSV for spreadsheet analysis.
    One row per port (hosts with multiple ports get multiple rows).
    """
    output = StringIO()
    writer = csv.writer(output)

    # Header
    writer.writerow([
        "ip", "hostname", "state", "os_name",
        "port", "protocol", "port_state", "service_name",
        "product", "version", "extra_info"
    ])

    hosts = scan_data.get("hosts", [])
    for host in hosts:
        ports = host.get("ports", [])
        if not ports:
            writer.writerow([
                host.get("ip", ""),
                host.get("hostname", ""),
                host.get("state", ""),
                host.get("os_name", ""),
                "", "", "", "", "", "", ""
            ])
        else:
            for p in ports:
                writer.writerow([
                    host.get("ip", ""),
                    host.get("hostname", ""),
                    host.get("state", ""),
                    host.get("os_name", ""),
                    p.get("port", ""),
                    p.get("protocol", ""),
                    p.get("state", ""),
                    p.get("service_name", ""),
                    p.get("product", ""),
                    p.get("version", ""),
                    p.get("extra_info", ""),
                ])

    return output.getvalue()


def export_assets_table(assets: List[Dict[str, Any]]) -> str:
    """Export asset table (subdomains, IPs, emails) to CSV."""
    if not assets:
        return ""

    output = StringIO()
    fieldnames = list(assets[0].keys()) if assets else []
    writer = csv.DictWriter(output, fieldnames=fieldnames, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(assets)
    return output.getvalue()
