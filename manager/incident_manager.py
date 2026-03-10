# Incident management

"""
Incident manager for handling cyber incidents.
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from collections import defaultdict

from models import CyberIncident
from config import Config


class IncidentManager:
    """Manage cyber incidents."""

    def __init__(self):
        self.incidents: Dict[str, CyberIncident] = {}
        self.incidents_by_category: Dict[str, List[str]] = defaultdict(list)
        self.incidents_by_severity: Dict[str, List[str]] = defaultdict(list)
        self.incidents_by_source: Dict[str, List[str]] = defaultdict(list)
        self.incidents_by_date: Dict[str, List[str]] = defaultdict(list)
        self.latest_timestamp: Optional[datetime] = None
        self.total_scraped = 0

    def add_incident(self, incident: CyberIncident) -> bool:
        """Add incident if not duplicate."""
        # Check for duplicates using title similarity
        if incident.id in self.incidents:
            return False

        # Check for similar incidents by title
        for existing_id, existing_incident in self.incidents.items():
            if existing_incident.title.lower() == incident.title.lower():
                if existing_incident.source == incident.source:
                    # BUG FIX: Same source re-scraped the same article — skip it.
                    return False
                else:
                    # Different source reported same story — log cross-reference only.
                    if incident.source_url not in existing_incident.references:
                        existing_incident.references.append(incident.source_url)
                    return False

        # Add incident
        self.incidents[incident.id] = incident
        self.total_scraped += 1

        # Update indexes
        self.incidents_by_category[incident.category].append(incident.id)
        self.incidents_by_severity[incident.severity].append(incident.id)
        self.incidents_by_source[incident.source].append(incident.id)

        date_key = incident.timestamp.strftime("%Y-%m-%d")
        self.incidents_by_date[date_key].append(incident.id)

        # Update latest timestamp
        if not self.latest_timestamp or incident.timestamp > self.latest_timestamp:
            self.latest_timestamp = incident.timestamp

        # Clean old incidents
        self._clean_old_incidents()

        # Enforce max incidents limit
        if len(self.incidents) > Config.MAX_INCIDENTS:
            self._prune_oldest_incidents()

        return True

    def _clean_old_incidents(self):
        """Remove incidents older than TTL."""
        cutoff = datetime.now() - timedelta(days=Config.INCIDENT_TTL_DAYS)

        to_remove = []
        for incident_id, incident in self.incidents.items():
            if incident.timestamp < cutoff:
                to_remove.append(incident_id)

        for incident_id in to_remove:
            self._remove_incident(incident_id)

    def _prune_oldest_incidents(self):
        """Remove oldest incidents when limit exceeded."""
        sorted_incidents = sorted(
            self.incidents.items(),
            key=lambda x: x[1].timestamp
        )

        to_remove = len(sorted_incidents) - Config.MAX_INCIDENTS
        for incident_id, _ in sorted_incidents[:to_remove]:
            self._remove_incident(incident_id)

    def _remove_incident(self, incident_id: str):
        """Remove incident from all indexes."""
        if incident_id not in self.incidents:
            return

        incident = self.incidents[incident_id]

        # Remove from category index
        if incident_id in self.incidents_by_category[incident.category]:
            self.incidents_by_category[incident.category].remove(incident_id)

        # Remove from severity index
        if incident_id in self.incidents_by_severity[incident.severity]:
            self.incidents_by_severity[incident.severity].remove(incident_id)

        # Remove from source index
        if incident_id in self.incidents_by_source[incident.source]:
            self.incidents_by_source[incident.source].remove(incident_id)

        # Remove from date index
        date_key = incident.timestamp.strftime("%Y-%m-%d")
        if incident_id in self.incidents_by_date[date_key]:
            self.incidents_by_date[date_key].remove(incident_id)

        # Remove from main storage
        del self.incidents[incident_id]

    def get_incident(self, incident_id: str) -> Optional[CyberIncident]:
        """Get incident by ID."""
        return self.incidents.get(incident_id)

    def get_recent_incidents(self, hours: int = 24, limit: int = 50) -> List[CyberIncident]:
        """Get recent incidents."""
        cutoff = datetime.now() - timedelta(hours=hours)

        recent = []
        for incident in self.incidents.values():
            if incident.timestamp >= cutoff:
                recent.append(incident)

        recent.sort(key=lambda x: x.timestamp, reverse=True)
        return recent[:limit]

    def get_incidents_by_category(self, category: str) -> List[CyberIncident]:
        """Get incidents by category."""
        incident_ids = self.incidents_by_category.get(category, [])
        incidents = [self.incidents[iid] for iid in incident_ids if iid in self.incidents]
        return sorted(incidents, key=lambda x: x.timestamp, reverse=True)

    def get_incidents_by_severity(self, severity: str) -> List[CyberIncident]:
        """Get incidents by severity."""
        incident_ids = self.incidents_by_severity.get(severity, [])
        incidents = [self.incidents[iid] for iid in incident_ids if iid in self.incidents]
        return sorted(incidents, key=lambda x: x.timestamp, reverse=True)

    def get_incidents_by_source(self, source: str) -> List[CyberIncident]:
        """Get incidents by source."""
        incident_ids = self.incidents_by_source.get(source, [])
        incidents = [self.incidents[iid] for iid in incident_ids if iid in self.incidents]
        return sorted(incidents, key=lambda x: x.timestamp, reverse=True)

    def get_indian_incidents(self) -> List[CyberIncident]:
        """Get incidents relevant to India."""
        indian_incidents = []
        for incident in self.incidents.values():
            if incident.country == "IN" or "india" in [tag.lower() for tag in incident.tags]:
                indian_incidents.append(incident)

        return sorted(indian_incidents, key=lambda x: x.timestamp, reverse=True)

    def search_incidents(self, query: str) -> List[CyberIncident]:
        """Search incidents."""
        results = []
        query_lower = query.lower()

        for incident in self.incidents.values():
            if (query_lower in incident.title.lower() or
                    query_lower in incident.description.lower() or
                    any(query_lower in entity.lower() for entity in incident.affected_entities) or
                    any(query_lower in tag.lower() for tag in incident.tags)):
                results.append(incident)

        # Sort by relevance (simple scoring)
        results.sort(key=lambda x: self._calculate_relevance(x, query_lower), reverse=True)
        return results[:100]

    def _calculate_relevance(self, incident: CyberIncident, query: str) -> float:
        """Calculate relevance score."""
        score = 0.0

        # Title match
        if query in incident.title.lower():
            score += 3.0

        # Description match
        if query in incident.description.lower():
            score += 1.0

        # Recent incidents get higher score
        hours_old = (datetime.now() - incident.timestamp).total_seconds() / 3600
        if hours_old < 24:
            score += 2.0
        elif hours_old < 168:  # 1 week
            score += 1.0

        return score

    def get_stats(self) -> Dict[str, Any]:
        """Get comprehensive statistics."""
        total = len(self.incidents)

        # Category distribution
        categories = {}
        for category, incident_ids in self.incidents_by_category.items():
            categories[category] = len(incident_ids)

        # Severity distribution
        severities = {}
        for severity, incident_ids in self.incidents_by_severity.items():
            severities[severity] = len(incident_ids)

        # Source distribution
        sources = {}
        for source, incident_ids in self.incidents_by_source.items():
            sources[source] = len(incident_ids)

        # Daily activity (last 7 days)
        daily_activity = {}
        for i in range(7):
            date = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
            daily_activity[date] = len(self.incidents_by_date.get(date, []))

        # Indian vs Global
        indian_count = len(self.get_indian_incidents())

        return {
            "total_incidents": total,
            "total_scraped": self.total_scraped,
            "categories": categories,
            "severities": severities,
            "sources": sources,
            "daily_activity": daily_activity,
            "geographic_distribution": {
                "india": indian_count,
                "global": total - indian_count
            },
            "latest_incident": self.latest_timestamp.isoformat() if self.latest_timestamp else None
        }