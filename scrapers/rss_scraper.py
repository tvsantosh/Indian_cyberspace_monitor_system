"""
RSS feed scraper.
"""

import re
import logging
from datetime import datetime
from typing import List, Optional, Tuple
import feedparser

from scrapers.base_scraper import WebScraper
from models import CyberIncident
from config import Config


class RSSScraper(WebScraper):
    """Scraper for RSS feeds."""

    async def parse_html(self, html: str) -> List[CyberIncident]:
        incidents = []

        try:
            feed = feedparser.parse(html)

            for entry in feed.entries[:20]:
                try:
                    title = entry.get('title', '')
                    description = entry.get('description', '')
                    link = entry.get('link', '')

                    # Parse date
                    published = entry.get('published_parsed') or entry.get('updated_parsed')
                    if published:
                        # BUG FIX: time.struct_time is a tuple; use datetime() not
                        # datetime.fromtimestamp() which expects a numeric Unix timestamp.
                        published_date = datetime(*published[:6])
                    else:
                        published_date = datetime.now()

                    # Check if it's about cybersecurity
                    if self.is_cyber_incident(title + " " + description):
                        incident = self.create_incident(title, description, link, published_date)
                        incidents.append(incident)

                except Exception as e:
                    logging.debug(f"Error parsing RSS entry: {e}")
                    continue

        except Exception as e:
            logging.error(f"Error parsing RSS feed {self.source_name}: {e}")

        return incidents

    def is_cyber_incident(self, text: str) -> bool:
        """Check if text is about cyber incidents."""
        text_lower = text.lower()
        cyber_keywords = ['cyber', 'security', 'hack', 'breach', 'attack', 'malware']
        return any(keyword in text_lower for keyword in cyber_keywords)

    def create_incident(self, title: str, description: str, url: str, published_date: datetime) -> CyberIncident:
        """Create incident from RSS feed."""
        text = title + " " + description
        category, confidence = self.analyze_category(text)
        severity = self.determine_severity(title, description)

        # Extract indicators
        indicators = self.extract_indicators(text)

        # Check if relevant to India
        is_indian = self.is_indian_relevant(text)

        incident_id = CyberIncident.generate_id(title, self.source_name, published_date or datetime.now())

        return CyberIncident(
            id=incident_id,
            title=title[:500],
            description=description[:2000],
            source=self.source_name,
            source_url=url,
            category=category,
            severity=severity,
            confidence=confidence,
            timestamp=datetime.now(),
            published_date=published_date,
            indicators=indicators[:10],
            tags=["rss_feed", "technical", "india" if is_indian else "global"],
            country="IN" if is_indian else "global"
        )

    def analyze_category(self, text: str) -> Tuple[str, float]:
        """Analyze category."""
        text_lower = text.lower()

        for category, keywords in Config.CATEGORIES.items():
            if any(keyword in text_lower for keyword in keywords):
                return category, 0.7

        return "cyber_incident", 0.6

    def extract_indicators(self, text: str) -> List[str]:
        """Extract IOCs."""
        indicators = []

        # CVEs
        cve_pattern = r'CVE-\d{4}-\d{4,7}'
        indicators.extend(re.findall(cve_pattern, text, re.IGNORECASE))

        # IPs
        ip_pattern = r'\b(?:\d{1,3}\.){3}\d{1,3}\b'
        indicators.extend(re.findall(ip_pattern, text))

        return list(set(indicators))

    def is_indian_relevant(self, text: str) -> bool:
        """Check if relevant to India."""
        text_lower = text.lower()
        return any(keyword in text_lower for keyword in Config.INDIAN_KEYWORDS)

    def determine_severity(self, title: str, description: str) -> str:
        """Determine severity."""
        text = (title + " " + description).lower()

        if any(word in text for word in ['critical', 'emergency', '0day']):
            return "critical"
        elif any(word in text for word in ['high', 'exploit', 'attack']):
            return "high"
        else:
            return "medium"