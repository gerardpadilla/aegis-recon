"""
Process Manager - Tracks and terminates running scan subprocesses.
Enables the Safety Kill Switch.
"""
import os
import signal
import asyncio
from typing import Dict, Set
from dataclasses import dataclass, field


@dataclass
class ScanProcess:
    pid: int
    target: str
    scan_type: str
    started_at: str


class ProcessManager:
    """Manages Python subprocesses for scans. Supports kill-all."""

    def __init__(self):
        self._processes: Dict[int, ScanProcess] = {}
        self._lock = asyncio.Lock()

    async def register(self, pid: int, target: str, scan_type: str, started_at: str) -> None:
        async with self._lock:
            self._processes[pid] = ScanProcess(
                pid=pid, target=target, scan_type=scan_type, started_at=started_at
            )

    async def unregister(self, pid: int) -> None:
        async with self._lock:
            self._processes.pop(pid, None)

    async def kill_all(self) -> Dict[str, any]:
        """
        Kill all registered processes. Returns count and any errors.
        """
        killed = 0
        errors = []

        async with self._lock:
            pids = list(self._processes.keys())
            for pid in pids:
                try:
                    os.kill(pid, signal.SIGTERM)
                    killed += 1
                except ProcessLookupError:
                    pass  # Already dead
                except Exception as e:
                    errors.append(f"PID {pid}: {e}")
                finally:
                    self._processes.pop(pid, None)

        return {"killed": killed, "errors": errors}

    async def list_processes(self) -> list:
        async with self._lock:
            return [
                {
                    "pid": p.pid,
                    "target": p.target,
                    "scan_type": p.scan_type,
                    "started_at": p.started_at,
                }
                for p in self._processes.values()
            ]


# Singleton
process_manager = ProcessManager()
