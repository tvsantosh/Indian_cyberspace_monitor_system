"""
Data models for cyber incidents.
"""

import json
import hashlib
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict, field


@dataclass
class CyberIncident:
    """Cyber incident data model."""
    id: str
    title: str
    description: str
    source: str
    source_url: str
    category: str
    severity: str
    confidence: float
    timestamp: datetime
    published_date: Optional[datetime] = None
    affected_entities: List[str] = field(default_factory=list)
    indicators: List[str] = field(default_factory=list)
    references: List[str] = field(default_factory=list)
    tags: List[str] = field(default_factory=list)
    location: str = ""
    country: str = ""
    language: str = "en"
    verified: bool = False

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        if self.published_date:
            data['published_date'] = self.published_date.isoformat()
        return data

    def to_json(self) -> str:
        """Convert to JSON."""
        return json.dumps(self.to_dict(), indent=2, ensure_ascii=False)

    @classmethod
    def generate_id(cls, title: str, source: str, timestamp: datetime) -> str:
        """Generate unique ID."""
        unique_str = f"{title}_{source}_{timestamp.timestamp():.0f}"
        return hashlib.sha256(unique_str.encode()).hexdigest()[:32]