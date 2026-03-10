
"""
The Hacker News scraper.
"""

import re
import logging
from datetime import datetime
from typing import List, Optional, Tuple
from urllib.parse import urljoin
from bs4 import BeautifulSoup

from scrapers.base_scraper import WebScraper
from models import CyberIncident
from config import Config


class TheHackerNewsScraper(WebScraper):
    """Scraper for The Hacker News."""

    async def parse_html(self, html: str) -> List[CyberIncident]:
        incidents = []
        soup = BeautifulSoup(html, 'html.parser')

        # Find articles
        articles = soup.find_all('div', class_='body-post') or soup.find_all('div', class_='clear')

        for article in articles[:15]:
            try:
                # Extract title
                title_elem = article.find('h2', class_='home-title')
                if not title_elem:
                    continue
                title = title_elem.get_text(strip=True)

                # Extract link
                link_elem = article.find('a')
                if not link_elem or not link_elem.get('href'):
                    continue
                link = urljoin(self.url, link_elem['href'])

                # Extract description
                desc_elem = article.find('div', class_='home-desc')
                description = desc_elem.get_text(strip=True) if desc_elem else ""

                # Extract date
                date_elem = article.find('div', class_='item-label')
                date_str = date_elem.get_text(strip=True) if date_elem else ""
                published_date = self.parse_date(date_str)

                # Create incident
                incident = self.create_incident(title, description, link, published_date)
                incidents.append(incident)

            except Exception as e:
                logging.debug(f"Error parsing The Hacker News article: {e}")
                continue

        return incidents

    def parse_date(self, date_str: str) -> Optional[datetime]:
        """Parse The Hacker News date format."""
        try:
            # Format: "December 15, 2023"
            return datetime.strptime(date_str.strip(), '%B %d, %Y')
        except:
            return datetime.now()

    def create_incident(self, title: str, description: str, url: str, published_date: datetime) -> CyberIncident:
        """Create incident from The Hacker News article."""
        # Analyze content
        text = title + " " + description
        category, confidence = self.analyze_category(text)
        severity = self.determine_severity(title, description)

        # Check for CVEs and other indicators
        indicators = self.extract_indicators(text)

        incident_id = CyberIncident.generate_id(title, self.source_name, published_date or datetime.now())

        # Check if relevant to India
        is_indian = self.is_indian_relevant(text)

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
            tags=["technical", "threat_intelligence", "india" if is_indian else "global"],
            country="IN" if is_indian else "global"
        )

    def analyze_category(self, text: str) -> Tuple[str, float]:
        """Analyze text for technical category."""
        text_lower = text.lower()

        if "cve-" in text_lower or "vulnerability" in text_lower:
            return "vulnerability", 0.8
        elif "ransomware" in text_lower:
            return "ransomware", 0.85
        elif "malware" in text_lower:
            return "malware", 0.8
        elif "phishing" in text_lower:
            return "phishing", 0.75
        elif "ddos" in text_lower:
            return "ddos", 0.7

        # Check all categories
        for category, keywords in Config.CATEGORIES.items():
            if any(keyword in text_lower for keyword in keywords):
                return category, 0.7

        return "cyber_incident", 0.6

    def extract_indicators(self, text: str) -> List[str]:
        """Extract IOCs from text."""
        indicators = []

        # CVEs
        cve_pattern = r'CVE-\d{4}-\d{4,7}'
        indicators.extend(re.findall(cve_pattern, text, re.IGNORECASE))

        # IP addresses
        ip_pattern = r'\b(?:\d{1,3}\.){3}\d{1,3}\b'
        indicators.extend(re.findall(ip_pattern, text))

        # Domains
        domain_pattern = r'\b(?:[a-zA-Z0-9](?:[a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?\.)+[a-zA-Z]{2,}\b'
        indicators.extend(re.findall(domain_pattern, text))

        # Malware names
        malware_names = ['emotet', 'trickbot', 'ryuk', 'conti', 'lockbit', 'revil']
        text_lower = text.lower()
        for malware in malware_names:
            if malware in text_lower:
                indicators.append(malware.title())

        return list(set(indicators))

    def is_indian_relevant(self, text: str) -> bool:
        """Check if relevant to India."""
        text_lower = text.lower()
        return any(keyword in text_lower for keyword in Config.INDIAN_KEYWORDS)

    def determine_severity(self, title: str, description: str) -> str:
        """Determine severity."""
        text = (title + " " + description).lower()

        if any(word in text for word in ['critical', 'emergency', 'severe', '0day', 'zero-day']):
            return "critical"
        elif any(word in text for word in ['high', 'exploit', 'attack', 'breach']):
            return "high"
        else:
            return "medium"