"""
Mock data generator for testing.
"""

import random
from datetime import datetime, timedelta
from typing import List, Dict, Any
from faker import Faker

from models import CyberIncident
from config import Config


class MockIncidentGenerator:
    """Generate mock cyber incidents for testing."""

    def __init__(self):
        self.fake = Faker()
        self.sources = list(Config.NEWS_SOURCES.keys())
        self.categories = list(Config.CATEGORIES.keys())
        self.severities = ["critical", "high", "medium", "low"]

        # Indian organizations
        self.indian_orgs = [
            "State Bank of India", "HDFC Bank", "ICICI Bank", "Axis Bank",
            "Kotak Mahindra Bank", "Yes Bank", "Punjab National Bank",
            "BSNL", "Airtel", "Jio", "Vodafone Idea",
            "Flipkart", "Amazon India", "Myntra", "Snapdeal",
            "Paytm", "PhonePe", "Google Pay", "Ola", "Uber",
            "Zomato", "Swiggy", "IRCTC", "Indian Railways"
        ]

        # Indian cities
        self.indian_cities = [
            "Mumbai", "Delhi", "Bangalore", "Hyderabad", "Chennai",
            "Kolkata", "Pune", "Ahmedabad", "Jaipur", "Lucknow"
        ]

        # Malware names
        self.malware_names = [
            "Emotet", "TrickBot", "Ryuk", "Conti", "LockBit", "REvil",
            "Maze", "DoppelPaymer", "NetWalker", "Clop"
        ]

    def generate_incident(self, is_indian: bool = False) -> CyberIncident:
        """Generate a single mock incident."""
        source = random.choice(self.sources)
        category = random.choice(self.categories)
        severity = random.choice(self.severities)

        # Generate title based on category
        title = self._generate_title(category, is_indian)

        # Generate description
        description = self._generate_description(category, is_indian)

        # Generate timestamp (within last 30 days)
        days_ago = random.randint(0, 30)
        hours_ago = random.randint(0, 23)
        minutes_ago = random.randint(0, 59)
        timestamp = datetime.now() - timedelta(days=days_ago, hours=hours_ago, minutes=minutes_ago)

        # Generate source URL
        url = f"https://example.com/{self.fake.slug()}"

        # Generate affected entities
        affected_entities = []
        if random.random() > 0.3:  # 70% chance to have affected entities
            num_entities = random.randint(1, 3)
            if is_indian:
                affected_entities = random.sample(self.indian_orgs, min(num_entities, len(self.indian_orgs)))
            else:
                affected_entities = [self.fake.company() for _ in range(num_entities)]

        # Generate indicators
        indicators = []
        if random.random() > 0.5:  # 50% chance to have indicators
            num_indicators = random.randint(1, 3)

            # Add CVEs
            if random.random() > 0.7:
                year = random.randint(2018, 2023)
                cve_id = random.randint(1000, 9999)
                indicators.append(f"CVE-{year}-{cve_id}")

            # Add malware names
            if random.random() > 0.5:
                indicators.append(random.choice(self.malware_names))

            # Add IP addresses
            if random.random() > 0.5:
                indicators.append(self.fake.ipv4())

        # Generate tags
        tags = [category, severity]
        if is_indian:
            tags.append("india")
            tags.append("indian_cyberspace")
        else:
            tags.append("global")

        # Add specific tags based on category
        if category == "ransomware":
            tags.append("encryption")
        elif category == "phishing":
            tags.append("credential_theft")

        # Generate incident ID
        incident_id = CyberIncident.generate_id(title, source, timestamp)

        # Determine country
        country = "IN" if is_indian else random.choice(["US", "UK", "DE", "FR", "JP", "AU", "global"])

        # Determine location
        location = ""
        if is_indian:
            location = random.choice(self.indian_cities)
        elif random.random() > 0.7:
            location = self.fake.city()

        # Generate confidence score
        confidence = random.uniform(0.6, 0.95)

        return CyberIncident(
            id=incident_id,
            title=title,
            description=description,
            source=source,
            source_url=url,
            category=category,
            severity=severity,
            confidence=confidence,
            timestamp=timestamp,
            published_date=timestamp - timedelta(hours=random.randint(1, 24)),
            affected_entities=affected_entities,
            indicators=indicators,
            references=[url],
            tags=tags,
            location=location,
            country=country,
            language="en",
            verified=random.random() > 0.8  # 20% chance to be verified
        )

    def _generate_title(self, category: str, is_indian: bool) -> str:
        """Generate incident title based on category."""
        templates = {
            "phishing": [
                "Phishing Campaign Targets {target}",
                "Credential Theft Attack on {target}",
                "Massive Phishing Operation Uncovered"
            ],
            "ransomware": [
                "Ransomware Attack Hits {target}",
                "{malware} Ransomware Targets {target}",
                "Major Ransomware Incident at {target}"
            ],
            "data_breach": [
                "Data Breach Exposes {data_type} of {target}",
                "{target} Suffers Data Leak",
                "Millions of Records Compromised in {target} Breach"
            ],
            "ddos": [
                "DDoS Attack Disrupts {target}",
                "Massive DDoS Attack on {target} Infrastructure",
                "Service Outage at {target} Due to DDoS"
            ],
            "malware": [
                "New {malware} Malware Discovered",
                "{malware} Malware Campaign Active",
                "Sophisticated Malware Attack on {target}"
            ],
            "vulnerability": [
                "Critical Vulnerability in {software}",
                "{cve} Exploited in the Wild",
                "Zero-Day Vulnerability Discovered in {software}"
            ]
        }

        # Default templates if category not found
        default_templates = [
            "Cyber Attack on {target}",
            "Security Incident at {target}",
            "{target} Reports Security Breach"
        ]

        template_list = templates.get(category, default_templates)
        template = random.choice(template_list)

        # Fill template variables
        if is_indian:
            target = random.choice(self.indian_orgs)
        else:
            target = random.choice(["Company", "Organization", "Enterprise"]) if random.random() > 0.5 else self.fake.company()

        malware = random.choice(self.malware_names)
        cve = f"CVE-2023-{random.randint(1000, 9999)}"
        software = random.choice(["Windows", "Linux", "iOS", "Android", "Chrome", "Firefox", "Apache"])
        data_type = random.choice(["User Data", "Personal Information", "Financial Records", "Customer Data"])

        return template.format(
            target=target,
            malware=malware,
            cve=cve,
            software=software,
            data_type=data_type
        )

    def _generate_description(self, category: str, is_indian: bool) -> str:
        """Generate incident description."""
        paragraphs = []

        # First paragraph - what happened
        what_happened = [
            f"A {category.replace('_', ' ')} incident was reported",
            f"Security researchers discovered a {category.replace('_', ' ')} attack",
            f"A major {category.replace('_', ' ')} has been identified"
        ]
        paragraphs.append(random.choice(what_happened) + ".")

        # Second paragraph - impact
        impact_phrases = [
            "The attack resulted in significant disruption to services.",
            "This incident potentially affects millions of users.",
            "Security teams are investigating the full extent of the breach.",
            "The attackers reportedly gained unauthorized access to sensitive systems."
        ]
        paragraphs.append(random.choice(impact_phrases))

        # Third paragraph - response
        response_phrases = [
            "Emergency response teams have been activated to contain the threat.",
            "Security patches have been released to address the vulnerability.",
            "Authorities are working with the affected organization to investigate.",
            "Users are advised to change their passwords and enable two-factor authentication."
        ]
        paragraphs.append(random.choice(response_phrases))

        # Add Indian context if needed
        if is_indian:
            indian_context = [
                "The incident highlights growing cybersecurity challenges in India's digital landscape.",
                "Indian cybersecurity agencies have been notified about the attack.",
                "This incident underscores the importance of strengthening India's cyber defense capabilities."
            ]
            paragraphs.append(random.choice(indian_context))

        return " ".join(paragraphs)

    def generate_incidents(self, count: int, indian_ratio: float = 0.3) -> List[CyberIncident]:
        """Generate multiple mock incidents."""
        incidents = []
        indian_count = int(count * indian_ratio)

        for i in range(count):
            is_indian = i < indian_count
            incidents.append(self.generate_incident(is_indian))

        return incidents


def populate_with_mock_data(incident_manager, count: int = 100):
    """Populate incident manager with mock data for testing."""
    generator = MockIncidentGenerator()
    incidents = generator.generate_incidents(count)

    for incident in incidents:
        incident_manager.add_incident(incident)

    return len(incidents)