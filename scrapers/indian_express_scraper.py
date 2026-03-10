"""
Indian Express cybercrime news scraper.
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


class IndianExpressScraper(WebScraper):
    """Scraper for Indian Express cybercrime news."""

    async def parse_html(self, html: str) -> List[CyberIncident]:
        incidents = []
        soup = BeautifulSoup(html, 'html.parser')

        try:
            # Find articles - adjust selectors based on actual HTML structure
            articles = soup.find_all('article') or soup.find_all('div', class_='article')
            
            if not articles:
                # Try alternative selectors
                articles = soup.find_all('h3')  # Often headlines contain links
                
            for article in articles[:15]:  # Limit to 15 articles
                try:
                    # Extract title and link
                    title_elem = article.find('a')
                    if not title_elem:
                        continue
                        
                    title = title_elem.get_text(strip=True)
                    link = title_elem.get('href')
                    
                    if not link:
                        continue
                        
                    # Make absolute URL
                    link = urljoin(self.url, link)
                    
                    # Extract description/summary
                    desc_elem = article.find('p') or article.find_next('p')
                    description = desc_elem.get_text(strip=True) if desc_elem else ""
                    
                    # Check if it's about cybercrime
                    if self.is_cyber_incident(title + " " + description):
                        incident = self.create_incident(title, description, link, datetime.now())
                        incidents.append(incident)
                        
                except Exception as e:
                    logging.debug(f"Error parsing Indian Express article: {e}")
                    continue
                    
        except Exception as e:
            logging.error(f"Error parsing Indian Express HTML: {e}")
            
        return incidents

    def is_cyber_incident(self, text: str) -> bool:
        """Check if text is about cyber incidents."""
        text_lower = text.lower()
        cyber_keywords = [
            'cyber', 'hack', 'breach', 'attack', 'malware', 'ransomware',
            'phishing', 'data leak', 'security', 'vulnerability', 'ddos',
            'cybercrime', 'online fraud', 'digital crime', 'hacking'
        ]
        return any(keyword in text_lower for keyword in cyber_keywords)

    def create_incident(self, title: str, description: str, url: str, published_date: datetime) -> CyberIncident:
        """Create incident from Indian Express article."""
        text = title + " " + description
        
        # Analyze content
        category, confidence = self.analyze_category(text)
        severity = self.determine_severity(title, description)
        
        # Extract affected entities
        affected_entities = self.extract_entities(text)
        
        # Check Indian relevance (always true for Indian Express)
        is_indian = True
        
        incident_id = CyberIncident.generate_id(title, self.source_name, published_date)
        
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
            tags=["india", "indian_media", "cybercrime"],
            country="IN",
            location=self.extract_location(text),
            language="en",
            verified=True
        )

    def analyze_category(self, text: str) -> Tuple[str, float]:
        """Analyze text to determine category."""
        text_lower = text.lower()
        
        # Check for specific Indian cybercrime patterns
        if any(word in text_lower for word in ['online fraud', 'digital fraud', 'upi fraud']):
            return "cyber_fraud", 0.9
        elif 'phishing' in text_lower:
            return "phishing", 0.85
        elif any(word in text_lower for word in ['data breach', 'data leak']):
            return "data_breach", 0.8
        elif any(word in text_lower for word in ['ransomware', 'encryption']):
            return "ransomware", 0.8
        elif 'cybercrime' in text_lower:
            return "cyber_fraud", 0.7
            
        # Check config categories
        for category, keywords in Config.CATEGORIES.items():
            if any(keyword in text_lower for keyword in keywords):
                return category, 0.7
                
        return "cyber_incident", 0.6

    def determine_severity(self, title: str, description: str) -> str:
        """Determine incident severity."""
        text = (title + " " + description).lower()
        
        if any(word in text for word in ['major', 'critical', 'emergency', 'arrest']):
            return "high"
        elif any(word in text for word in ['warning', 'alert', 'caution']):
            return "medium"
        else:
            return "low"

    def extract_entities(self, text: str) -> List[str]:
        """Extract affected entities."""
        entities = []
        text_lower = text.lower()
        
        # Indian banks and organizations
        indian_entities = [
            "state bank of india", "sbi", "hdfc bank", "icici bank",
            "axis bank", "kotak mahindra", "yes bank", "pnb",
            "paytm", "phonepe", "google pay", "bhim",
            "airtel", "jio", "vodafone", "bsnl",
            "flipkart", "amazon india", "myntra", "zomato", "swiggy"
        ]
        
        for entity in indian_entities:
            if entity in text_lower:
                entities.append(entity.title())
                
        return entities

    def extract_location(self, text: str) -> str:
        """Extract location from text."""
        indian_cities = [
            "mumbai", "delhi", "bangalore", "hyderabad", "chennai",
            "kolkata", "pune", "ahmedabad", "jaipur", "lucknow",
            "chandigarh", "bhopal", "patna", "guwahati", "kochi"
        ]
        
        text_lower = text.lower()
        for city in indian_cities:
            if city in text_lower:
                return city.title()
                
        # Try to extract state names
        indian_states = [
            "maharashtra", "delhi", "karnataka", "tamil nadu", "west bengal",
            "gujarat", "rajasthan", "uttar pradesh", "bihar", "assam"
        ]
        
        for state in indian_states:
            if state in text_lower:
                return state.title()
                
        return "India"
    
    
    
    
    
#"import requests; print(requests.get('http://127.0.0.1:8000').status_code)"  200