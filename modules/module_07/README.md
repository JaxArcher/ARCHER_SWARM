# ARCHER SWARM 2.0 - Module 07: Database Extensions

## Overview

Module 07 extends the ARCHER SWARM 2.0 database with additional functionality for the proactive intelligence system. This module adds 4 new tables, comprehensive migrations, performance indexes, and backup/restore capabilities.

## Deliverables

✅ **4 New Tables**
- `user_baseline_profiles` - Stores user-specific baseline metrics for pattern detection
- `agent_effectiveness` - Tracks effectiveness of different agents over time
- `intervention_history` - Records outcomes and effectiveness of interventions
- `system_performance_metrics` - Monitors system performance for optimization

✅ **Database Migrations**
- Complete schema creation including base tables from Module 01
- Automatic table creation with proper foreign key constraints
- Default data initialization

✅ **Performance Indexes**
- 18 total indexes for optimal query performance
- Indexes on frequently queried columns (user_id, timestamps, status fields)
- Composite indexes for common query patterns

✅ **Backup & Restore**
- Full database backup functionality
- Restore with automatic backup of current state
- Schema validation and integrity checking

## Installation

```bash
# No additional dependencies required beyond standard Python libraries
# The module uses SQLite which is included in Python standard library
```

## Usage

### Database Extensions

```python
from database_extensions import DatabaseExtensions

# Initialize database extensions
with DatabaseExtensions() as db_ext:
    # User baseline operations
    baselines = db_ext.get_user_baseline("user123")
    db_ext.update_user_baseline("user123", "sleep", "average_sleep_duration", "480")
    
    # Agent effectiveness tracking
    db_ext.log_agent_effectiveness("trainer_agent", "user123", 0.85)
    measurements = db_ext.get_agent_effectiveness(agent="trainer_agent")
    
    # Intervention history
    db_ext.log_intervention_outcome(intervention_id=1, user_id="user123", effectiveness_score=4)
    history = db_ext.get_intervention_history("user123")
    
    # System metrics
    db_ext.log_system_metric("pattern_detection_latency", 125.5)
    metrics = db_ext.get_system_metrics()
```

### Database Migration

```python
from database_migration import DatabaseMigration

# Create complete database schema
with DatabaseMigration() as migration:
    migration.create_complete_schema()
    
    # Backup database
    migration.backup_database("backup.db")
    
    # Restore database
    migration.restore_database("backup.db")
    
    # Get schema information
    schema_info = migration.get_database_schema()
```

## Database Schema

### New Tables (Module 07)

#### 1. `user_baseline_profiles`
```sql
CREATE TABLE user_baseline_profiles (
    profile_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT NOT NULL,
    category TEXT NOT NULL,           -- e.g., "sleep", "activity", "nutrition"
    metric TEXT NOT NULL,              -- specific metric name
    typical_value TEXT NOT NULL,       -- typical value for this metric
    confidence REAL DEFAULT 0.8,      -- confidence in this baseline (0-1)
    last_updated DATETIME DEFAULT CURRENT_TIMESTAMP,
    data_source TEXT,                  -- source of the baseline data
    notes TEXT,
    UNIQUE(user_id, category, metric)
)
```

#### 2. `agent_effectiveness`
```sql
CREATE TABLE agent_effectiveness (
    effectiveness_id INTEGER PRIMARY KEY AUTOINCREMENT,
    agent TEXT NOT NULL,              -- agent name (e.g., "trainer_agent")
    user_id TEXT NOT NULL,            -- user identifier
    measured_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    effectiveness_score REAL NOT NULL, -- effectiveness score (0-1)
    interaction_count INTEGER DEFAULT 1,
    success_rate REAL DEFAULT 0.0,
    user_feedback TEXT,               -- user feedback text
    context TEXT                      -- context of the interaction
)
```

#### 3. `intervention_history`
```sql
CREATE TABLE intervention_history (
    history_id INTEGER PRIMARY KEY AUTOINCREMENT,
    intervention_id INTEGER,          -- reference to interventions table
    user_id TEXT NOT NULL,            -- user identifier
    intervention_type TEXT NOT NULL,  -- type of intervention
    delivered_at DATETIME NOT NULL,   -- when intervention was delivered
    response TEXT,                    -- user response
    effectiveness_score INTEGER,      -- effectiveness score (1-5)
    follow_up_required INTEGER DEFAULT 0,
    follow_up_notes TEXT,             -- notes about follow-up needed
    resolved_at DATETIME,             -- when issue was resolved
    FOREIGN KEY (intervention_id) REFERENCES interventions(intervention_id)
)
```

#### 4. `system_performance_metrics`
```sql
CREATE TABLE system_performance_metrics (
    metric_id INTEGER PRIMARY KEY AUTOINCREMENT,
    metric_name TEXT NOT NULL,        -- name of the metric
    metric_value REAL NOT NULL,       -- value of the metric
    recorded_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    component TEXT,                   -- component being measured
    notes TEXT                       -- additional notes
)
```

### Performance Indexes

The module creates 18 indexes for optimal performance:

**Base Table Indexes:**
- `idx_behavioral_events_user` - User-based queries
- `idx_behavioral_events_type` - Event type filtering
- `idx_behavioral_events_timestamp` - Time-based queries
- `idx_patterns_user` - User pattern lookups
- `idx_patterns_type` - Pattern type filtering
- `idx_patterns_active` - Active pattern filtering
- `idx_concerns_user` - User concern lookups
- `idx_concerns_status` - Concern status filtering
- `idx_interventions_status` - Intervention status filtering

**Extension Table Indexes:**
- `idx_baseline_user` - User baseline lookups
- `idx_baseline_category` - Category-based filtering
- `idx_agent_effectiveness` - Agent effectiveness tracking
- `idx_intervention_history_user` - User intervention history
- `idx_intervention_history_date` - Time-based intervention queries
- `idx_performance_metrics` - Metric name lookups

## Testing

Run the comprehensive test suite:

```bash
cd modules/module_07
python3 test_database_extensions.py
python3 database_migration.py
```

## Integration with Module 01

This module extends the proactive intelligence database from Module 01. The migration system automatically:

1. Creates all base tables from Module 01 (`behavioral_events`, `patterns`, `concerns`, `interventions`, etc.)
2. Adds the 4 new extension tables from Module 07
3. Creates all performance indexes
4. Initializes default data including detection rules and baseline profiles

## Backup & Restore Strategy

The backup system provides:

- **Automatic backups**: Creates backup before restore operations
- **File-based storage**: Uses SQLite file copying for reliability
- **Schema validation**: Ensures database integrity after restore
- **Timestamp-based naming**: Prevents backup conflicts

## Performance Considerations

- **Indexing**: All frequently queried columns are indexed
- **Foreign Keys**: Proper constraints ensure data integrity
- **Batch Operations**: Bulk inserts for initialization
- **Connection Management**: Proper connection handling with context managers

## Future Enhancements

- Database versioning and migration tracking
- Schema evolution support
- Data export/import in various formats
- Performance monitoring and optimization tools

## License

This module is part of ARCHER SWARM 2.0 and follows the project's open-source license.