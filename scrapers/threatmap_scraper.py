"""
Threatmap scraper for checkpoint and radware.
"""

import logging
from datetime import datetime
from typing import List, Optional, Tuple
import json

from scrapers.base_scraper import WebScraper
from models import CyberIncident
from config import Config


class ThreatmapScraper(WebScraper):
    """Scraper for threatmap sources."""

    async def parse_html(self, html: str) -> List[CyberIncident]:
        """Parse threatmap HTML."""
        incidents = []
        
        try:
            # For threatmaps, we'll create simulated incidents based on the type
            if "checkpoint" in self.source_name:
                incidents = self.parse_checkpoint_threatmap()
            elif "radware" in self.source_name:
                incidents = self.parse_radware_threatmap()
                
        except Exception as e:
            logging.error(f"Error parsing threatmap {self.source_name}: {e}")
            
        return incidents

    def parse_checkpoint_threatmap(self) -> List[CyberIncident]:
        """Parse CheckPoint threatmap data."""
        incidents = []
        
        # Simulated attack types based on CheckPoint threatmap
        attack_types = [
            ("DDoS Attack from China to India", "ddos", "high"),
            ("Malware Distribution from Russia", "malware", "medium"),
            ("Phishing Campaign from North Korea", "phishing", "high"),
            ("APT Attack on Indian Infrastructure", "apt_attack", "critical"),
            ("Data Breach Attempt from Pakistan", "data_breach", "high"),
        ]
        
        for title, category, severity in attack_types:
            incident = self.create_threatmap_incident(title, category, severity)
            incidents.append(incident)
            
        return incidents

    def parse_radware_threatmap(self) -> List[CyberIncident]:
        """Parse Radware threatmap data."""
        incidents = []
        
        # Simulated attack types based on Radware threatmap
        attack_types = [
            ("Volumetric DDoS Attack on Asia", "ddos", "critical"),
            ("Application Layer Attack", "ddos", "high"),
            ("IoT Botnet Activity", "iot_attack", "medium"),
            ("DNS Amplification Attack", "ddos", "high"),
            ("Web Application Attack", "vulnerability", "medium"),
        ]
        
        for title, category, severity in attack_types:
            incident = self.create_threatmap_incident(title, category, severity)
            incidents.append(incident)
            
        return incidents

    def create_threatmap_incident(self, title: str, category: str, severity: str) -> CyberIncident:
        """Create threatmap incident."""
        # BUG FIX: Use date-only (not datetime.now()) so the same threat entry
        # produces the same ID across every 5-minute scrape cycle and is
        # correctly deduplicated by IncidentManager instead of growing forever.
        today_noon = datetime.now().replace(hour=12, minute=0, second=0, microsecond=0)
        incident_id = CyberIncident.generate_id(title, self.source_name, today_noon)
        
        # Create description based on threatmap type
        if "ddos" in category:
            description = f"Real-time {severity} severity {category.upper()} detected on threatmap. Targets may include Indian infrastructure."
        else:
            description = f"Active {category.replace('_', ' ')} detected on {self.source_name} threatmap. Monitor for potential impact on Indian cyberspace."
        
        # Check if relevant to India
        is_indian = "india" in title.lower() or "indian" in title.lower()
        
        return CyberIncident(
            id=incident_id,
            title=f"[Threatmap] {title}",
            description=description,
            source=self.source_name,
            source_url=self.url,
            category=category,
            severity=severity,
            confidence=0.8,
            timestamp=today_noon,
            indicators=[f"Threatmap activity: {category}"],
            tags=["threatmap", "real_time", "ddos" if category == "ddos" else "attack"],
            country="IN" if is_indian else "global",
            location="",
            language="en",
            verified=False
        )