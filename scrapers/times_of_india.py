"""
Times of India scraper.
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


class TimesOfIndiaScraper(WebScraper):
    """Scraper for Times of India cybersecurity news."""

    async def parse_html(self, html: str) -> List[CyberIncident]:
        incidents = []
        soup = BeautifulSoup(html, 'html.parser')

        # Find news articles
        articles = soup.find_all('div', class_='uwU81') or soup.find_all('div', class_='fHv_i')

        for article in articles[:20]:  # Limit to 20 articles
            try:
                # Extract title
                title_elem = article.find('div', class_='fHv_i') or article.find('h3')
                if not title_elem:
                    continue
                title = title_elem.get_text(strip=True)

                # Extract link
                link_elem = article.find('a')
                if not link_elem or not link_elem.get('href'):
                    continue
                link = urljoin(self.url, link_elem['href'])

                # Extract description
                desc_elem = article.find('p') or article.find('div', class_='ga-headlines')
                description = desc_elem.get_text(strip=True) if desc_elem else ""

                # Extract date
                date_elem = article.find('span', class_='ZsVBe')
                date_str = date_elem.get_text(strip=True) if date_elem else ""
                published_date = self.parse_date(date_str)

                # Create incident
                if self.is_cyber_incident(title + " " + description):
                    incident = self.create_incident(
                        title, description, link, published_date
                    )
                    incidents.append(incident)

            except Exception as e:
                logging.debug(f"Error parsing Times of India article: {e}")
                continue

        return incidents

    def parse_date(self, date_str: str) -> Optional[datetime]:
        """Parse Times of India date format."""
        try:
            # Remove timezone info if present
            date_str = date_str.split(' IST')[0].split(' GMT')[0]
            return datetime.strptime(date_str, '%b %d, %Y, %H:%M')
        except:
            return datetime.now()

    def is_cyber_incident(self, text: str) -> bool:
        """Check if text is about cyber incidents."""
        text_lower = text.lower()
        cyber_keywords = [
            'cyber', 'hack', 'breach', 'attack', 'malware', 'ransomware',
            'phishing', 'data leak', 'security', 'vulnerability', 'ddos'
        ]
        return any(keyword in text_lower for keyword in cyber_keywords)

    def create_incident(self, title: str, description: str, url: str, published_date: datetime) -> CyberIncident:
        """Create incident from scraped data."""
        # Analyze content
        category, confidence = self.analyze_category(title + " " + description)
        severity = self.determine_severity(title, description)
        affected_entities = self.extract_entities(title + " " + description)

        # Check Indian relevance
        is_indian = self.is_indian_relevant(title + " " + description)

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
            affected_entities=affected_entities[:5],
            tags=["india" if is_indian else "global", "news_article"],
            country="IN" if is_indian else "global",
            location=self.extract_location(title + " " + description) if is_indian else ""
        )

    def analyze_category(self, text: str) -> Tuple[str, float]:
        """Analyze text to determine category."""
        text_lower = text.lower()
        max_matches = 0
        best_category = "cyber_incident"

        for category, keywords in Config.CATEGORIES.items():
            matches = sum(1 for keyword in keywords if keyword in text_lower)
            if matches > max_matches:
                max_matches = matches
                best_category = category

        confidence = min(0.3 + (max_matches * 0.2), 0.9)
        return best_category, confidence

    def determine_severity(self, title: str, description: str) -> str:
        """Determine incident severity."""
        text = (title + " " + description).lower()

        if any(word in text for word in ['critical', 'emergency', 'severe', 'major breach']):
            return "critical"
        elif any(word in text for word in ['high', 'significant', 'attack', 'hacked']):
            return "high"
        elif any(word in text for word in ['medium', 'moderate', 'alert']):
            return "medium"
        else:
            return "low"

    def extract_entities(self, text: str) -> List[str]:
        """Extract affected entities."""
        entities = []
        text_lower = text.lower()

        # Indian organizations
        indian_orgs = [
            "state bank of india", "sbi", "hdfc bank", "icici bank",
            "axis bank", "kotak mahindra", "yes bank", "pnb",
            "bsnl", "airtel", "jio", "vodafone idea",
            "flipkart", "amazon india", "myntra", "snapdeal",
            "paytm", "phonepe", "google pay", "ola", "uber",
            "zomato", "swiggy", "irctc", "indian railways"
        ]

        for org in indian_orgs:
            if org in text_lower:
                entities.append(org.title())

        # Extract company names using regex
        company_pattern = r'\b(?:[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+(?:Bank|Corporation|Limited|Ltd\.|Inc\.)\b'
        entities.extend(re.findall(company_pattern, text))

        return list(set(entities))

    def is_indian_relevant(self, text: str) -> bool:
        """Check if text is relevant to India."""
        text_lower = text.lower()
        return any(keyword in text_lower for keyword in Config.INDIAN_KEYWORDS)

    def extract_location(self, text: str) -> str:
        """Extract location from text."""
        indian_cities = [
            "mumbai", "delhi", "bangalore", "hyderabad", "chennai",
            "kolkata", "pune", "ahmedabad", "jaipur", "lucknow"
        ]

        text_lower = text.lower()
        for city in indian_cities:
            if city in text_lower:
                return city.title()

        return ""