"""
Audit Logs for ARCHER SWARM 2.0

Provides comprehensive audit logging for security and compliance.
"""

import logging
import json
import time
import hashlib
from typing import Dict, Any, Optional, List, Union
from pathlib import Path
from datetime import datetime
import uuid

logger = logging.getLogger(__name__)


class AuditLogger:
    """
    Handles audit logging for ARCHER SWARM.
    
    This class provides:
    - Security event logging
    - Privacy policy compliance tracking
    - Data access auditing
    - System integrity monitoring
    """
    
    def __init__(self, log_dir: Optional[Path] = None, max_log_size: int = 1048576):
        """
        Initialize the Audit Logger.
        
        Args:
            log_dir: Directory to store audit logs
            max_log_size: Maximum size in bytes before log rotation
        """
        self.log_dir = log_dir or Path("logs/audit")
        self.max_log_size = max_log_size  # 1MB default
        self.current_log_file = None
        self._initialize_log_directory()
        
        logger.info("Audit Logger initialized")
    
    def _initialize_log_directory(self) -> None:
        """Initialize the audit log directory."""
        try:
            self.log_dir.mkdir(parents=True, exist_ok=True)
            # Set restrictive permissions
            import os
            os.chmod(self.log_dir, 0o700)
            logger.debug(f"Audit log directory initialized: {self.log_dir}")
        except Exception as e:
            logger.error(f"Failed to initialize audit log directory: {e}")
    
    def _get_current_log_path(self) -> Path:
        """Get the current audit log file path."""
        today = datetime.now().strftime("%Y-%m-%d")
        return self.log_dir / f"audit_{today}.log"
    
    def _rotate_log_if_needed(self) -> None:
        """Rotate log file if it exceeds maximum size."""
        log_path = self._get_current_log_path()
        if log_path.exists() and log_path.stat().st_size >= self.max_log_size:
            # Create backup with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_path = self.log_dir / f"audit_{timestamp}.log.bak"
            try:
                log_path.rename(backup_path)
                logger.info(f"Audit log rotated: {log_path} -> {backup_path}")
            except Exception as e:
                logger.error(f"Failed to rotate audit log: {e}")
    
    def log_event(self, 
                  event_type: str, 
                  event_data: Dict[str, Any], 
                  severity: str = "INFO",
                  user_id: Optional[str] = None) -> str:
        """
        Log a security/audit event.
        
        Args:
            event_type: Type of event (e.g., "DATA_ACCESS", "PRIVACY_CHANGE")
            event_data: Dictionary containing event details
            severity: Severity level (INFO, WARNING, ERROR, CRITICAL)
            user_id: Optional user identifier
            
        Returns:
            Event ID for reference
        """
        # Generate event ID
        event_id = str(uuid.uuid4())
        
        # Create audit record
        audit_record = {
            "event_id": event_id,
            "timestamp": datetime.now().isoformat(),
            "event_type": event_type,
            "severity": severity.upper(),
            "user_id": user_id or "SYSTEM",
            "event_data": event_data,
            "source": "ARCHER_AUDIT",
        }
        
        # Add integrity hash
        audit_record["integrity_hash"] = self._calculate_record_hash(audit_record)
        
        # Write to log file
        self._write_audit_record(audit_record)
        
        # Also log to standard logging
        log_message = f"AUDIT: {event_type} - {event_data.get('description', 'No description')}"
        
        if severity.upper() == "ERROR" or severity.upper() == "CRITICAL":
            logger.error(log_message)
        elif severity.upper() == "WARNING":
            logger.warning(log_message)
        else:
            logger.info(log_message)
        
        return event_id
    
    def _calculate_record_hash(self, record: Dict[str, Any]) -> str:
        """Calculate integrity hash for an audit record."""
        # Create a copy without the hash field
        record_copy = record.copy()
        record_copy.pop("integrity_hash", None)
        
        # Convert to JSON string and hash
        record_str = json.dumps(record_copy, sort_keys=True)
        return hashlib.sha256(record_str.encode('utf-8')).hexdigest()
    
    def _write_audit_record(self, record: Dict[str, Any]) -> None:
        """Write an audit record to the log file."""
        try:
            # Rotate log if needed
            self._rotate_log_if_needed()
            
            log_path = self._get_current_log_path()
            
            # Write record as JSON line
            record_str = json.dumps(record)
            
            with open(log_path, "a") as f:
                f.write(record_str + "\n")
                
            # Set restrictive permissions
            import os
            os.chmod(log_path, 0o600)
            
        except Exception as e:
            logger.error(f"Failed to write audit record: {e}")
    
    def log_data_access(self, 
                       data_type: str, 
                       access_type: str, 
                       user_id: Optional[str] = None,
                       details: Optional[Dict[str, Any]] = None) -> str:
        """
        Log a data access event.
        
        Args:
            data_type: Type of data accessed (e.g., "MEMORY", "CONFIG")
            access_type: Type of access ("READ", "WRITE", "DELETE")
            user_id: Optional user identifier
            details: Additional details about the access
            
        Returns:
            Event ID
        """
        event_data = {
            "data_type": data_type,
            "access_type": access_type.upper(),
            "details": details or {},
            "description": f"{access_type.upper()} access to {data_type}"
        }
        
        return self.log_event("DATA_ACCESS", event_data, "INFO", user_id)
    
    def log_privacy_change(self, 
                          old_mode: str, 
                          new_mode: str, 
                          user_id: Optional[str] = None) -> str:
        """
        Log a privacy mode change.
        
        Args:
            old_mode: Previous privacy mode
            new_mode: New privacy mode
            user_id: Optional user identifier
            
        Returns:
            Event ID
        """
        event_data = {
            "old_privacy_mode": old_mode,
            "new_privacy_mode": new_mode,
            "description": f"Privacy mode changed from {old_mode} to {new_mode}"
        }
        
        return self.log_event("PRIVACY_CHANGE", event_data, "WARNING", user_id)
    
    def log_security_event(self, 
                          event_type: str, 
                          description: str, 
                          severity: str = "WARNING",
                          user_id: Optional[str] = None,
                          details: Optional[Dict[str, Any]] = None) -> str:
        """
        Log a general security event.
        
        Args:
            event_type: Type of security event
            description: Human-readable description
            severity: Severity level
            user_id: Optional user identifier
            details: Additional details
            
        Returns:
            Event ID
        """
        event_data = {
            "security_event_type": event_type,
            "description": description,
            "details": details or {}
        }
        
        return self.log_event("SECURITY_EVENT", event_data, severity, user_id)
    
    def log_encryption_event(self, 
                           operation: str, 
                           data_type: str, 
                           success: bool, 
                           user_id: Optional[str] = None,
                           details: Optional[Dict[str, Any]] = None) -> str:
        """
        Log an encryption/decryption event.
        
        Args:
            operation: "ENCRYPT" or "DECRYPT"
            data_type: Type of data encrypted/decrypted
            success: Whether the operation succeeded
            user_id: Optional user identifier
            details: Additional details
            
        Returns:
            Event ID
        """
        event_data = {
            "operation": operation.upper(),
            "data_type": data_type,
            "success": success,
            "description": f"{operation.upper()} {data_type} - {'SUCCESS' if success else 'FAILED'}",
            "details": details or {}
        }
        
        severity = "ERROR" if not success else "INFO"
        return self.log_event("ENCRYPTION_EVENT", event_data, severity, user_id)
    
    def get_audit_logs(self, 
                      limit: int = 100, 
                      filter_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Retrieve audit logs.
        
        Args:
            limit: Maximum number of logs to return
            filter_type: Optional event type to filter by
            
        Returns:
            List of audit log records
        """
        logs = []
        
        try:
            log_path = self._get_current_log_path()
            if not log_path.exists():
                return logs
            
            with open(log_path, "r") as f:
                # Read lines in reverse order (most recent first)
                lines = f.readlines()
                
                for line in reversed(lines):
                    if len(logs) >= limit:
                        break
                    
                    try:
                        record = json.loads(line.strip())
                        
                        # Filter by event type if specified
                        if filter_type and record.get("event_type") != filter_type:
                            continue
                            
                        logs.append(record)
                    except json.JSONDecodeError:
                        logger.warning(f"Invalid audit log line: {line[:100]}")
                        continue
                        
        except Exception as e:
            logger.error(f"Failed to read audit logs: {e}")
        
        return logs
    
    def verify_log_integrity(self) -> bool:
        """
        Verify the integrity of audit logs by checking hashes.
        
        Returns:
            True if all logs have valid integrity hashes, False otherwise
        """
        try:
            log_path = self._get_current_log_path()
            if not log_path.exists():
                return True  # No logs to verify
            
            with open(log_path, "r") as f:
                for line in f:
                    try:
                        record = json.loads(line.strip())
                        
                        # Recalculate hash and compare
                        expected_hash = record.get("integrity_hash")
                        if not expected_hash:
                            logger.warning("Audit record missing integrity hash")
                            return False
                        
                        calculated_hash = self._calculate_record_hash(record)
                        if calculated_hash != expected_hash:
                            logger.error("Audit log integrity violation detected!")
                            return False
                            
                    except json.JSONDecodeError:
                        logger.warning(f"Invalid audit log line during integrity check: {line[:100]}")
                        return False
                        
            return True
            
        except Exception as e:
            logger.error(f"Failed to verify audit log integrity: {e}")
            return False
    
    def export_audit_logs(self, output_path: Path) -> bool:
        """
        Export audit logs to a file.
        
        Args:
            output_path: Path to export file
            
        Returns:
            True if export succeeded, False otherwise
        """
        try:
            logs = self.get_audit_logs(limit=10000)  # Get up to 10k logs
            
            with open(output_path, "w") as f:
                for log in logs:
                    f.write(json.dumps(log) + "\n")
            
            logger.info(f"Audit logs exported to {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to export audit logs: {e}")
            return False
    
    def log_system_event(self, 
                       event_type: str, 
                       description: str, 
                       severity: str = "INFO",
                       details: Optional[Dict[str, Any]] = None) -> str:
        """
        Log a system-level event.
        
        Args:
            event_type: Type of system event
            description: Human-readable description
            severity: Severity level
            details: Additional details
            
        Returns:
            Event ID
        """
        event_data = {
            "system_event_type": event_type,
            "description": description,
            "details": details or {}
        }
        
        return self.log_event("SYSTEM_EVENT", event_data, severity)


# Global audit logger instance
audit_logger = AuditLogger()


def get_audit_logger() -> AuditLogger:
    """Get the global audit logger instance."""
    return audit_logger