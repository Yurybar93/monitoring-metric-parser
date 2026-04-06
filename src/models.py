from enum import Enum
from typing import Any, List, Dict, Optional
from pydantic import BaseModel, Field

class MetricType(str, Enum):
    CPU = "cpu"
    MEMORY = "memory"
    TEMPERATURE = "temperature"
    DISK = "disk"
    NETWORK = "network"

class RawMetrics(BaseModel):
    host: str
    metric_type: MetricType
    values: Dict[str, Any]
    tags: Dict[str, Any] = Field(default_factory=dict)

class RowMetricsInput(BaseModel):
    collections_timestamp: str
    source: str
    raw_metrics: List[RawMetrics]

class HostMapping(BaseModel):
    host_mapping: Dict[str, str]

class Errors(BaseModel):
    host: Optional[str] = None
    metric_type: Optional[str] = None
    field: Optional[str] = None
    raw_value: Optional[Any] = None
    reason: str

class Alerts(BaseModel):
    aduno_id: str
    type: str
    severity: str
    message: str
    threshold: float

class Metrics(BaseModel):
    aduno_id: str
    hostname: str
    type: MetricType
    data: Dict[str, Any]
    alerts: List[Alerts] = Field(default_factory=list)
    tags: Dict[str, Any] = Field(default_factory=dict)

class SummaryModel(BaseModel):
    total_raw: int
    processed_ok: int
    errors: int
    alerts_generated: int
    hosts_seen: int

class OutputModel(BaseModel):
    processed_at: str
    source: str
    metrics: List[Metrics]
    errors: List[Errors]
    alerts: List[Alerts]
    summary: SummaryModel



