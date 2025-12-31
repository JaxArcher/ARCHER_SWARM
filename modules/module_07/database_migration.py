"""
Database Migration Script for ARCHER SWARM 2.0 - Module 07

This script handles database migrations, including:
- Creating the complete database schema
- Adding indexes for performance optimization
- Backup and restore functionality
"""

import sqlite3
import logging
import os
import json
from pathlib import Path
from typing import Optional, List, Dict, Any
from datetime import datetime

logger = logging.getLogger(__name__)


class DatabaseMigration:
    """
    Database migration manager for ARCHER SWARM 2.0.
    
    Handles schema creation, migrations, and backup/restore operations.
    """
    
    def __init__(self, db_path: Optional[str] = None):
        """
        Initialize the database migration manager.
        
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
        
        logger.info(f"Database Migration initialized: {self.db_path}")
    
    def create_complete_schema(self):
        """Create the complete database schema including base tables and extensions."""
        cursor = self.conn.cursor()
        
        # Create base tables from Module 01
        self._create_base_tables(cursor)
        
        # Create extension tables from Module 07
        self._create_extension_tables(cursor)
        
        # Create all indexes
        self._create_indexes(cursor)
        
        # Initialize default data
        self._initialize_default_data(cursor)
        
        self.conn.commit()
        logger.info("Complete database schema created successfully")
    
    def _create_base_tables(self, cursor: sqlite3.Cursor):
        """Create base tables from Module 01."""
        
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
    
    def _create_extension_tables(self, cursor: sqlite3.Cursor):
        """Create extension tables from Module 07."""
        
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
    
    def _create_indexes(self, cursor: sqlite3.Cursor):
        """Create all indexes for performance optimization."""
        
        # Base table indexes
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_behavioral_events_user ON behavioral_events(user_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_behavioral_events_type ON behavioral_events(event_type)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_behavioral_events_timestamp ON behavioral_events(timestamp)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_patterns_user ON patterns(user_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_patterns_type ON patterns(pattern_type)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_patterns_active ON patterns(active)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_concerns_user ON concerns(user_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_concerns_status ON concerns(status)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_interventions_status ON interventions(status)")
        
        # Extension table indexes
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_baseline_user ON user_baseline_profiles(user_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_baseline_category ON user_baseline_profiles(category)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_agent_effectiveness ON agent_effectiveness(agent, user_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_intervention_history_user ON intervention_history(user_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_intervention_history_date ON intervention_history(delivered_at)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_performance_metrics ON system_performance_metrics(metric_name)")
    
    def _initialize_default_data(self, cursor: sqlite3.Cursor):
        """Initialize default data for the database."""
        
        # Check if any detection rules exist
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
            
            logger.info(f"Inserted {len(default_rules)} default detection rules")
        
        # Check if any baseline profiles exist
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
            
            logger.info(f"Inserted {len(default_baselines)} default baseline profiles")
    
    def backup_database(self, backup_path: str) -> bool:
        """
        Create a backup of the database.
        
        Args:
            backup_path: Path to save the backup file
            
        Returns:
            True if backup was successful, False otherwise
        """
        try:
            # Close current connection
            self.conn.close()
            
            # Create backup by copying the file
            backup_path_obj = Path(backup_path)
            backup_path_obj.parent.mkdir(parents=True, exist_ok=True)
            
            import shutil
            shutil.copy2(str(self.db_path), str(backup_path_obj))
            
            # Reopen connection
            self.conn = sqlite3.connect(str(self.db_path))
            self.conn.execute("PRAGMA foreign_keys = ON")
            
            logger.info(f"Database backup created: {backup_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to create database backup: {e}")
            # Reopen connection if it was closed
            if self.conn is None or self.conn.closed:
                self.conn = sqlite3.connect(str(self.db_path))
                self.conn.execute("PRAGMA foreign_keys = ON")
            return False
    
    def restore_database(self, backup_path: str) -> bool:
        """
        Restore database from a backup.
        
        Args:
            backup_path: Path to the backup file
            
        Returns:
            True if restore was successful, False otherwise
        """
        try:
            # Close current connection
            self.conn.close()
            
            # Create backup of current database before restoring
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            current_backup = str(self.db_path) + f".backup_{timestamp}"
            
            import shutil
            if self.db_path.exists():
                shutil.copy2(str(self.db_path), current_backup)
                logger.info(f"Created backup of current database: {current_backup}")
            
            # Restore from backup
            shutil.copy2(backup_path, str(self.db_path))
            
            # Reopen connection
            self.conn = sqlite3.connect(str(self.db_path))
            self.conn.execute("PRAGMA foreign_keys = ON")
            
            logger.info(f"Database restored from: {backup_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to restore database: {e}")
            # Reopen connection if it was closed
            if self.conn is None or self.conn.closed:
                self.conn = sqlite3.connect(str(self.db_path))
                self.conn.execute("PRAGMA foreign_keys = ON")
            return False
    
    def get_database_schema(self) -> Dict[str, Any]:
        """
        Get the current database schema information.
        
        Returns:
            Dictionary containing schema information
        """
        cursor = self.conn.cursor()
        
        # Get all tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
        tables = [row[0] for row in cursor.fetchall()]
        
        # Get table schemas
        table_schemas = {}
        for table in tables:
            cursor.execute(f"PRAGMA table_info({table})")
            columns = cursor.fetchall()
            table_schemas[table] = [
                {
                    "name": col[1],
                    "type": col[2],
                    "notnull": bool(col[3]),
                    "default": col[4],
                    "primary_key": bool(col[5])
                }
                for col in columns
            ]
        
        # Get indexes
        cursor.execute("SELECT name, tbl_name, sql FROM sqlite_master WHERE type='index' ORDER BY name")
        indexes = [
            {
                "name": row[0],
                "table": row[1],
                "sql": row[2]
            }
            for row in cursor.fetchall()
        ]
        
        return {
            "tables": tables,
            "table_schemas": table_schemas,
            "indexes": indexes,
            "database_size": self.db_path.stat().st_size if self.db_path.exists() else 0
        }
    
    def close(self):
        """Close the database connection."""
        self.conn.close()
        logger.info("Database connection closed")
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit - close connection."""
        self.close()
        return False


def main():
    """Main function for testing database migration."""
    import tempfile
    import os
    
    # Configure logging
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    
    # Create a temporary database for testing
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp_file:
        db_path = tmp_file.name
    
    try:
        print("=== Testing Database Migration ===")
        
        # Test migration
        with DatabaseMigration(db_path=db_path) as migration:
            
            # Create complete schema
            migration.create_complete_schema()
            
            # Get schema info
            schema = migration.get_database_schema()
            print(f"\nDatabase Schema Info:")
            print(f"  Tables: {len(schema['tables'])}")
            print(f"  Indexes: {len(schema['indexes'])}")
            print(f"  Size: {schema['database_size']} bytes")
            print(f"  Tables: {', '.join(schema['tables'])}")
            
            # Test backup
            backup_path = db_path + ".backup"
            if migration.backup_database(backup_path):
                print(f"\n✅ Backup created successfully: {backup_path}")
            
            # Test restore
            restore_path = db_path + ".restore_test"
            if migration.backup_database(restore_path):
                # Create a new migration instance for restore test
                with DatabaseMigration(db_path=restore_path) as restore_migration:
                    # Get some data before restore
                    cursor = restore_migration.conn.cursor()
                    cursor.execute("SELECT COUNT(*) FROM user_baseline_profiles")
                    before_count = cursor.fetchone()[0]
                    
                    # Delete some data
                    cursor.execute("DELETE FROM user_baseline_profiles WHERE user_id = 'default'")
                    restore_migration.conn.commit()
                    
                    cursor.execute("SELECT COUNT(*) FROM user_baseline_profiles")
                    after_delete_count = cursor.fetchone()[0]
                    
                    print(f"  Before delete: {before_count} baselines")
                    print(f"  After delete: {after_delete_count} baselines")
                    
                    # Restore - this will close and reopen the connection
                    if restore_migration.restore_database(backup_path):
                        # After restore, we need to get a new cursor
                        cursor = restore_migration.conn.cursor()
                        cursor.execute("SELECT COUNT(*) FROM user_baseline_profiles")
                        after_restore_count = cursor.fetchone()[0]
                        print(f"  After restore: {after_restore_count} baselines")
                        print("✅ Restore completed successfully")
            
        print("\n=== Database Migration Tests Completed ===")
        
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        raise
    
    finally:
        # Clean up temporary files
        if os.path.exists(db_path):
            os.unlink(db_path)
        backup_path = db_path + ".backup"
        if os.path.exists(backup_path):
            os.unlink(backup_path)
        restore_path = db_path + ".restore_test"
        if os.path.exists(restore_path):
            os.unlink(restore_path)
        print(f"\nCleaned up temporary files")


if __name__ == "__main__":
    main()