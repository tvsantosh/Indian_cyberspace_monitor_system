"""
Reuters cybersecurity news scraper.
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


class ReutersScraper(WebScraper):
    """Scraper for Reuters cybersecurity news."""

    async def scrape(self, session):
        """Override scrape method to add Reuters-specific headers."""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.9',
                'Accept-Encoding': 'gzip, deflate, br',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1',
                'Sec-Fetch-Dest': 'document',
                'Sec-Fetch-Mode': 'navigate',
                'Sec-Fetch-Site': 'none',
                'Sec-Fetch-User': '?1',
                'Cache-Control': 'max-age=0',
                'Referer': 'https://www.google.com/'
            }

            async with session.get(self.url, headers=headers, ssl=False, timeout=Config.SCRAPE_TIMEOUT) as response:
                if response.status != 200:
                    self.error_count += 1
                    logging.warning(f"HTTP {response.status} from {self.source_name}")
                    return []

                html = await response.text()
                incidents = await self.parse_html(html)

                self.last_scraped = datetime.now()
                self.success_count += 1

                logging.info(f"Scraped {len(incidents)} incidents from {self.source_name}")
                return incidents

        except Exception as e:
            self.error_count += 1
            logging.error(f"Error scraping {self.source_name}: {e}")
            return []

    async def parse_html(self, html: str) -> List[CyberIncident]:
        incidents = []
        soup = BeautifulSoup(html, 'html.parser')

        # Find Reuters articles - try multiple selectors
        articles = []
        
        # Try different selectors for Reuters
        selectors = [
            'article[data-testid="MediaStoryCard"]',
            'div[data-testid="MediaStoryCard"]',
            'article',
            'div.story-content',
            'h3 a'  # Headline links
        ]
        
        for selector in selectors:
            found = soup.select(selector)
            if found:
                articles = found[:25]  # Limit to 15 articles
                break

        for article in articles:
            try:
                # Extract title
                title_elem = article.find(['h3', 'h2', 'h1', 'a'])
                if not title_elem:
                    continue
                    
                title = title_elem.get_text(strip=True)
                
                # Check if it's about cybersecurity
                if not self.is_cybersecurity(title):
                    continue

                # Extract link
                link_elem = article.find('a')
                if not link_elem or not link_elem.get('href'):
                    # If article itself is a link
                    if article.name == 'a' and article.get('href'):
                        link = article['href']
                    else:
                        continue
                else:
                    link = link_elem['href']
                    
                # Handle relative URLs
                if not link.startswith('http'):
                    link = urljoin('https://www.reuters.com', link)

                # Extract description
                desc_elem = article.find('p')
                description = desc_elem.get_text(strip=True) if desc_elem else ""

                # Extract date - try multiple locations
                date_elem = article.find('time')
                date_str = ""
                if date_elem:
                    date_str = date_elem.get('datetime') or date_elem.get_text(strip=True)
                    
                published_date = self.parse_date(date_str)

                # Create incident
                incident = self.create_incident(title, description, link, published_date)
                incidents.append(incident)

            except Exception as e:
                logging.debug(f"Error parsing Reuters article: {e}")
                continue

        return incidents

    def is_cybersecurity(self, title: str) -> bool:
        """Check if title is about cybersecurity."""
        if not title:
            return False
            
        title_lower = title.lower()
        
        cyber_keywords = [
            'cyber', 'hack', 'breach', 'attack', 'malware', 'ransomware',
            'phishing', 'data leak', 'security', 'vulnerability', 'ddos',
            'espionage', 'spy', 'zero-day', 'cve', 'exploit', 'intrusion',
            'hacker'
        ]
        
        return any(keyword in title_lower for keyword in cyber_keywords)

    def parse_date(self, date_str: str) -> Optional[datetime]:
        """Parse Reuters date format."""
        if not date_str:
            return datetime.now()
        
        try:
            # Format: "2023-12-15T10:30:00Z"
            if 'T' in date_str and 'Z' in date_str:
                return datetime.fromisoformat(date_str.replace('Z', '+00:00'))
            # Format: "December 15, 2023"
            elif ',' in date_str:
                return datetime.strptime(date_str.strip(), '%B %d, %Y')
            else:
                return datetime.now()
        except ValueError:
            try:
                # Try other formats
                return datetime.strptime(date_str, '%Y-%m-%d %H:%M:%S')
            except:
                return datetime.now()

    def create_incident(self, title: str, description: str, url: str, published_date: datetime) -> CyberIncident:
        """Create incident from Reuters article."""
        # Combine title and description for analysis
        text = title + " " + description
        
        # Analyze content
        category, confidence = self.analyze_category(text)
        severity = self.determine_severity(title, description)
        
        # Extract affected entities
        affected_entities = self.extract_entities(text)
        
        # Extract indicators
        indicators = self.extract_indicators(text)
        
        # Check for Indian relevance
        is_indian = self.is_indian_relevant(text)
        
        # Generate incident ID
        incident_id = CyberIncident.generate_id(title, self.source_name, published_date or datetime.now())
        
        # Create tags
        tags = ["reuters", "news_wire", "business"]
        if is_indian:
            tags.append("india")
        
        # Add category-specific tags
        if category in ["ransomware", "malware"]:
            tags.append("malware_analysis")
        elif category in ["vulnerability", "zero_day"]:
            tags.append("technical")
        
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
            indicators=indicators[:10],
            references=[url],
            tags=tags,
            location=self.extract_location(text) if is_indian else "",
            country="IN" if is_indian else "global",
            language="en",
            verified=True  # Reuters is a reputable source
        )

    def analyze_category(self, text: str) -> Tuple[str, float]:
        """Analyze text to determine category."""
        text_lower = text.lower()
        
        # Check for specific categories
        if "ransomware" in text_lower:
            return "ransomware", 0.85
        elif "phishing" in text_lower:
            return "phishing", 0.8
        elif "data breach" in text_lower or "data leak" in text_lower:
            return "data_breach", 0.85
        elif "ddos" in text_lower:
            return "ddos", 0.8
        elif "vulnerability" in text_lower or "cve-" in text_lower:
            return "vulnerability", 0.8
        elif "malware" in text_lower:
            return "malware", 0.75
        elif "zero-day" in text_lower or "0day" in text_lower:
            return "zero_day", 0.9
        elif "state-sponsored" in text_lower or "nation-state" in text_lower:
            return "apt_attack", 0.85
        
        # Check config categories
        for category, keywords in Config.CATEGORIES.items():
            if any(keyword in text_lower for keyword in keywords):
                return category, 0.7
        
        return "cyber_incident", 0.6

    def determine_severity(self, title: str, description: str) -> str:
        """Determine incident severity."""
        text = (title + " " + description).lower()
        
        # Critical keywords
        critical_words = ['critical', 'emergency', 'severe', 'catastrophic', 'massive']
        if any(word in text for word in critical_words):
            return "critical"
        
        # High severity keywords
        high_words = ['high', 'major', 'significant', 'attack', 'breach', 'hacked', 'compromised']
        if any(word in text for word in high_words):
            return "high"
        
        # Medium severity keywords
        medium_words = ['medium', 'moderate', 'alert', 'warning', 'advisory']
        if any(word in text for word in medium_words):
            return "medium"
        
        return "low"

    def extract_entities(self, text: str) -> List[str]:
        """Extract affected entities from text."""
        entities = []
        
        # Common company patterns
        patterns = [
            r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+(?:Inc\.|Corp\.|Corporation|Company|Ltd\.|Limited)\b',
            r'\b(?:Microsoft|Google|Apple|Amazon|Facebook|Twitter|IBM|Oracle|SAP)\b',
            r'\b(?:JPMorgan|Bank of America|Wells Fargo|Citigroup|Goldman Sachs)\b'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text)
            entities.extend(matches)
        
        return list(set(entities))

    def extract_indicators(self, text: str) -> List[str]:
        """Extract IOCs from text."""
        indicators = []
        
        # CVEs
        cve_pattern = r'CVE-\d{4}-\d{4,7}'
        indicators.extend(re.findall(cve_pattern, text, re.IGNORECASE))
        
        # Malware names
        malware_names = [
            'emotet', 'trickbot', 'ryuk', 'conti', 'lockbit', 'revil',
            'wannacry', 'notpetya', 'mirai', 'stuxnet'
        ]
        
        text_lower = text.lower()
        for malware in malware_names:
            if malware in text_lower:
                indicators.append(malware.title())
        
        return list(set(indicators))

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