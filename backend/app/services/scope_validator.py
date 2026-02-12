"""Scope validation - ensures all targets are within authorized CIDR ranges."""
from ipaddress import ip_address, ip_network
from typing import List, Optional
from netaddr import IPNetwork, IPAddress


class ScopeValidationError(Exception):
    """Raised when an IP is outside the defined scope."""
    pass


class ScopeValidator:
    """Validates that target IPs fall within in-scope CIDR ranges."""

    def __init__(self, cidr_ranges: List[str]):
        """
        Initialize with list of CIDR ranges (e.g., ["192.168.1.0/24", "10.0.0.0/8"]).
        """
        self.networks = []
        for cidr in cidr_ranges:
            cidr = cidr.strip()
            if cidr:
                try:
                    self.networks.append(IPNetwork(cidr))
                except Exception as e:
                    raise ValueError(f"Invalid CIDR range: {cidr} - {e}")

    def is_in_scope(self, ip: str) -> bool:
        """Check if an IP address is within the defined scope."""
        try:
            addr = IPAddress(ip)
            return any(addr in net for net in self.networks)
        except Exception:
            return False

    def validate(self, ip: str) -> None:
        """
        Validate that IP is in scope. Raises ScopeValidationError if not.
        """
        if not self.is_in_scope(ip):
            raise ScopeValidationError(
                f"IP {ip} is outside the defined scope. "
                f"In-scope ranges: {[str(net) for net in self.networks]}"
            )

    def validate_targets(self, targets: List[str]) -> List[str]:
        """
        Validate a list of targets. Returns list of valid IPs.
        Raises ScopeValidationError for any out-of-scope IP.
        """
        invalid = [t for t in targets if not self.is_in_scope(t)]
        if invalid:
            raise ScopeValidationError(
                f"Targets outside scope: {invalid}. "
                f"In-scope: {[str(net) for net in self.networks]}"
            )
        return targets
