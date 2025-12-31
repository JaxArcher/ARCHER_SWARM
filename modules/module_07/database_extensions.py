"""
Database Extensions for ARCHER SWARM 2.0 - Module 07

This module extends the proactive intelligence database with additional tables
for enhanced functionality including:
- User baseline profiles
- Agent effectiveness tracking  
- Intervention history
- System performance metrics
"""

import sqlite3
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime
import json

logger = logging.getLogger(__name__)


class DatabaseExtensions:
    """
    Database extensions for the Proactive Intelligence System.
    
    Adds 4 new tables to extend the functionality of the proactive intelligence database.
    """
    
    def __init__(self, db_path: Optional[str] = None):
        """
        Initialize the database extensions.
        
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
        
        # Create extension tables if they don't exist
        self._create_extension_tables()
        
        logger.info(f"Database Extensions initialized: {self.db_path}")
    
    def _create_extension_tables(self):
        """Create all extension tables for the proactive intelligence system."""
        cursor = self.conn.cursor()
        
        # 1. User Baseline Profiles Table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_baseline_profiles (
            profile_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            category TEXT NOT NULL,
            metric TEXT NOT NULL,
            typical_value TEXT NOT NULL,
            confidence REAL DEFAULT 0.8,
            last_updated DATETIME DEFAULT CURRENT_TIMESTAMP,
            data_source TEXT,
            notes TEXT,
            UNIQUE(user_id, category, metric)
        )
        """)
        
        # 2. Agent Effectiveness Tracking Table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS agent_effectiveness (
            effectiveness_id INTEGER PRIMARY KEY AUTOINCREMENT,
            agent TEXT NOT NULL,
            user_id TEXT NOT NULL,
            measured_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            effectiveness_score REAL NOT NULL,
            interaction_count INTEGER DEFAULT 1,
            success_rate REAL DEFAULT 0.0,
            user_feedback TEXT,
            context TEXT
        )
        """)
        
        # 3. Intervention History Table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS intervention_history (
            history_id INTEGER PRIMARY KEY AUTOINCREMENT,
            intervention_id INTEGER,
            user_id TEXT NOT NULL,
            intervention_type TEXT NOT NULL,
            delivered_at DATETIME NOT NULL,
            response TEXT,
            effectiveness_score INTEGER,
            follow_up_required INTEGER DEFAULT 0,
            follow_up_notes TEXT,
            resolved_at DATETIME,
            FOREIGN KEY (intervention_id) REFERENCES interventions(intervention_id)
        )
        """)
        
        # 4. System Performance Metrics Table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS system_performance_metrics (
            metric_id INTEGER PRIMARY KEY AUTOINCREMENT,
            metric_name TEXT NOT NULL,
            metric_value REAL NOT NULL,
            recorded_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            component TEXT,
            notes TEXT
        )
        """)
        
        # Create indexes for performance
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_baseline_user ON user_baseline_profiles(user_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_baseline_category ON user_baseline_profiles(category)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_agent_effectiveness ON agent_effectiveness(agent, user_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_intervention_history_user ON intervention_history(user_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_intervention_history_date ON intervention_history(delivered_at)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_performance_metrics ON system_performance_metrics(metric_name)")
        
        self.conn.commit()
        
        # Initialize default baseline profiles if none exist
        self._initialize_default_baselines()
    
    def _initialize_default_baselines(self):
        """Initialize default baseline profiles for new users."""
        cursor = self.conn.cursor()
        
        # Check if any baselines exist
        cursor.execute("SELECT COUNT(*) FROM user_baseline_profiles")
        count = cursor.fetchone()[0]
        
        if count == 0:
            logger.info("Initializing default baseline profiles...")
            
            default_baselines = [
                # Sleep patterns
                {
                    "user_id": "default",
                    "category": "sleep",
                    "metric": "average_sleep_duration",
                    "typical_value": "480",  # 8 hours in minutes
                    "confidence": 0.9,
                    "data_source": "health_standards"
                },
                {
                    "user_id": "default",
                    "category": "sleep",
                    "metric": "sleep_regularity",
                    "typical_value": "0.85",  # 0-1 scale
                    "confidence": 0.8,
                    "data_source": "health_standards"
                },
                
                # Activity patterns
                {
                    "user_id": "default",
                    "category": "activity",
                    "metric": "daily_steps",
                    "typical_value": "5000",
                    "confidence": 0.7,
                    "data_source": "health_standards"
                },
                {
                    "user_id": "default",
                    "category": "activity",
                    "metric": "sedentary_time_limit",
                    "typical_value": "60",  # 60 minutes max sedentary
                    "confidence": 0.85,
                    "data_source": "health_standards"
                },
                
                # Nutrition patterns
                {
                    "user_id": "default",
                    "category": "nutrition",
                    "metric": "meals_per_day",
                    "typical_value": "3",
                    "confidence": 0.9,
                    "data_source": "health_standards"
                },
                {
                    "user_id": "default",
                    "category": "nutrition",
                    "metric": "vegetable_servings",
                    "typical_value": "5",
                    "confidence": 0.8,
                    "data_source": "health_standards"
                },
                
                # Work patterns
                {
                    "user_id": "default",
                    "category": "work",
                    "metric": "max_work_hours",
                    "typical_value": "8",
                    "confidence": 0.75,
                    "data_source": "health_standards"
                },
                {
                    "user_id": "default",
                    "category": "work",
                    "metric": "breaks_per_hour",
                    "typical_value": "0.2",  # 1 break every 5 hours
                    "confidence": 0.7,
                    "data_source": "health_standards"
                }
            ]
            
            for baseline in default_baselines:
                cursor.execute("""
                INSERT INTO user_baseline_profiles 
                (user_id, category, metric, typical_value, confidence, data_source, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    baseline["user_id"],
                    baseline["category"],
                    baseline["metric"],
                    baseline["typical_value"],
                    baseline["confidence"],
                    baseline["data_source"],
                    baseline.get("notes", "")
                ))
            
            self.conn.commit()
            logger.info(f"Inserted {len(default_baselines)} default baseline profiles")
    
    def close(self):
        """Close the database connection."""
        self.conn.close()
        logger.info("Database connection closed")
    
    # User Baseline Profiles Methods
    
    def get_user_baseline(self, user_id: str, category: Optional[str] = None,
                         metric: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Get baseline profiles for a user.
        
        Args:
            user_id: User identifier
            category: Optional filter by category
            metric: Optional filter by specific metric
            
        Returns:
            List of baseline profile dictionaries
        """
        cursor = self.conn.cursor()
        
        query = """
        SELECT * FROM user_baseline_profiles 
        WHERE user_id = ?
        """
        params = [user_id]
        
        if category:
            query += " AND category = ?"
            params.append(category)
        
        if metric:
            query += " AND metric = ?"
            params.append(metric)
        
        query += " ORDER BY category, metric"
        
        cursor.execute(query, params)
        
        baselines = []
        for row in cursor.fetchall():
            baseline = self._row_to_dict(cursor, row)
            baselines.append(baseline)
        
        return baselines
    
    def update_user_baseline(self, user_id: str, category: str, metric: str,
                            typical_value: str, confidence: float = 0.8,
                            data_source: str = "system", notes: str = "") -> int:
        """
        Update or create a user baseline profile.
        
        Args:
            user_id: User identifier
            category: Category of the baseline
            metric: Specific metric name
            typical_value: Typical value for this metric
            confidence: Confidence in this baseline (0-1)
            data_source: Source of the data
            notes: Additional notes
            
        Returns:
            profile_id of the updated/created baseline
        """
        cursor = self.conn.cursor()
        
        now = datetime.now().isoformat()
        
        cursor.execute("""
        INSERT OR REPLACE INTO user_baseline_profiles 
        (user_id, category, metric, typical_value, confidence, last_updated, data_source, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            user_id,
            category,
            metric,
            typical_value,
            confidence,
            now,
            data_source,
            notes
        ))
        
        profile_id = cursor.lastrowid
        self.conn.commit()
        
        logger.info(f"Updated baseline profile {profile_id}: {category}.{metric}")
        return profile_id
    
    # Agent Effectiveness Methods
    
    def log_agent_effectiveness(self, agent: str, user_id: str,
                               effectiveness_score: float,
                               context: str = "",
                               user_feedback: str = "") -> int:
        """
        Log agent effectiveness measurement.
        
        Args:
            agent: Agent name
            user_id: User identifier
            effectiveness_score: Effectiveness score (0-1)
            context: Context of the interaction
            user_feedback: User feedback text
            
        Returns:
            effectiveness_id of the logged measurement
        """
        cursor = self.conn.cursor()
        
        now = datetime.now().isoformat()
        
        cursor.execute("""
        INSERT INTO agent_effectiveness 
        (agent, user_id, measured_at, effectiveness_score, context, user_feedback)
        VALUES (?, ?, ?, ?, ?, ?)
        """, (
            agent,
            user_id,
            now,
            effectiveness_score,
            context,
            user_feedback
        ))
        
        effectiveness_id = cursor.lastrowid
        self.conn.commit()
        
        logger.debug(f"Logged agent effectiveness {effectiveness_id}: {agent}")
        return effectiveness_id
    
    def get_agent_effectiveness(self, agent: Optional[str] = None,
                               user_id: Optional[str] = None,
                               limit: int = 100) -> List[Dict[str, Any]]:
        """
        Get agent effectiveness measurements.
        
        Args:
            agent: Optional filter by agent name
            user_id: Optional filter by user ID
            limit: Maximum number of records to return
            
        Returns:
            List of effectiveness measurement dictionaries
        """
        cursor = self.conn.cursor()
        
        query = """
        SELECT * FROM agent_effectiveness
        """
        params = []
        
        conditions = []
        if agent:
            conditions.append("agent = ?")
            params.append(agent)
        
        if user_id:
            conditions.append("user_id = ?")
            params.append(user_id)
        
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        
        query += " ORDER BY measured_at DESC LIMIT ?"
        params.append(limit)
        
        cursor.execute(query, params)
        
        measurements = []
        for row in cursor.fetchall():
            measurement = self._row_to_dict(cursor, row)
            measurements.append(measurement)
        
        return measurements
    
    # Intervention History Methods
    
    def log_intervention_outcome(self, intervention_id: int, user_id: str,
                                response: str = "",
                                effectiveness_score: Optional[int] = None,
                                follow_up_required: bool = False,
                                follow_up_notes: str = "") -> int:
        """
        Log the outcome of an intervention.
        
        Args:
            intervention_id: Intervention ID
            user_id: User identifier
            response: User response
            effectiveness_score: Effectiveness score (1-5)
            follow_up_required: Whether follow-up is needed
            follow_up_notes: Notes about follow-up
            
        Returns:
            history_id of the logged outcome
        """
        cursor = self.conn.cursor()
        
        now = datetime.now().isoformat()
        
        cursor.execute("""
        INSERT INTO intervention_history 
        (intervention_id, user_id, intervention_type, delivered_at, 
         response, effectiveness_score, follow_up_required, follow_up_notes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            intervention_id,
            user_id,
            "proactive",  # Will be updated with actual type
            now,
            response,
            effectiveness_score,
            1 if follow_up_required else 0,
            follow_up_notes
        ))
        
        history_id = cursor.lastrowid
        
        # Update the intervention type from the interventions table
        cursor.execute("""
        SELECT intervention_type FROM interventions WHERE intervention_id = ?
        """, (intervention_id,))
        
        result = cursor.fetchone()
        if result:
            intervention_type = result[0]
            cursor.execute("""
            UPDATE intervention_history 
            SET intervention_type = ? 
            WHERE history_id = ?
            """, (intervention_type, history_id))
        
        self.conn.commit()
        
        logger.info(f"Logged intervention outcome {history_id} for intervention {intervention_id}")
        return history_id
    
    def get_intervention_history(self, user_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """
        Get intervention history for a user.
        
        Args:
            user_id: User identifier
            limit: Maximum number of records to return
            
        Returns:
            List of intervention history dictionaries
        """
        cursor = self.conn.cursor()
        
        cursor.execute("""
        SELECT * FROM intervention_history 
        WHERE user_id = ?
        ORDER BY delivered_at DESC 
        LIMIT ?
        """, (user_id, limit))
        
        history = []
        for row in cursor.fetchall():
            record = self._row_to_dict(cursor, row)
            history.append(record)
        
        return history
    
    # System Performance Methods
    
    def log_system_metric(self, metric_name: str, metric_value: float,
                         component: str = "system", notes: str = "") -> int:
        """
        Log a system performance metric.
        
        Args:
            metric_name: Name of the metric
            metric_value: Value of the metric
            component: Component being measured
            notes: Additional notes
            
        Returns:
            metric_id of the logged metric
        """
        cursor = self.conn.cursor()
        
        now = datetime.now().isoformat()
        
        cursor.execute("""
        INSERT INTO system_performance_metrics 
        (metric_name, metric_value, recorded_at, component, notes)
        VALUES (?, ?, ?, ?, ?)
        """, (
            metric_name,
            metric_value,
            now,
            component,
            notes
        ))
        
        metric_id = cursor.lastrowid
        self.conn.commit()
        
        logger.debug(f"Logged system metric {metric_id}: {metric_name}")
        return metric_id
    
    def get_system_metrics(self, metric_name: Optional[str] = None,
                          limit: int = 100) -> List[Dict[str, Any]]:
        """
        Get system performance metrics.
        
        Args:
            metric_name: Optional filter by metric name
            limit: Maximum number of records to return
            
        Returns:
            List of system metric dictionaries
        """
        cursor = self.conn.cursor()
        
        query = """
        SELECT * FROM system_performance_metrics
        """
        params = []
        
        if metric_name:
            query += " WHERE metric_name = ?"
            params.append(metric_name)
        
        query += " ORDER BY recorded_at DESC LIMIT ?"
        params.append(limit)
        
        cursor.execute(query, params)
        
        metrics = []
        for row in cursor.fetchall():
            metric = self._row_to_dict(cursor, row)
            metrics.append(metric)
        
        return metrics
    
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