"""
Privacy Modes for ARCHER SWARM 2.0

Implements different privacy levels for data handling and user protection.
"""

import enum
import re
import logging
from typing import Dict, Any, Optional, List
from pathlib import Path
import json
import hashlib

logger = logging.getLogger(__name__)


class PrivacyMode(enum.Enum):
    """Enumeration of available privacy modes."""
    
    # No privacy protections - all data collected and stored
    NONE = "none"
    
    # Basic privacy - PII redaction, minimal data collection
    BASIC = "basic"
    
    # Standard privacy - PII redaction, selective data collection
    STANDARD = "standard"
    
    # Enhanced privacy - PII redaction, minimal data retention
    ENHANCED = "enhanced"
    
    # Maximum privacy - no data collection, minimal logging
    MAXIMUM = "maximum"


class PrivacyManager:
    """
    Manages privacy modes and data protection policies for ARCHER.
    
    This class handles:
    - Privacy mode selection and enforcement
    - PII (Personally Identifiable Information) redaction
    - Data collection policies
    - Privacy policy compliance
    """
    
    def __init__(self, config_file: Optional[Path] = None):
        """
        Initialize the Privacy Manager.
        
        Args:
            config_file: Path to privacy configuration file
        """
        self.current_mode = PrivacyMode.STANDARD  # Default mode
        self.config_file = config_file or Path("config/privacy_config.json")
        self.pii_patterns = self._initialize_pii_patterns()
        self.data_collection_policies = self._initialize_data_policies()
        
        # Load configuration if available
        self._load_config()
        
        logger.info(f"Privacy Manager initialized with mode: {self.current_mode.value}")
    
    def _initialize_pii_patterns(self) -> Dict[str, re.Pattern]:
        """Initialize PII detection patterns."""
        return {
            # Email addresses
            "email": re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"),
            # Phone numbers (various formats)
            "phone": re.compile(r"\b\d{3}[-.]?\d{3}[-.]?\d{4}\b"),
            # Social Security Numbers
            "ssn": re.compile(r"\b\d{3}-\d{2}-\d{4}\b"),
            # Credit card numbers (simplified)
            "credit_card": re.compile(r"\b\d{4}[- ]?\d{4}[- ]?\d{4}[- ]?\d{4}\b"),
            # API keys (long alphanumeric strings, often with prefixes)
            "api_key": re.compile(
                r"\b(?:sk-|pk_|api_key|apikey|token|secret)[a-zA-Z0-9_-]{20,}\b",
                re.IGNORECASE,
            ),
            # IP addresses (IPv4)
            "ipv4": re.compile(r"\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b"),
            # IPv6 (simplified)
            "ipv6": re.compile(r"\b(?:[0-9a-fA-F]{1,4}:){7}[0-9a-fA-F]{1,4}\b"),
            # User paths (Unix/Linux)
            "user_path_unix": re.compile(r"/home/[^/\s]+(?:/[^/\s]*)*"),
            # User paths (Windows)
            "user_path_win": re.compile(
                r"C:\\Users\\[^\\]+(?:\\[^\\]*)*", re.IGNORECASE
            ),
            # Names (common patterns)
            "name": re.compile(r"\b(?:Mr|Mrs|Ms|Dr)\s+[A-Z][a-z]+\s+[A-Z][a-z]+\b"),
            # Dates of birth
            "dob": re.compile(r"\b\d{1,2}/\d{1,2}/\d{4}\b"),
        }
    
    def _initialize_data_policies(self) -> Dict[PrivacyMode, Dict[str, Any]]:
        """Initialize data collection policies for each privacy mode."""
        return {
            PrivacyMode.NONE: {
                "collect_pii": True,
                "collect_behavioral": True,
                "collect_voice": True,
                "collect_vision": True,
                "data_retention_days": 365,
                "logging_level": "DEBUG",
                "redact_logs": False,
            },
            PrivacyMode.BASIC: {
                "collect_pii": False,
                "collect_behavioral": True,
                "collect_voice": True,
                "collect_vision": True,
                "data_retention_days": 90,
                "logging_level": "INFO",
                "redact_logs": True,
            },
            PrivacyMode.STANDARD: {
                "collect_pii": False,
                "collect_behavioral": True,
                "collect_voice": True,
                "collect_vision": True,
                "data_retention_days": 30,
                "logging_level": "INFO",
                "redact_logs": True,
            },
            PrivacyMode.ENHANCED: {
                "collect_pii": False,
                "collect_behavioral": False,
                "collect_voice": True,
                "collect_vision": False,
                "data_retention_days": 7,
                "logging_level": "WARNING",
                "redact_logs": True,
            },
            PrivacyMode.MAXIMUM: {
                "collect_pii": False,
                "collect_behavioral": False,
                "collect_voice": False,
                "collect_vision": False,
                "data_retention_days": 1,
                "logging_level": "ERROR",
                "redact_logs": True,
            },
        }
    
    def set_privacy_mode(self, mode: PrivacyMode) -> None:
        """Set the current privacy mode."""
        if not isinstance(mode, PrivacyMode):
            raise ValueError(f"Invalid privacy mode: {mode}")
        
        self.current_mode = mode
        self._save_config()
        
        logger.info(f"Privacy mode changed to: {self.current_mode.value}")
    
    def get_privacy_mode(self) -> PrivacyMode:
        """Get the current privacy mode."""
        return self.current_mode
    
    def get_current_policy(self) -> Dict[str, Any]:
        """Get the current data collection policy."""
        return self.data_collection_policies.get(self.current_mode, {})
    
    def redact_pii(self, text: str) -> str:
        """Redact PII from text based on current privacy mode."""
        if not text or not isinstance(text, str):
            return text
        
        policy = self.get_current_policy()
        if not policy.get("redact_logs", False):
            return text
        
        redacted = text
        for pattern_type, pattern in self.pii_patterns.items():
            redacted = pattern.sub(f"[REDACTED_{pattern_type.upper()}]", redacted)
        
        return redacted
    
    def can_collect_data(self, data_type: str) -> bool:
        """Check if a specific type of data can be collected."""
        policy = self.get_current_policy()
        
        # Map data types to policy keys
        data_type_map = {
            "pii": "collect_pii",
            "behavioral": "collect_behavioral",
            "voice": "collect_voice",
            "vision": "collect_vision",
        }
        
        policy_key = data_type_map.get(data_type.lower())
        if policy_key:
            return policy.get(policy_key, False)
        
        return False
    
    def anonymize_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Anonymize sensitive data in a dictionary."""
        if not data or not isinstance(data, dict):
            return data
        
        anonymized = data.copy()
        
        # Anonymize common sensitive fields
        sensitive_fields = ["name", "email", "phone", "address", "ssn", "dob"]
        
        for field in sensitive_fields:
            if field in anonymized:
                if anonymized[field]:
                    # Create a hash of the original value for consistency
                    hash_obj = hashlib.sha256()
                    hash_obj.update(str(anonymized[field]).encode('utf-8'))
                    anonymized[field] = f"ANON_{hash_obj.hexdigest()[:8]}"
                else:
                    anonymized[field] = "ANON_EMPTY"
        
        return anonymized
    
    def should_log(self, level: str) -> bool:
        """Check if logging should occur at the given level."""
        policy = self.get_current_policy()
        logging_level = policy.get("logging_level", "INFO")
        
        # Convert string levels to numeric for comparison
        level_map = {
            "DEBUG": 10,
            "INFO": 20,
            "WARNING": 30,
            "ERROR": 40,
            "CRITICAL": 50,
        }
        
        current_level = level_map.get(logging_level.upper(), 20)
        requested_level = level_map.get(level.upper(), 20)
        
        return requested_level >= current_level
    
    def _load_config(self) -> None:
        """Load privacy configuration from file."""
        if not self.config_file.exists():
            logger.info("No privacy config file found, using defaults")
            return
        
        try:
            with open(self.config_file, "r") as f:
                config = json.load(f)
                
                # Load privacy mode
                if "privacy_mode" in config:
                    try:
                        mode = PrivacyMode(config["privacy_mode"])
                        self.current_mode = mode
                        logger.info(f"Loaded privacy mode from config: {self.current_mode.value}")
                    except ValueError:
                        logger.warning(f"Invalid privacy mode in config: {config['privacy_mode']}")
                
                # Load custom PII patterns if available
                if "custom_pii_patterns" in config:
                    for name, pattern_str in config["custom_pii_patterns"].items():
                        try:
                            self.pii_patterns[name] = re.compile(pattern_str)
                            logger.info(f"Added custom PII pattern: {name}")
                        except re.error:
                            logger.warning(f"Invalid regex pattern for {name}: {pattern_str}")
                        
        except Exception as e:
            logger.error(f"Failed to load privacy config: {e}")
    
    def _save_config(self) -> None:
        """Save privacy configuration to file."""
        try:
            config = {
                "privacy_mode": self.current_mode.value,
                "custom_pii_patterns": {},
            }
            
            # Save config file
            self.config_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.config_file, "w") as f:
                json.dump(config, f, indent=2)
                
            logger.debug(f"Privacy config saved to {self.config_file}")
            
        except Exception as e:
            logger.error(f"Failed to save privacy config: {e}")
    
    def get_data_retention_days(self) -> int:
        """Get the number of days to retain data based on privacy mode."""
        policy = self.get_current_policy()
        return policy.get("data_retention_days", 30)
    
    def is_compliant(self) -> bool:
        """Check if current privacy settings are compliant with basic standards."""
        # Basic compliance check
        policy = self.get_current_policy()
        
        # Maximum privacy mode is always compliant
        if self.current_mode == PrivacyMode.MAXIMUM:
            return True
            
        # Check that PII is not collected in non-NONE modes
        if self.current_mode != PrivacyMode.NONE and policy.get("collect_pii", True):
            return False
            
        # Check that logs are redacted in appropriate modes
        if self.current_mode in [PrivacyMode.BASIC, PrivacyMode.STANDARD, PrivacyMode.ENHANCED, PrivacyMode.MAXIMUM]:
            if not policy.get("redact_logs", False):
                return False
                
        return True
    
    def get_privacy_summary(self) -> Dict[str, Any]:
        """Get a summary of current privacy settings."""
        policy = self.get_current_policy()
        
        return {
            "current_mode": self.current_mode.value,
            "collects_pii": policy.get("collect_pii", False),
            "collects_behavioral": policy.get("collect_behavioral", False),
            "collects_voice": policy.get("collect_voice", False),
            "collects_vision": policy.get("collect_vision", False),
            "data_retention_days": policy.get("data_retention_days", 30),
            "logging_level": policy.get("logging_level", "INFO"),
            "redacts_logs": policy.get("redact_logs", False),
            "compliant": self.is_compliant(),
        }


# Global privacy manager instance
privacy_manager = PrivacyManager()


def get_privacy_manager() -> PrivacyManager:
    """Get the global privacy manager instance."""
    return privacy_manager