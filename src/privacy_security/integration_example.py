"""
Integration Example: Privacy & Security Module with ARCHER

This example demonstrates how to integrate the privacy and security module
with the main ARCHER system.
"""

import logging
from pathlib import Path
from typing import Dict, Any

# Import privacy and security components
from src.privacy_security import (
    PrivacyManager, 
    PrivacyMode, 
    DataEncryptor, 
    AuditLogger,
    get_privacy_manager,
    get_data_encryptor,
    get_audit_logger
)

logger = logging.getLogger(__name__)


def setup_privacy_integration():
    """
    Setup privacy integration with ARCHER main system.
    
    This function demonstrates how to:
    1. Initialize privacy components
    2. Set privacy policies
    3. Integrate with logging
    4. Handle sensitive data
    """
    
    print("Setting up ARCHER Privacy & Security Integration...")
    
    # 1. Initialize privacy manager
    privacy_manager = get_privacy_manager()
    
    # 2. Set appropriate privacy mode (could be loaded from user preferences)
    # For this example, we'll use STANDARD mode
    privacy_manager.set_privacy_mode(PrivacyMode.STANDARD)
    
    # 3. Get current privacy policy
    policy = privacy_manager.get_current_policy()
    
    print(f"✓ Privacy mode set to: {privacy_manager.get_privacy_mode().value}")
    print(f"✓ Data retention: {policy['data_retention_days']} days")
    print(f"✓ Logging level: {policy['logging_level']}")
    
    return privacy_manager


def demonstrate_data_protection():
    """
    Demonstrate how to protect sensitive data in ARCHER.
    """
    
    print("\nDemonstrating Data Protection...")
    
    # Get encryptor instance
    encryptor = get_data_encryptor()
    
    # Example: Protecting user profile data
    user_profile = {
        "name": "John Doe",
        "email": "john.doe@example.com",
        "preferences": {
            "theme": "dark",
            "language": "en"
        },
        "sensitive_data": {
            "health_info": "Confidential medical data",
            "financial_info": "Bank account details"
        }
    }
    
    # Encrypt sensitive parts of the profile
    sensitive_data = user_profile["sensitive_data"]
    encrypted_sensitive = encryptor.encrypt_data(sensitive_data)
    
    # Store only encrypted sensitive data
    protected_profile = {
        "name": user_profile["name"],
        "email": user_profile["email"],
        "preferences": user_profile["preferences"],
        "sensitive_data_encrypted": encrypted_sensitive
    }
    
    print(f"✓ Original sensitive data: {sensitive_data}")
    print(f"✓ Encrypted sensitive data: {encrypted_sensitive[:50]}...")
    
    # When needed, decrypt the data
    decrypted_sensitive = encryptor.decrypt_data(encrypted_sensitive)
    print(f"✓ Decrypted sensitive data: {decrypted_sensitive}")
    
    return protected_profile


def demonstrate_audit_logging():
    """
    Demonstrate audit logging integration.
    """
    
    print("\nDemonstrating Audit Logging...")
    
    # Get audit logger instance
    audit_logger = get_audit_logger()
    
    # Example 1: Log system startup
    audit_logger.log_system_event(
        "SYSTEM_STARTUP",
        "ARCHER system started with privacy integration",
        "INFO",
        {"privacy_mode": "STANDARD", "version": "2.0"}
    )
    
    # Example 2: Log data access
    audit_logger.log_data_access(
        "USER_PROFILE",
        "READ",
        "system",
        {"user_id": "user123", "access_reason": "System initialization"}
    )
    
    # Example 3: Log privacy change
    privacy_manager = get_privacy_manager()
    old_mode = privacy_manager.get_privacy_mode().value
    privacy_manager.set_privacy_mode(PrivacyMode.ENHANCED)
    new_mode = privacy_manager.get_privacy_mode().value
    
    audit_logger.log_privacy_change(old_mode, new_mode, "admin")
    
    # Example 4: Log encryption event
    encryptor = get_data_encryptor()
    test_data = {"secret": "test"}
    try:
        encrypted = encryptor.encrypt_data(test_data)
        audit_logger.log_encryption_event(
            "ENCRYPT",
            "USER_DATA",
            True,
            "system",
            {"data_size": len(str(test_data))}
        )
    except Exception as e:
        audit_logger.log_encryption_event(
            "ENCRYPT",
            "USER_DATA",
            False,
            "system",
            {"error": str(e)}
        )
    
    # Retrieve and display recent logs
    recent_logs = audit_logger.get_audit_logs(limit=5)
    print(f"✓ Generated {len(recent_logs)} audit log entries")
    
    # Verify log integrity
    integrity_ok = audit_logger.verify_log_integrity()
    print(f"✓ Audit log integrity: {'OK' if integrity_ok else 'FAILED'}")
    
    return recent_logs


def demonstrate_privacy_compliance():
    """
    Demonstrate privacy compliance features.
    """
    
    print("\nDemonstrating Privacy Compliance...")
    
    privacy_manager = get_privacy_manager()
    
    # Get privacy summary
    summary = privacy_manager.get_privacy_summary()
    
    print(f"Current Privacy Summary:")
    print(f"  Mode: {summary['current_mode']}")
    print(f"  Collects PII: {summary['collects_pii']}")
    print(f"  Collects Behavioral: {summary['collects_behavioral']}")
    print(f"  Collects Voice: {summary['collects_voice']}")
    print(f"  Collects Vision: {summary['collects_vision']}")
    print(f"  Data Retention: {summary['data_retention_days']} days")
    print(f"  Compliance Status: {'✓ COMPLIANT' if summary['compliant'] else '❌ NON-COMPLIANT'}")
    
    # Test PII redaction
    sensitive_text = "User John Doe (email: john@example.com, phone: 555-123-4567) accessed the system."
    redacted_text = privacy_manager.redact_pii(sensitive_text)
    
    print(f"\nPII Redaction Example:")
    print(f"  Original: {sensitive_text}")
    print(f"  Redacted: {redacted_text}")
    
    # Test data collection policies
    data_types = ["pii", "behavioral", "voice", "vision"]
    print(f"\nData Collection Policies:")
    for data_type in data_types:
        can_collect = privacy_manager.can_collect_data(data_type)
        print(f"  {data_type.upper()}: {'✓ ALLOWED' if can_collect else '❌ BLOCKED'}")
    
    return summary


def demonstrate_integration_with_main_system():
    """
    Demonstrate how to integrate with ARCHER's main components.
    """
    
    print("\nDemonstrating Integration with Main System...")
    
    # Example: Memory system integration
    print("Memory System Integration:")
    
    # Simulate memory data that needs protection
    memory_data = {
        "user_id": "user123",
        "conversation_history": [
            {"timestamp": "2023-01-01T12:00:00", "text": "Hello ARCHER"},
            {"timestamp": "2023-01-01T12:01:00", "text": "My email is user@example.com"}
        ],
        "preferences": {
            "name": "John Doe",
            "email": "user@example.com"
        }
    }
    
    # Apply privacy protections
    privacy_manager = get_privacy_manager()
    
    # 1. Redact PII from conversation history
    protected_history = []
    for conversation in memory_data["conversation_history"]:
        protected_text = privacy_manager.redact_pii(conversation["text"])
        protected_history.append({
            "timestamp": conversation["timestamp"],
            "text": protected_text
        })
    
    # 2. Anonymize preferences
    protected_preferences = privacy_manager.anonymize_data(memory_data["preferences"])
    
    # 3. Create protected memory data
    protected_memory = {
        "user_id": memory_data["user_id"],
        "conversation_history": protected_history,
        "preferences": protected_preferences
    }
    
    print(f"✓ Original conversation: {memory_data['conversation_history'][1]['text']}")
    print(f"✓ Protected conversation: {protected_memory['conversation_history'][1]['text']}")
    print(f"✓ Original preferences: {memory_data['preferences']}")
    print(f"✓ Protected preferences: {protected_memory['preferences']}")
    
    # Example: Logging integration
    print("\nLogging Integration:")
    
    # Create a custom logging filter that respects privacy settings
    class PrivacyAwareLogger:
        def __init__(self, privacy_manager):
            self.privacy_manager = privacy_manager
        
        def log(self, message: str, level: str = "INFO"):
            # Check if we should log at this level
            if not self.privacy_manager.should_log(level):
                return False
            
            # Apply PII redaction if needed
            protected_message = self.privacy_manager.redact_pii(message)
            
            # Log the protected message
            if level.upper() == "ERROR":
                logger.error(protected_message)
            elif level.upper() == "WARNING":
                logger.warning(protected_message)
            elif level.upper() == "DEBUG":
                logger.debug(protected_message)
            else:
                logger.info(protected_message)
            
            return True
    
    # Test the privacy-aware logger
    privacy_logger = PrivacyAwareLogger(privacy_manager)
    
    sensitive_log = "User John Doe (email: john@example.com) performed action X"
    privacy_logger.log(sensitive_log, "INFO")
    
    print(f"✓ Privacy-aware logging implemented")
    
    return protected_memory


def main():
    """
    Main integration demonstration.
    """
    
    print("=" * 70)
    print("ARCHER SWARM 2.0 - Privacy & Security Integration Demo")
    print("=" * 70)
    
    try:
        # Setup privacy integration
        privacy_manager = setup_privacy_integration()
        
        # Demonstrate data protection
        protected_profile = demonstrate_data_protection()
        
        # Demonstrate audit logging
        audit_logs = demonstrate_audit_logging()
        
        # Demonstrate privacy compliance
        compliance_summary = demonstrate_privacy_compliance()
        
        # Demonstrate main system integration
        protected_memory = demonstrate_integration_with_main_system()
        
        print("\n" + "=" * 70)
        print("🎉 PRIVACY & SECURITY INTEGRATION DEMONSTRATION COMPLETE!")
        print("=" * 70)
        
        print("\nKey Features Demonstrated:")
        print("✓ Privacy mode management")
        print("✓ Data encryption/decryption")
        print("✓ Comprehensive audit logging")
        print("✓ PII redaction and protection")
        print("✓ Privacy compliance monitoring")
        print("✓ Integration with ARCHER components")
        
        print("\nThe privacy module is ready for Dev_Mod5 integration!")
        
    except Exception as e:
        print(f"❌ Integration demo failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()