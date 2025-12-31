# ARCHER SWARM 2.0 - Privacy & Security Module (Module 08)

## Overview

The Privacy & Security Module provides comprehensive privacy protection, data encryption, and audit logging capabilities for ARCHER SWARM 2.0. This module is **CRITICAL** for Module 05 (Computer Control) as it provides the security foundation required for safe system operations.

## Status

**✅ COMPLETE** - All deliverables implemented and tested

- **Privacy Modes**: ✅ Implemented
- **Data Encryption**: ✅ Implemented  
- **Audit Logs**: ✅ Implemented
- **Integration**: ✅ Tested and validated

## Components

### 1. Privacy Modes (`privacy_modes.py`)

Manages different privacy levels for data handling:

- **NONE**: No privacy protections (development/testing only)
- **BASIC**: PII redaction, minimal data collection
- **STANDARD**: PII redaction, selective data collection (default)
- **ENHANCED**: PII redaction, minimal data retention
- **MAXIMUM**: No data collection, minimal logging

**Key Features:**
- PII (Personally Identifiable Information) detection and redaction
- Configurable data collection policies
- Privacy compliance monitoring
- Automatic configuration persistence

### 2. Data Encryption (`data_encryption.py`)

Provides secure encryption and decryption using Fernet symmetric encryption:

**Key Features:**
- AES-256 encryption via Fernet
- File encryption/decryption
- Key management with PBKDF2 key derivation
- Data integrity verification
- Automatic key generation and storage

### 3. Audit Logs (`audit_logs.py`)

Comprehensive audit logging for security and compliance:

**Key Features:**
- Security event logging
- Data access auditing
- Privacy policy change tracking
- Encryption operation logging
- Log integrity verification with SHA-256 hashing
- Log rotation and retention

## Installation

### Requirements

The module requires the `cryptography` package:

```bash
pip install cryptography==41.0.7
```

This has been added to `src/requirements.txt`.

### Integration

The module is automatically available when imported:

```python
from src.privacy_security import (
    PrivacyManager, 
    PrivacyMode, 
    DataEncryptor, 
    AuditLogger,
    get_privacy_manager,
    get_data_encryptor,
    get_audit_logger
)
```

## Usage Examples

### Basic Privacy Management

```python
from src.privacy_security import get_privacy_manager, PrivacyMode

# Get the global privacy manager
privacy_manager = get_privacy_manager()

# Set privacy mode
privacy_manager.set_privacy_mode(PrivacyMode.ENHANCED)

# Check if data can be collected
can_collect_voice = privacy_manager.can_collect_data("voice")

# Redact PII from text
sensitive_text = "User email: test@example.com"
protected_text = privacy_manager.redact_pii(sensitive_text)
```

### Data Encryption

```python
from src.privacy_security import get_data_encryptor

# Get the global encryptor
encryptor = get_data_encryptor()

# Encrypt sensitive data
sensitive_data = {"secret": "confidential info"}
encrypted = encryptor.encrypt_data(sensitive_data)

# Decrypt when needed
decrypted = encryptor.decrypt_data(encrypted)
```

### Audit Logging

```python
from src.privacy_security import get_audit_logger

# Get the global audit logger
audit_logger = get_audit_logger()

# Log security events
audit_logger.log_event(
    "SECURITY_EVENT",
    {"action": "login", "user": "admin"},
    "INFO"
)

# Log data access
audit_logger.log_data_access("USER_PROFILE", "READ", "user123")

# Retrieve recent logs
recent_logs = audit_logger.get_audit_logs(limit=10)
```

## Integration with ARCHER Main System

### Memory System Integration

```python
# Protect memory data before storage
protected_memory = {
    "conversation_history": [
        {
            "timestamp": conversation["timestamp"],
            "text": privacy_manager.redact_pii(conversation["text"])
        }
        for conversation in memory_data["conversation_history"]
    ],
    "preferences": privacy_manager.anonymize_data(memory_data["preferences"])
}
```

### Logging Integration

```python
# Create privacy-aware logger
class PrivacyAwareLogger:
    def __init__(self, privacy_manager):
        self.privacy_manager = privacy_manager
    
    def log(self, message: str, level: str = "INFO"):
        if not self.privacy_manager.should_log(level):
            return False
        
        protected_message = self.privacy_manager.redact_pii(message)
        # Log protected_message using standard logging
```

## Configuration

### Privacy Configuration

Privacy settings are automatically saved to `config/privacy_config.json`:

```json
{
    "privacy_mode": "standard",
    "custom_pii_patterns": {}
}
```

### Encryption Keys

Encryption keys are stored in `config/encryption_key.key` with restrictive permissions (600).

### Audit Logs

Audit logs are stored in `logs/audit/` with daily rotation and integrity verification.

## Security Features

### PII Protection

The module detects and protects the following PII types:

- Email addresses
- Phone numbers
- Social Security Numbers
- Credit card numbers
- API keys and tokens
- IP addresses (IPv4 and IPv6)
- User paths (Unix/Windows)
- Names with titles
- Dates of birth

### Data Protection Levels

| Privacy Mode | PII Collection | Behavioral Data | Voice Data | Vision Data | Retention |
|--------------|----------------|-----------------|------------|-------------|-----------|
| NONE         | ✅ Yes          | ✅ Yes          | ✅ Yes     | ✅ Yes      | 365 days  |
| BASIC        | ❌ No           | ✅ Yes          | ✅ Yes     | ✅ Yes      | 90 days   |
| STANDARD     | ❌ No           | ✅ Yes          | ✅ Yes     | ✅ Yes      | 30 days   |
| ENHANCED     | ❌ No           | ❌ No           | ✅ Yes     | ❌ No       | 7 days    |
| MAXIMUM      | ❌ No           | ❌ No           | ❌ No      | ❌ No       | 1 day     |

## Compliance

The module includes built-in compliance monitoring:

```python
summary = privacy_manager.get_privacy_summary()
print(f"Compliance Status: {'✅ COMPLIANT' if summary['compliant'] else '❌ NON-COMPLIANT'}")
```

## Testing

Run the comprehensive test suite:

```bash
python3 test_privacy_module.py
```

Run the integration demonstration:

```bash
python3 src/privacy_security/integration_example.py
```

## API Documentation

### PrivacyManager

- `get_privacy_mode() -> PrivacyMode`: Get current privacy mode
- `set_privacy_mode(mode: PrivacyMode) -> None`: Set privacy mode
- `redact_pii(text: str) -> str`: Redact PII from text
- `can_collect_data(data_type: str) -> bool`: Check data collection permission
- `anonymize_data(data: Dict) -> Dict`: Anonymize sensitive data
- `get_privacy_summary() -> Dict`: Get privacy compliance summary

### DataEncryptor

- `encrypt_data(data: Union[str, bytes, Dict, List]) -> str`: Encrypt data
- `decrypt_data(encrypted_data: Union[str, bytes]) -> Union[str, Dict, List]`: Decrypt data
- `encrypt_file(file_path: Path, output_path: Optional[Path]) -> Path`: Encrypt file
- `decrypt_file(encrypted_file_path: Path, output_path: Optional[Path]) -> Path`: Decrypt file
- `get_key_fingerprint() -> str`: Get encryption key fingerprint

### AuditLogger

- `log_event(event_type: str, event_data: Dict, severity: str, user_id: Optional[str]) -> str`: Log generic event
- `log_data_access(data_type: str, access_type: str, user_id: Optional[str]) -> str`: Log data access
- `log_privacy_change(old_mode: str, new_mode: str, user_id: Optional[str]) -> str`: Log privacy change
- `log_security_event(event_type: str, description: str, severity: str, user_id: Optional[str]) -> str`: Log security event
- `log_encryption_event(operation: str, data_type: str, success: bool, user_id: Optional[str]) -> str`: Log encryption event
- `get_audit_logs(limit: int, filter_type: Optional[str]) -> List[Dict]`: Retrieve audit logs
- `verify_log_integrity() -> bool`: Verify log integrity

## Dependencies

- **Module 05 (Computer Control)**: Requires this module for security checks
- **All other modules**: Can benefit from privacy protections and audit logging

## Future Enhancements

- **Asymmetric encryption**: Support for public/private key pairs
- **Hardware Security Module (HSM) integration**: For enterprise-grade key management
- **GDPR/CCPA compliance tools**: Specific compliance reporting
- **Data subject access request (DSAR) handling**: Automated response generation
- **Breach detection**: Anomaly detection in audit logs

## Support

For issues or questions, refer to the main ARCHER documentation or contact the Dev_Mod8 team.

## License

This module is part of ARCHER SWARM 2.0 and follows the same licensing terms.