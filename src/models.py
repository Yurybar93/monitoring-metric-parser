from enum import Enum
from typing import Any, List, Dict, Optional
from pydantic import BaseModel, Field

class MetricType(str, Enum):
    CPU = "cpu"
    MEMORY = "memory"
    TEMPERATURE = "temperature"
    DISK = "disk"
    NETWORK = "network"

class RawMetric(BaseModel):
    host: str
    metric_type: MetricType
    values: Dict[str, Any]
    tags: Dict[str, Any] = Field(default_factory=dict)

class RawMetricInput(BaseModel):
    collection_timestamp: str
    source: str
    raw_metrics: List[RawMetric]

class HostMapping(BaseModel):
    host_mapping: Dict[str, str]

class Error(BaseModel):
    host: Optional[str] = None
    metric_type: Optional[str] = None
    field: Optional[str] = None
    raw_value: Optional[Any] = None
    reason: str

class Alert(BaseModel):
    aduno_id: str
    type: str
    severity: str
    message: str
    threshold: float

class Metric(BaseModel):
    aduno_id: str
    hostname: str
    type: MetricType
    data: Dict[str, Any]
    alerts: List[Alert] = Field(default_factory=list)
    tags: Dict[str, Any] = Field(default_factory=dict)

class Summary(BaseModel):
    total_raw: int
    processed_ok: int
    errors: int
    alerts_generated: int
    hosts_seen: int

class Output(BaseModel):
    processed_at: str
    source: str
    metrics: List[Metric]
    errors: List[Error]
    alerts: List[Alert]
    summary: Summary



