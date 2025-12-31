"""
Database Schema for Proactive Intelligence System - Module 01

This module defines the SQLite database schema for storing behavioral data,
patterns, and analysis results for the ARCHER SWARM 2.0 system.
"""

import sqlite3
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime
import json

logger = logging.getLogger(__name__)


class ProactiveIntelligenceDB:
    """
    Database manager for the Proactive Intelligence System.
    
    Handles storage and retrieval of behavioral events, patterns, and concerns.
    """
    
    def __init__(self, db_path: Optional[str] = None):
        """
        Initialize the database connection.
        
        Args:
            db_path: Path to SQLite database file. If None, uses default path.
        """
        if db_path is None:
            db_path = "data/proactive_intelligence.db"
        
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Create database connection
        self.conn = sqlite3.connect(str(self.db_path))
        self.conn.execute("PRAGMA foreign_keys = ON")
        
        # Create tables if they don't exist
        self._create_tables()
        
        logger.info(f"Proactive Intelligence Database initialized: {self.db_path}")
    
    def _create_tables(self):
        """Create all necessary tables for the proactive intelligence system."""
        cursor = self.conn.cursor()
        
        # Behavioral Events Table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS behavioral_events (
            event_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            event_type TEXT NOT NULL,
            event_data TEXT NOT NULL,
            timestamp DATETIME NOT NULL,
            source TEXT NOT NULL,
            confidence REAL DEFAULT 1.0,
            processed INTEGER DEFAULT 0,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        """)
        
        # Patterns Table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS patterns (
            pattern_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            pattern_type TEXT NOT NULL,
            pattern_name TEXT NOT NULL,
            description TEXT,
            severity INTEGER DEFAULT 1,
            first_detected DATETIME NOT NULL,
            last_detected DATETIME NOT NULL,
            detection_count INTEGER DEFAULT 1,
            confidence REAL DEFAULT 0.5,
            active INTEGER DEFAULT 1,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        """)
        
        # Pattern Instances Table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS pattern_instances (
            instance_id INTEGER PRIMARY KEY AUTOINCREMENT,
            pattern_id INTEGER NOT NULL,
            event_id INTEGER,
            detection_time DATETIME NOT NULL,
            confidence REAL DEFAULT 0.5,
            context_data TEXT,
            FOREIGN KEY (pattern_id) REFERENCES patterns(pattern_id),
            FOREIGN KEY (event_id) REFERENCES behavioral_events(event_id)
        )
        """)
        
        # Concerns Table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS concerns (
            concern_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            concern_type TEXT NOT NULL,
            concern_level INTEGER NOT NULL,
            description TEXT NOT NULL,
            status TEXT DEFAULT 'open',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            resolved_at DATETIME,
            resolution_notes TEXT
        )
        """)
        
        # Concern Patterns Relationship
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS concern_patterns (
            concern_id INTEGER NOT NULL,
            pattern_id INTEGER NOT NULL,
            relevance REAL DEFAULT 1.0,
            PRIMARY KEY (concern_id, pattern_id),
            FOREIGN KEY (concern_id) REFERENCES concerns(concern_id),
            FOREIGN KEY (pattern_id) REFERENCES patterns(pattern_id)
        )
        """)
        
        # Interventions Table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS interventions (
            intervention_id INTEGER PRIMARY KEY AUTOINCREMENT,
            concern_id INTEGER,
            user_id TEXT NOT NULL,
            intervention_type TEXT NOT NULL,
            intervention_text TEXT,
            delivery_method TEXT NOT NULL,
            scheduled_time DATETIME,
            delivered_time DATETIME,
            status TEXT DEFAULT 'scheduled',
            response TEXT,
            effectiveness INTEGER,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (concern_id) REFERENCES concerns(concern_id)
        )
        """)
        
        # User Preferences Table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_preferences (
            preference_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            preference_key TEXT NOT NULL,
            preference_value TEXT,
            data_type TEXT DEFAULT 'string',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(user_id, preference_key)
        )
        """)
        
        # Pattern Detection Rules Table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS detection_rules (
            rule_id INTEGER PRIMARY KEY AUTOINCREMENT,
            rule_name TEXT NOT NULL,
            rule_type TEXT NOT NULL,
            pattern_type TEXT NOT NULL,
            conditions TEXT NOT NULL,
            threshold REAL DEFAULT 0.7,
            severity INTEGER DEFAULT 1,
            description TEXT,
            active INTEGER DEFAULT 1,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        """)
        
        # Create indexes for performance
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_behavioral_events_user ON behavioral_events(user_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_behavioral_events_type ON behavioral_events(event_type)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_behavioral_events_timestamp ON behavioral_events(timestamp)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_patterns_user ON patterns(user_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_patterns_type ON patterns(pattern_type)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_patterns_active ON patterns(active)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_concerns_user ON concerns(user_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_concerns_status ON concerns(status)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_interventions_status ON interventions(status)")
        
        self.conn.commit()
        
        # Insert default detection rules if none exist
        self._initialize_default_rules()
    
    def _initialize_default_rules(self):
        """Initialize default pattern detection rules."""
        cursor = self.conn.cursor()
        
        # Check if any rules exist
        cursor.execute("SELECT COUNT(*) FROM detection_rules")
        count = cursor.fetchone()[0]
        
        if count == 0:
            logger.info("Initializing default detection rules...")
            
            default_rules = [
                # Sedentary behavior detection
                {
                    "rule_name": "sedentary_behavior",
                    "rule_type": "temporal",
                    "pattern_type": "sedentary",
                    "conditions": json.dumps({
                        "event_type": "vision.posture.sitting",
                        "min_duration_minutes": 60,
                        "max_interruption_minutes": 10
                    }),
                    "threshold": 0.8,
                    "severity": 2,
                    "description": "Detects prolonged sitting periods"
                },
                
                # Poor posture detection
                {
                    "rule_name": "poor_posture",
                    "rule_type": "event_based",
                    "pattern_type": "posture",
                    "conditions": json.dumps({
                        "event_type": "vision.posture.bad",
                        "min_occurrences": 3,
                        "time_window_minutes": 30
                    }),
                    "threshold": 0.7,
                    "severity": 3,
                    "description": "Detects repeated poor posture instances"
                },
                
                # Late night work detection
                {
                    "rule_name": "late_night_work",
                    "rule_type": "temporal",
                    "pattern_type": "sleep",
                    "conditions": json.dumps({
                        "event_type": "vision.user.active",
                        "start_hour": 22,
                        "end_hour": 6,
                        "min_duration_minutes": 30
                    }),
                    "threshold": 0.9,
                    "severity": 2,
                    "description": "Detects work activity during late night hours"
                },
                
                # Frequent snacking detection
                {
                    "rule_name": "frequent_snacking",
                    "rule_type": "frequency",
                    "pattern_type": "nutrition",
                    "conditions": json.dumps({
                        "event_type": "vision.activity.eating",
                        "min_occurrences": 4,
                        "time_window_hours": 2
                    }),
                    "threshold": 0.75,
                    "severity": 1,
                    "description": "Detects frequent eating/snacking behavior"
                },
                
                # Inactivity after long work session
                {
                    "rule_name": "post_work_inactivity",
                    "rule_type": "sequential",
                    "pattern_type": "health",
                    "conditions": json.dumps({
                        "first_event": "vision.activity.working",
                        "second_event": "vision.activity.inactive",
                        "min_first_duration_minutes": 120,
                        "max_gap_minutes": 30
                    }),
                    "threshold": 0.85,
                    "severity": 2,
                    "description": "Detects inactivity after prolonged work sessions"
                }
            ]
            
            for rule in default_rules:
                cursor.execute("""
                INSERT INTO detection_rules 
                (rule_name, rule_type, pattern_type, conditions, threshold, severity, description, active)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    rule["rule_name"],
                    rule["rule_type"],
                    rule["pattern_type"],
                    rule["conditions"],
                    rule["threshold"],
                    rule["severity"],
                    rule["description"],
                    1  # active
                ))
            
            self.conn.commit()
            logger.info(f"Inserted {len(default_rules)} default detection rules")
    
    def close(self):
        """Close the database connection."""
        self.conn.close()
        logger.info("Database connection closed")
    
    # Behavioral Events Methods
    
    def log_behavioral_event(self, user_id: str, event_type: str, 
                           event_data: Dict[str, Any], source: str = "vision",
                           confidence: float = 1.0, timestamp: Optional[str] = None) -> int:
        """
        Log a behavioral event to the database.
        
        Args:
            user_id: User identifier
            event_type: Type of behavioral event
            event_data: Event data as dictionary
            source: Source of the event (vision, manual, etc.)
            confidence: Confidence score (0-1)
            timestamp: Optional timestamp (ISO format), uses current time if None
            
        Returns:
            event_id of the inserted event
        """
        cursor = self.conn.cursor()
        
        if timestamp is None:
            timestamp = datetime.now().isoformat()
        
        cursor.execute("""
        INSERT INTO behavioral_events 
        (user_id, event_type, event_data, timestamp, source, confidence)
        VALUES (?, ?, ?, ?, ?, ?)
        """, (
            user_id,
            event_type,
            json.dumps(event_data),
            timestamp,
            source,
            confidence
        ))
        
        event_id = cursor.lastrowid
        self.conn.commit()
        
        logger.debug(f"Logged behavioral event {event_id}: {event_type}")
        return event_id
    
    def get_behavioral_events(self, user_id: str, event_type: Optional[str] = None,
                             limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        """
        Retrieve behavioral events for a user.
        
        Args:
            user_id: User identifier
            event_type: Optional filter by event type
            limit: Maximum number of events to return
            offset: Offset for pagination
            
        Returns:
            List of behavioral event dictionaries
        """
        cursor = self.conn.cursor()
        
        query = """
        SELECT * FROM behavioral_events 
        WHERE user_id = ?
        """
        params = [user_id]
        
        if event_type:
            query += " AND event_type = ?"
            params.append(event_type)
        
        query += " ORDER BY timestamp DESC LIMIT ? OFFSET ?"
        params.extend([limit, offset])
        
        cursor.execute(query, params)
        
        events = []
        for row in cursor.fetchall():
            event = self._row_to_dict(cursor, row)
            if 'event_data' in event:
                event['event_data'] = json.loads(event['event_data'])
            events.append(event)
        
        return events
    
    def mark_event_processed(self, event_id: int):
        """Mark an event as processed."""
        cursor = self.conn.cursor()
        cursor.execute("""
        UPDATE behavioral_events SET processed = 1 WHERE event_id = ?
        """, (event_id,))
        self.conn.commit()
    
    # Pattern Methods
    
    def create_pattern(self, user_id: str, pattern_type: str, pattern_name: str,
                      description: str = "", severity: int = 1) -> int:
        """
        Create a new pattern record.
        
        Args:
            user_id: User identifier
            pattern_type: Type of pattern
            pattern_name: Name of the pattern
            description: Description of the pattern
            severity: Severity level (1-5)
            
        Returns:
            pattern_id of the created pattern
        """
        cursor = self.conn.cursor()
        
        now = datetime.now().isoformat()
        
        cursor.execute("""
        INSERT INTO patterns 
        (user_id, pattern_type, pattern_name, description, severity, 
         first_detected, last_detected, detection_count, confidence, active)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            user_id,
            pattern_type,
            pattern_name,
            description,
            severity,
            now,
            now,
            1,
            0.5,  # Initial confidence
            1     # Active
        ))
        
        pattern_id = cursor.lastrowid
        self.conn.commit()
        
        logger.info(f"Created new pattern {pattern_id}: {pattern_name}")
        return pattern_id
    
    def update_pattern(self, pattern_id: int, **kwargs):
        """
        Update a pattern record.
        
        Args:
            pattern_id: Pattern ID to update
            **kwargs: Fields to update (e.g., detection_count, confidence, etc.)
        """
        if not kwargs:
            return
        
        cursor = self.conn.cursor()
        
        # Build update query
        set_clauses = []
        params = []
        
        for key, value in kwargs.items():
            if key == 'updated_at':
                value = datetime.now().isoformat()
            set_clauses.append(f"{key} = ?")
            params.append(value)
        
        params.append(pattern_id)
        
        query = f"""
        UPDATE patterns 
        SET {', '.join(set_clauses)} 
        WHERE pattern_id = ?
        """
        
        cursor.execute(query, params)
        self.conn.commit()
        
        logger.debug(f"Updated pattern {pattern_id} with {len(kwargs)} fields")
    
    def log_pattern_instance(self, pattern_id: int, event_id: Optional[int] = None,
                           confidence: float = 0.5, context_data: Optional[Dict] = None) -> int:
        """
        Log an instance of a pattern being detected.
        
        Args:
            pattern_id: ID of the pattern
            event_id: Optional associated event ID
            confidence: Detection confidence (0-1)
            context_data: Additional context data
            
        Returns:
            instance_id of the logged instance
        """
        cursor = self.conn.cursor()
        
        cursor.execute("""
        INSERT INTO pattern_instances 
        (pattern_id, event_id, detection_time, confidence, context_data)
        VALUES (?, ?, ?, ?, ?)
        """, (
            pattern_id,
            event_id,
            datetime.now().isoformat(),
            confidence,
            json.dumps(context_data) if context_data else None
        ))
        
        instance_id = cursor.lastrowid
        
        # Update the pattern's detection count and last_detected
        cursor.execute("""
        UPDATE patterns 
        SET detection_count = detection_count + 1, 
            last_detected = ?, 
            updated_at = ?
        WHERE pattern_id = ?
        """, (
            datetime.now().isoformat(),
            datetime.now().isoformat(),
            pattern_id
        ))
        
        self.conn.commit()
        
        logger.debug(f"Logged pattern instance {instance_id} for pattern {pattern_id}")
        return instance_id
    
    def get_patterns(self, user_id: str, pattern_type: Optional[str] = None,
                    active_only: bool = True) -> List[Dict[str, Any]]:
        """
        Retrieve patterns for a user.
        
        Args:
            user_id: User identifier
            pattern_type: Optional filter by pattern type
            active_only: Only return active patterns
            
        Returns:
            List of pattern dictionaries
        """
        cursor = self.conn.cursor()
        
        query = """
        SELECT * FROM patterns 
        WHERE user_id = ?
        """
        params = [user_id]
        
        if pattern_type:
            query += " AND pattern_type = ?"
            params.append(pattern_type)
        
        if active_only:
            query += " AND active = 1"
        
        query += " ORDER BY severity DESC, last_detected DESC"
        
        cursor.execute(query, params)
        
        patterns = []
        for row in cursor.fetchall():
            pattern = self._row_to_dict(cursor, row)
            patterns.append(pattern)
        
        return patterns
    
    def get_pattern_instances(self, pattern_id: int, limit: int = 50) -> List[Dict[str, Any]]:
        """
        Get instances of a specific pattern.
        
        Args:
            pattern_id: Pattern ID
            limit: Maximum number of instances to return
            
        Returns:
            List of pattern instance dictionaries
        """
        cursor = self.conn.cursor()
        
        cursor.execute("""
        SELECT * FROM pattern_instances 
        WHERE pattern_id = ?
        ORDER BY detection_time DESC 
        LIMIT ?
        """, (pattern_id, limit))
        
        instances = []
        for row in cursor.fetchall():
            instance = self._row_to_dict(cursor, row)
            if 'context_data' in instance and instance['context_data']:
                instance['context_data'] = json.loads(instance['context_data'])
            instances.append(instance)
        
        return instances
    
    # Concern Methods
    
    def create_concern(self, user_id: str, concern_type: str, concern_level: int,
                      description: str) -> int:
        """
        Create a new concern record.
        
        Args:
            user_id: User identifier
            concern_type: Type of concern
            concern_level: Level of concern (1-5)
            description: Description of the concern
            
        Returns:
            concern_id of the created concern
        """
        cursor = self.conn.cursor()
        
        now = datetime.now().isoformat()
        
        cursor.execute("""
        INSERT INTO concerns 
        (user_id, concern_type, concern_level, description, status, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            user_id,
            concern_type,
            concern_level,
            description,
            'open',
            now,
            now
        ))
        
        concern_id = cursor.lastrowid
        self.conn.commit()
        
        logger.info(f"Created new concern {concern_id}: {concern_type}")
        return concern_id
    
    def link_concern_to_pattern(self, concern_id: int, pattern_id: int, relevance: float = 1.0):
        """
        Link a concern to a pattern.
        
        Args:
            concern_id: Concern ID
            pattern_id: Pattern ID
            relevance: Relevance score (0-1)
        """
        cursor = self.conn.cursor()
        
        cursor.execute("""
        INSERT OR REPLACE INTO concern_patterns 
        (concern_id, pattern_id, relevance)
        VALUES (?, ?, ?)
        """, (concern_id, pattern_id, relevance))
        
        self.conn.commit()
        logger.debug(f"Linked concern {concern_id} to pattern {pattern_id}")
    
    def get_open_concerns(self, user_id: str) -> List[Dict[str, Any]]:
        """
        Get all open concerns for a user.
        
        Args:
            user_id: User identifier
            
        Returns:
            List of concern dictionaries
        """
        cursor = self.conn.cursor()
        
        cursor.execute("""
        SELECT * FROM concerns 
        WHERE user_id = ? AND status = 'open'
        ORDER BY concern_level DESC, created_at DESC
        """, (user_id,))
        
        concerns = []
        for row in cursor.fetchall():
            concern = self._row_to_dict(cursor, row)
            concerns.append(concern)
        
        return concerns
    
    def resolve_concern(self, concern_id: int, resolution_notes: str = ""):
        """
        Mark a concern as resolved.
        
        Args:
            concern_id: Concern ID to resolve
            resolution_notes: Notes about the resolution
        """
        cursor = self.conn.cursor()
        
        now = datetime.now().isoformat()
        
        cursor.execute("""
        UPDATE concerns 
        SET status = 'resolved', 
            resolved_at = ?, 
            resolution_notes = ?, 
            updated_at = ?
        WHERE concern_id = ?
        """, (now, resolution_notes, now, concern_id))
        
        self.conn.commit()
        logger.info(f"Resolved concern {concern_id}")
    
    # Intervention Methods
    
    def schedule_intervention(self, concern_id: int, user_id: str, 
                            intervention_type: str, intervention_text: str,
                            delivery_method: str, scheduled_time: Optional[datetime] = None) -> int:
        """
        Schedule an intervention.
        
        Args:
            concern_id: Associated concern ID (optional)
            user_id: User identifier
            intervention_type: Type of intervention
            intervention_text: Text/content of intervention
            delivery_method: How to deliver (voice, gui, notification)
            scheduled_time: When to deliver (None for immediate)
            
        Returns:
            intervention_id of the scheduled intervention
        """
        cursor = self.conn.cursor()
        
        now = datetime.now().isoformat()
        scheduled_time_str = scheduled_time.isoformat() if scheduled_time else None
        
        cursor.execute("""
        INSERT INTO interventions 
        (concern_id, user_id, intervention_type, intervention_text, 
         delivery_method, scheduled_time, status, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            concern_id,
            user_id,
            intervention_type,
            intervention_text,
            delivery_method,
            scheduled_time_str,
            'scheduled',
            now,
            now
        ))
        
        intervention_id = cursor.lastrowid
        self.conn.commit()
        
        logger.info(f"Scheduled intervention {intervention_id}: {intervention_type}")
        return intervention_id
    
    def mark_intervention_delivered(self, intervention_id: int, response: str = "", 
                                   effectiveness: Optional[int] = None):
        """
        Mark an intervention as delivered.
        
        Args:
            intervention_id: Intervention ID
            response: User response (if any)
            effectiveness: Effectiveness score (1-5)
        """
        cursor = self.conn.cursor()
        
        now = datetime.now().isoformat()
        
        cursor.execute("""
        UPDATE interventions 
        SET status = 'delivered', 
            delivered_time = ?, 
            response = ?, 
            effectiveness = ?, 
            updated_at = ?
        WHERE intervention_id = ?
        """, (now, response, effectiveness, now, intervention_id))
        
        self.conn.commit()
        logger.info(f"Marked intervention {intervention_id} as delivered")
    
    def get_pending_interventions(self, user_id: str) -> List[Dict[str, Any]]:
        """
        Get all pending interventions for a user.
        
        Args:
            user_id: User identifier
            
        Returns:
            List of intervention dictionaries
        """
        cursor = self.conn.cursor()
        
        now = datetime.now().isoformat()
        
        cursor.execute("""
        SELECT * FROM interventions 
        WHERE user_id = ? 
        AND status = 'scheduled'
        AND (scheduled_time IS NULL OR scheduled_time <= ?)
        ORDER BY 
            CASE WHEN scheduled_time IS NULL THEN 0 ELSE 1 END, 
            scheduled_time ASC
        """, (user_id, now))
        
        interventions = []
        for row in cursor.fetchall():
            intervention = self._row_to_dict(cursor, row)
            interventions.append(intervention)
        
        return interventions
    
    # Detection Rules Methods
    
    def get_detection_rules(self, rule_type: Optional[str] = None, 
                           pattern_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Get detection rules.
        
        Args:
            rule_type: Filter by rule type
            pattern_type: Filter by pattern type
            
        Returns:
            List of detection rule dictionaries
        """
        cursor = self.conn.cursor()
        
        query = """
        SELECT * FROM detection_rules 
        WHERE active = 1
        """
        params = []
        
        if rule_type:
            query += " AND rule_type = ?"
            params.append(rule_type)
        
        if pattern_type:
            query += " AND pattern_type = ?"
            params.append(pattern_type)
        
        query += " ORDER BY rule_name"
        
        cursor.execute(query, params)
        
        rules = []
        for row in cursor.fetchall():
            rule = self._row_to_dict(cursor, row)
            if 'conditions' in rule:
                rule['conditions'] = json.loads(rule['conditions'])
            rules.append(rule)
        
        return rules
    
    # Utility Methods
    
    def _row_to_dict(self, cursor: sqlite3.Cursor, row: Tuple) -> Dict[str, Any]:
        """Convert a database row to a dictionary."""
        return {col[0]: row[i] for i, col in enumerate(cursor.description)}
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit - close connection."""
        self.close()
        return False