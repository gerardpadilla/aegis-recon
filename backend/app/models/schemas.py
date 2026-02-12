"""Pydantic schemas for API."""
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class ScopeConfig(BaseModel):
    cidr_ranges: List[str] = Field(
        ...,
        description="In-scope CIDR ranges, e.g. ['192.168.1.0/24', '10.0.0.0/8']",
        min_length=1,
    )


class ScanImportResponse(BaseModel):
    success: bool
    message: str
    hosts_count: int
    topology_nodes: int
    data: Optional[dict] = None


class AIRecommendationResponse(BaseModel):
    ip: str
    recommendations: List[dict]


class ExportRequest(BaseModel):
    format: str = Field(..., pattern="^(json|csv)$")
    data: dict
