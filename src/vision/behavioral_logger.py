"""
Behavioral Logger Module

Logs analyzed behaviors to proactive database:
- Eating events
- Activity type  
- Posture data
- Mood indicators
- Screen content

Builds time-series behavioral data for proactive monitoring.
"""

import sqlite3
import json
import time
import logging
from datetime import datetime
from typing import Dict, Any, Optional
import os

logger = logging.getLogger(__name__)


class BehavioralLogger:
    def __init__(self, db_path: str = "behavioral_data.db"):
        """Initialize behavioral logger with SQLite database."""
        self.db_path = db_path
        self._initialize_database()
        logger.info(f"Behavioral Logger initialized with database: {db_path}")

    def _initialize_database(self):
        """Create database tables if they don't exist."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Create main behavioral events table
                cursor.execute("""
                CREATE TABLE IF NOT EXISTS behavioral_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME NOT NULL,
                    event_type TEXT NOT NULL,
                    event_data TEXT NOT NULL,
                    confidence REAL,
                    source TEXT
                )
                """)
                
                # Create time-series data table
                cursor.execute("""
                CREATE TABLE IF NOT EXISTS time_series_data (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME NOT NULL,
                    metric_name TEXT NOT NULL,
                    metric_value REAL,
                    context TEXT
                )
                """)
                
                # Create screen content table
                cursor.execute("""
                CREATE TABLE IF NOT EXISTS screen_content (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME NOT NULL,
                    content_type TEXT,
                    content_summary TEXT,
                    application TEXT,
                    window_title TEXT
                )
                """)
                
                # Create indexes for faster queries
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_behavioral_timestamp ON behavioral_events(timestamp)")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_behavioral_type ON behavioral_events(event_type)")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_timeseries_timestamp ON time_series_data(timestamp)")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_timeseries_metric ON time_series_data(metric_name)")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_screen_timestamp ON screen_content(timestamp)")
                
                conn.commit()
                logger.info("Database tables initialized successfully")
                
        except Exception as e:
            logger.error(f"Failed to initialize database: {e}")
            raise

    def log_event(self, event_type: str, event_data: Dict[str, Any], 
                  confidence: Optional[float] = None, source: str = "vision"):
        """Log a behavioral event to the database."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                timestamp = datetime.now().isoformat()
                event_data_json = json.dumps(event_data)
                
                cursor.execute("""
                INSERT INTO behavioral_events (timestamp, event_type, event_data, confidence, source)
                VALUES (?, ?, ?, ?, ?)
                """, (timestamp, event_type, event_data_json, confidence, source))
                
                conn.commit()
                logger.debug(f"Logged behavioral event: {event_type}")
                
        except Exception as e:
            logger.error(f"Failed to log behavioral event: {e}")

    def log_time_series(self, metric_name: str, metric_value: float, 
                       context: Optional[str] = None):
        """Log time-series metric data."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                timestamp = datetime.now().isoformat()
                
                cursor.execute("""
                INSERT INTO time_series_data (timestamp, metric_name, metric_value, context)
                VALUES (?, ?, ?, ?)
                """, (timestamp, metric_name, metric_value, context))
                
                conn.commit()
                logger.debug(f"Logged time-series data: {metric_name} = {metric_value}")
                
        except Exception as e:
            logger.error(f"Failed to log time-series data: {e}")

    def log_screen_content(self, content_type: str, content_summary: str,
                          application: Optional[str] = None,
                          window_title: Optional[str] = None):
        """Log screen content analysis."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                timestamp = datetime.now().isoformat()
                
                cursor.execute("""
                INSERT INTO screen_content (timestamp, content_type, content_summary, application, window_title)
                VALUES (?, ?, ?, ?, ?)
                """, (timestamp, content_type, content_summary, application, window_title))
                
                conn.commit()
                logger.debug(f"Logged screen content: {content_type}")
                
        except Exception as e:
            logger.error(f"Failed to log screen content: {e}")

    def get_recent_events(self, hours: int = 24, event_type: Optional[str] = None) -> list:
        """Get recent behavioral events."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Calculate timestamp threshold
                threshold_time = datetime.now().timestamp() - (hours * 3600)
                threshold_str = datetime.fromtimestamp(threshold_time).isoformat()
                
                if event_type:
                    cursor.execute("""
                    SELECT timestamp, event_type, event_data, confidence, source
                    FROM behavioral_events
                    WHERE timestamp >= ? AND event_type = ?
                    ORDER BY timestamp DESC
                    """, (threshold_str, event_type))
                else:
                    cursor.execute("""
                    SELECT timestamp, event_type, event_data, confidence, source
                    FROM behavioral_events
                    WHERE timestamp >= ?
                    ORDER BY timestamp DESC
                    """, (threshold_str,))
                
                events = []
                for row in cursor.fetchall():
                    events.append({
                        "timestamp": row[0],
                        "event_type": row[1],
                        "event_data": json.loads(row[2]),
                        "confidence": row[3],
                        "source": row[4]
                    })
                
                return events
                
        except Exception as e:
            logger.error(f"Failed to get recent events: {e}")
            return []

    def get_time_series_data(self, metric_name: str, hours: int = 24) -> list:
        """Get time-series data for a specific metric."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Calculate timestamp threshold
                threshold_time = datetime.now().timestamp() - (hours * 3600)
                threshold_str = datetime.fromtimestamp(threshold_time).isoformat()
                
                cursor.execute("""
                SELECT timestamp, metric_name, metric_value, context
                FROM time_series_data
                WHERE timestamp >= ? AND metric_name = ?
                ORDER BY timestamp ASC
                """, (threshold_str, metric_name))
                
                data = []
                for row in cursor.fetchall():
                    data.append({
                        "timestamp": row[0],
                        "metric_name": row[1],
                        "metric_value": row[2],
                        "context": row[3]
                    })
                
                return data
                
        except Exception as e:
            logger.error(f"Failed to get time-series data: {e}")
            return []

    def get_behavioral_patterns(self, hours: int = 24) -> Dict[str, Any]:
        """Analyze and return behavioral patterns from recent data."""
        try:
            # Get recent events
            events = self.get_recent_events(hours)
            
            # Analyze patterns
            patterns = {
                "total_events": len(events),
                "event_types": {},
                "emotion_distribution": {},
                "posture_distribution": {},
                "activity_distribution": {}
            }
            
            for event in events:
                event_type = event["event_type"]
                event_data = event["event_data"]
                
                # Count event types
                patterns["event_types"][event_type] = patterns["event_types"].get(event_type, 0) + 1
                
                # Analyze emotion events
                if event_type == "emotion_detected":
                    emotion = event_data.get("emotion", "unknown")
                    patterns["emotion_distribution"][emotion] = patterns["emotion_distribution"].get(emotion, 0) + 1
                
                # Analyze posture events
                elif event_type == "posture_detected":
                    posture = event_data.get("posture", "unknown")
                    patterns["posture_distribution"][posture] = patterns["posture_distribution"].get(posture, 0) + 1
                
                # Analyze activity events
                elif event_type == "activity_detected":
                    activity = event_data.get("activity", "unknown")
                    patterns["activity_distribution"][activity] = patterns["activity_distribution"].get(activity, 0) + 1
            
            return patterns
            
        except Exception as e:
            logger.error(f"Failed to analyze behavioral patterns: {e}")
            return {}

    def cleanup_old_data(self, days: int = 30):
        """Clean up old data to prevent database bloat."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Calculate threshold timestamp
                threshold_time = datetime.now().timestamp() - (days * 86400)
                threshold_str = datetime.fromtimestamp(threshold_time).isoformat()
                
                # Delete old behavioral events
                cursor.execute("""
                DELETE FROM behavioral_events WHERE timestamp < ?
                """, (threshold_str,))
                
                # Delete old time-series data
                cursor.execute("""
                DELETE FROM time_series_data WHERE timestamp < ?
                """, (threshold_str,))
                
                # Delete old screen content
                cursor.execute("""
                DELETE FROM screen_content WHERE timestamp < ?
                """, (threshold_str,))
                
                conn.commit()
                logger.info(f"Cleaned up data older than {days} days")
                
        except Exception as e:
            logger.error(f"Failed to cleanup old data: {e}")

    def export_data(self, output_file: str):
        """Export all behavioral data to a JSON file."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Get all behavioral events
                cursor.execute("SELECT timestamp, event_type, event_data, confidence, source FROM behavioral_events")
                events = []
                for row in cursor.fetchall():
                    events.append({
                        "timestamp": row[0],
                        "event_type": row[1],
                        "event_data": json.loads(row[2]),
                        "confidence": row[3],
                        "source": row[4]
                    })
                
                # Get all time-series data
                cursor.execute("SELECT timestamp, metric_name, metric_value, context FROM time_series_data")
                time_series = []
                for row in cursor.fetchall():
                    time_series.append({
                        "timestamp": row[0],
                        "metric_name": row[1],
                        "metric_value": row[2],
                        "context": row[3]
                    })
                
                # Get all screen content
                cursor.execute("SELECT timestamp, content_type, content_summary, application, window_title FROM screen_content")
                screen_content = []
                for row in cursor.fetchall():
                    screen_content.append({
                        "timestamp": row[0],
                        "content_type": row[1],
                        "content_summary": row[2],
                        "application": row[3],
                        "window_title": row[4]
                    })
                
                # Export to JSON
                export_data = {
                    "behavioral_events": events,
                    "time_series_data": time_series,
                    "screen_content": screen_content,
                    "export_timestamp": datetime.now().isoformat()
                }
                
                with open(output_file, "w") as f:
                    json.dump(export_data, f, indent=2)
                
                logger.info(f"Exported behavioral data to {output_file}")
                
        except Exception as e:
            logger.error(f"Failed to export data: {e}")

    def close(self):
        """Close database connections."""
        # SQLite automatically closes connections when going out of scope
        pass