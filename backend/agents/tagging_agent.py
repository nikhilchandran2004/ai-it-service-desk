"""
Auto-Tagging Agent
Extracts metadata and tags from ticket text using regex and pattern matching
Identifies systems, error codes, locations, users, and other structured information
"""

import re
from typing import Dict, List, Set


class TaggingAgent:
    """
    Extracts structured metadata from unstructured ticket text
    Uses regex patterns and keyword matching
    """
    
    # Common IT systems and applications
    SYSTEMS = {
        # Microsoft Products
        "outlook", "excel", "word", "powerpoint", "teams", "onedrive", "sharepoint",
        "office 365", "o365", "microsoft 365", "m365", "azure", "active directory",
        
        # Communication
        "zoom", "slack", "skype", "webex", "google meet",
        
        # Browsers
        "chrome", "firefox", "edge", "safari", "internet explorer",
        
        # Network/VPN
        "vpn", "cisco", "anyconnect", "fortigate", "palo alto", "wifi", "ethernet",
        
        # Enterprise Software
        "sap", "salesforce", "oracle", "workday", "servicenow", "jira", "confluence",
        
        # Hardware
        "laptop", "desktop", "monitor", "printer", "scanner", "keyboard", "mouse",
        "docking station", "headset", "webcam", "iphone", "android",
        
        # Operating Systems
        "windows", "macos", "linux", "ubuntu", "ios", "android"
    }
    
    # Error code patterns
    ERROR_PATTERNS = [
        r'error\s*[:#]?\s*(\w+)',
        r'code\s*[:#]?\s*(\w+)',
        r'0x[0-9a-fA-F]+',
        r'ERR_\w+',
        r'\b\d{3,4}\b',  # HTTP status codes, etc.
    ]
    
    # Location patterns
    LOCATION_PATTERNS = [
        r'building\s+[A-Z0-9]+',
        r'floor\s+\d+',
        r'room\s+\d+',
        r'office\s+\d+',
        r'conference\s+room\s+\w+',
        r'desk\s+\d+'
    ]
    
    # Deadline/urgency patterns
    DEADLINE_PATTERNS = [
        r'by\s+(?:eod|end\s+of\s+day|today|tomorrow)',
        r'before\s+\d{1,2}(?:am|pm)',
        r'meeting\s+(?:at|in)\s+\d{1,2}(?:am|pm)?',
        r'deadline\s+(?:is|:)?\s*\w+',
        r'asap',
        r'urgent',
        r'immediately'
    ]
    
    # Impact indicators
    IMPACT_KEYWORDS = {
        "high": [
            "all users", "entire team", "whole department", "everyone",
            "production", "business critical", "revenue impact", "customer facing",
            "cannot work", "blocking", "down", "outage"
        ],
        "medium": [
            "multiple users", "several people", "team", "department",
            "affecting work", "slowing down", "degraded performance"
        ],
        "low": [
            "just me", "only me", "single user", "one person",
            "minor issue", "cosmetic", "nice to have"
        ]
    }

    def __init__(self):
        pass

    def _extract_systems(self, text: str) -> List[str]:
        """Extract mentioned IT systems and applications"""
        text_lower = text.lower()
        found_systems = []
        
        for system in self.SYSTEMS:
            if system in text_lower:
                # Capitalize properly
                found_systems.append(system.title())
        
        # Remove duplicates and sort
        return sorted(list(set(found_systems)))

    def _extract_error_codes(self, text: str) -> List[str]:
        """Extract error codes and error messages"""
        error_codes = []
        
        for pattern in self.ERROR_PATTERNS:
            matches = re.findall(pattern, text, re.IGNORECASE)
            error_codes.extend(matches)
        
        # Remove duplicates and clean up
        return sorted(list(set([code.strip() for code in error_codes if code.strip()])))

    def _extract_locations(self, text: str) -> List[str]:
        """Extract physical locations mentioned"""
        locations = []
        
        for pattern in self.LOCATION_PATTERNS:
            matches = re.findall(pattern, text, re.IGNORECASE)
            locations.extend(matches)
        
        return sorted(list(set([loc.strip() for loc in locations])))

    def _extract_deadlines(self, text: str) -> List[str]:
        """Extract deadline and urgency mentions"""
        deadlines = []
        
        for pattern in self.DEADLINE_PATTERNS:
            matches = re.findall(pattern, text, re.IGNORECASE)
            deadlines.extend(matches)
        
        return sorted(list(set([dl.strip() for dl in deadlines])))

    def _extract_emails(self, text: str) -> List[str]:
        """Extract email addresses"""
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, text)
        return sorted(list(set(emails)))

    def _extract_phone_numbers(self, text: str) -> List[str]:
        """Extract phone numbers"""
        phone_pattern = r'\b(?:\+?1[-.]?)?\(?([0-9]{3})\)?[-.]?([0-9]{3})[-.]?([0-9]{4})\b'
        phones = re.findall(phone_pattern, text)
        formatted_phones = [f"({area})-{prefix}-{line}" for area, prefix, line in phones]
        return sorted(list(set(formatted_phones)))

    def _extract_ip_addresses(self, text: str) -> List[str]:
        """Extract IP addresses"""
        ip_pattern = r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b'
        ips = re.findall(ip_pattern, text)
        return sorted(list(set(ips)))

    def _detect_impact_level(self, text: str) -> str:
        """Detect impact level based on keywords"""
        text_lower = text.lower()
        
        high_count = sum(1 for kw in self.IMPACT_KEYWORDS["high"] if kw in text_lower)
        medium_count = sum(1 for kw in self.IMPACT_KEYWORDS["medium"] if kw in text_lower)
        low_count = sum(1 for kw in self.IMPACT_KEYWORDS["low"] if kw in text_lower)
        
        if high_count >= 1:
            return "High"
        elif medium_count >= 1:
            return "Medium"
        elif low_count >= 1:
            return "Low"
        else:
            return "Unknown"

    def _detect_ticket_type(self, text: str) -> str:
        """Detect ticket type (incident, request, question, etc.)"""
        text_lower = text.lower()
        
        # Incident indicators
        incident_keywords = ["broken", "not working", "error", "failed", "down", "outage", "cannot"]
        # Request indicators
        request_keywords = ["need", "request", "can i have", "please provide", "install", "setup"]
        # Question indicators
        question_keywords = ["how do i", "how to", "what is", "where is", "can you explain"]
        # Change indicators
        change_keywords = ["change", "update", "modify", "upgrade", "migrate"]
        
        incident_count = sum(1 for kw in incident_keywords if kw in text_lower)
        request_count = sum(1 for kw in request_keywords if kw in text_lower)
        question_count = sum(1 for kw in question_keywords if kw in text_lower)
        change_count = sum(1 for kw in change_keywords if kw in text_lower)
        
        # Determine type based on highest count
        counts = {
            "Incident": incident_count,
            "Service Request": request_count,
            "Question": question_count,
            "Change Request": change_count
        }
        
        max_type = max(counts, key=counts.get)
        return max_type if counts[max_type] > 0 else "General"

    def _generate_tags(self, metadata: Dict) -> List[str]:
        """Generate searchable tags from extracted metadata"""
        tags = []
        
        # Add system tags
        if metadata["systems"]:
            tags.extend([f"system:{sys.lower()}" for sys in metadata["systems"][:3]])
        
        # Add impact tag
        if metadata["impact_level"] != "Unknown":
            tags.append(f"impact:{metadata['impact_level'].lower()}")
        
        # Add type tag
        tags.append(f"type:{metadata['ticket_type'].lower().replace(' ', '_')}")
        
        # Add urgency tag if deadlines found
        if metadata["deadlines"]:
            tags.append("urgent")
        
        # Add error tag if error codes found
        if metadata["error_codes"]:
            tags.append("has_error_code")
        
        # Add location tag if location found
        if metadata["locations"]:
            tags.append("has_location")
        
        return tags

    def run(self, ticket_text: str, category: str = "") -> Dict:
        """
        Extract metadata and tags from ticket text
        
        Args:
            ticket_text: The ticket description
            category: Optional category for context
            
        Returns:
            Dictionary with extracted metadata and tags
        """
        # Extract all metadata
        systems = self._extract_systems(ticket_text)
        error_codes = self._extract_error_codes(ticket_text)
        locations = self._extract_locations(ticket_text)
        deadlines = self._extract_deadlines(ticket_text)
        emails = self._extract_emails(ticket_text)
        phones = self._extract_phone_numbers(ticket_text)
        ip_addresses = self._extract_ip_addresses(ticket_text)
        impact_level = self._detect_impact_level(ticket_text)
        ticket_type = self._detect_ticket_type(ticket_text)
        
        # Build metadata dictionary
        metadata = {
            "systems": systems,
            "error_codes": error_codes,
            "locations": locations,
            "deadlines": deadlines,
            "emails": emails,
            "phone_numbers": phones,
            "ip_addresses": ip_addresses,
            "impact_level": impact_level,
            "ticket_type": ticket_type,
            "category": category
        }
        
        # Generate tags
        tags = self._generate_tags(metadata)
        
        # Calculate metadata richness score
        richness_score = self._calculate_richness(metadata)
        
        return {
            "metadata": metadata,
            "tags": tags,
            "richness_score": richness_score,
            "summary": self._generate_summary(metadata)
        }

    def _calculate_richness(self, metadata: Dict) -> float:
        """Calculate how much structured info was extracted (0.0 to 1.0)"""
        score = 0.0
        
        # Award points for each type of metadata found
        if metadata["systems"]:
            score += 0.2
        if metadata["error_codes"]:
            score += 0.15
        if metadata["locations"]:
            score += 0.1
        if metadata["deadlines"]:
            score += 0.15
        if metadata["emails"]:
            score += 0.1
        if metadata["phone_numbers"]:
            score += 0.05
        if metadata["ip_addresses"]:
            score += 0.1
        if metadata["impact_level"] != "Unknown":
            score += 0.1
        if metadata["ticket_type"] != "General":
            score += 0.05
        
        return round(min(score, 1.0), 2)

    def _generate_summary(self, metadata: Dict) -> str:
        """Generate human-readable summary of extracted metadata"""
        parts = []
        
        if metadata["ticket_type"]:
            parts.append(f"Type: {metadata['ticket_type']}")
        
        if metadata["systems"]:
            systems_str = ", ".join(metadata["systems"][:3])
            if len(metadata["systems"]) > 3:
                systems_str += f" (+{len(metadata['systems']) - 3} more)"
            parts.append(f"Systems: {systems_str}")
        
        if metadata["impact_level"] != "Unknown":
            parts.append(f"Impact: {metadata['impact_level']}")
        
        if metadata["error_codes"]:
            parts.append(f"Errors: {len(metadata['error_codes'])} found")
        
        if metadata["deadlines"]:
            parts.append("⚠️ Has deadline")
        
        return " | ".join(parts) if parts else "No structured metadata extracted"


# Made with Bob