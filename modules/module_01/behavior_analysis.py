"""
Behavior Analysis System for Proactive Intelligence System - Module 01

This module analyzes detected patterns to identify concerns and determine
when interventions are needed.
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime

from .database_schema import ProactiveIntelligenceDB
from .pattern_recognition import PatternRecognizer

logger = logging.getLogger(__name__)


class BehaviorAnalyzer:
    """
    Behavior analysis system that evaluates patterns to identify concerns.
    
    Converts detected patterns into actionable concerns based on severity,
    frequency, and user context.
    """
    
    def __init__(self, db: ProactiveIntelligenceDB):
        """
        Initialize the behavior analyzer.
        
        Args:
            db: Proactive Intelligence Database instance
        """
        self.db = db
        self.pattern_recognizer = PatternRecognizer(db)
        
        # Concern severity thresholds
        self.concern_thresholds = {
            'low': {'min_severity': 1, 'max_severity': 2, 'min_confidence': 0.6},
            'medium': {'min_severity': 2, 'max_severity': 3, 'min_confidence': 0.7},
            'high': {'min_severity': 3, 'max_severity': 5, 'min_confidence': 0.8}
        }
        
        logger.info("BehaviorAnalyzer initialized")
    
    def analyze_patterns(self, user_id: str, patterns: Optional[List[Dict[str, Any]]] = None) -> List[Dict[str, Any]]:
        """
        Analyze patterns to identify concerns.
        
        Args:
            user_id: User identifier
            patterns: Optional list of patterns to analyze. If None, gets active patterns.
            
        Returns:
            List of identified concerns with details
        """
        if patterns is None:
            patterns = self.pattern_recognizer.get_active_patterns(user_id)
        
        if not patterns:
            logger.debug(f"No patterns to analyze for user {user_id}")
            return []
        
        logger.info(f"Analyzing {len(patterns)} patterns for user {user_id}")
        
        identified_concerns = []
        
        # Group patterns by type for analysis
        patterns_by_type = self._group_patterns_by_type(patterns)
        
        # Analyze each pattern type
        for pattern_type, type_patterns in patterns_by_type.items():
            concern = self._analyze_pattern_type(pattern_type, type_patterns, user_id)
            if concern:
                identified_concerns.append(concern)
        
        logger.info(f"Identified {len(identified_concerns)} concerns from pattern analysis")
        return identified_concerns
    
    def _group_patterns_by_type(self, patterns: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
        """Group patterns by their type."""
        grouped = {}
        for pattern in patterns:
            pattern_type = pattern['pattern_type']
            if pattern_type not in grouped:
                grouped[pattern_type] = []
            grouped[pattern_type].append(pattern)
        return grouped
    
    def _analyze_pattern_type(self, pattern_type: str, patterns: List[Dict[str, Any]], 
                             user_id: str) -> Optional[Dict[str, Any]]:
        """
        Analyze patterns of a specific type to identify concerns.
        
        Args:
            pattern_type: Type of pattern
            patterns: List of patterns of this type
            user_id: User identifier
            
        Returns:
            Concern dictionary if concern identified, None otherwise
        """
        # Calculate aggregate metrics
        total_severity = sum(p['severity'] for p in patterns)
        avg_severity = total_severity / len(patterns)
        total_confidence = sum(p['confidence'] for p in patterns)
        avg_confidence = total_confidence / len(patterns)
        
        # Get most recent pattern for timing
        most_recent = max(patterns, key=lambda x: x.get('last_detected', x.get('created_at', '')))
        
        logger.debug(f"Analyzing {pattern_type} patterns: {len(patterns)} patterns, "
                   f"avg severity: {avg_severity:.2f}, avg confidence: {avg_confidence:.2f}")
        
        # Determine concern level based on severity and confidence
        concern_level = self._determine_concern_level(avg_severity, avg_confidence)
        
        if not concern_level:
            logger.debug(f"No concern identified for {pattern_type} patterns")
            return None
        
        # Create concern description
        concern_description = self._create_concern_description(pattern_type, patterns, concern_level)
        
        # Check if this concern already exists
        existing_concern = self._find_existing_concern(user_id, pattern_type)
        
        if existing_concern:
            # Update existing concern
            updated_concern = self._update_existing_concern(
                existing_concern, concern_level, concern_description
            )
            return updated_concern
        else:
            # Create new concern
            new_concern = self._create_new_concern(
                user_id, pattern_type, concern_level, concern_description
            )
            return new_concern
    
    def _determine_concern_level(self, avg_severity: float, avg_confidence: float) -> Optional[int]:
        """
        Determine concern level based on pattern severity and confidence.
        
        Args:
            avg_severity: Average pattern severity
            avg_confidence: Average pattern confidence
            
        Returns:
            Concern level (1-5) or None if no concern
        """
        # Check thresholds for each concern level
        for level, thresholds in self.concern_thresholds.items():
            if (thresholds['min_severity'] <= avg_severity <= thresholds['max_severity'] and
                avg_confidence >= thresholds['min_confidence']):
                
                # Map level name to numeric value
                level_map = {'low': 1, 'medium': 2, 'high': 3}
                return level_map.get(level, 1)
        
        return None
    
    def _create_concern_description(self, pattern_type: str, patterns: List[Dict[str, Any]], 
                                   concern_level: int) -> str:
        """
        Create a descriptive concern message.
        
        Args:
            pattern_type: Type of pattern
            patterns: List of patterns
            concern_level: Concern level
            
        Returns:
            Descriptive concern message
        """
        pattern_count = len(patterns)
        most_recent_pattern = patterns[0]
        pattern_name = most_recent_pattern.get('pattern_name', pattern_type)
        
        # Concern level descriptions
        level_descriptions = {
            1: "mild",
            2: "moderate",
            3: "serious"
        }
        
        level_desc = level_descriptions.get(concern_level, "moderate")
        
        # Pattern-specific descriptions
        pattern_descriptions = {
            'sedentary': f"User has shown {level_desc} sedentary behavior patterns. "
                       f"Detected {pattern_count} instances of prolonged sitting.",
            
            'posture': f"User has shown {level_desc} posture issues. "
                      f"Detected {pattern_count} instances of poor posture.",
            
            'sleep': f"User has shown {level_desc} sleep pattern disruptions. "
                    f"Detected {pattern_count} instances of late-night activity.",
            
            'nutrition': f"User has shown {level_desc} eating pattern concerns. "
                       f"Detected {pattern_count} instances of frequent snacking.",
            
            'health': f"User has shown {level_desc} health-related behavior patterns. "
                     f"Detected {pattern_count} instances of concerning behavior."
        }
        
        # Use pattern-specific description or generic one
        description = pattern_descriptions.get(pattern_type, 
            f"User has shown {level_desc} behavioral patterns of type '{pattern_type}'. "
            f"Detected {pattern_count} instances requiring attention.")
        
        return description
    
    def _find_existing_concern(self, user_id: str, pattern_type: str) -> Optional[Dict[str, Any]]:
        """
        Find existing concern related to a pattern type.
        
        Args:
            user_id: User identifier
            pattern_type: Pattern type
            
        Returns:
            Existing concern dictionary or None
        """
        # Get open concerns for this user
        concerns = self.db.get_open_concerns(user_id)
        
        # Look for concerns with matching pattern type
        for concern in concerns:
            # Get linked patterns for this concern
            concern_patterns = self._get_concern_patterns(concern['concern_id'])
            
            # Check if any linked pattern matches our type
            for pattern_id in concern_patterns:
                patterns = self.db.get_patterns(user_id=user_id, active_only=False)
                pattern = next((p for p in patterns if p['pattern_id'] == pattern_id), None)
                
                if pattern and pattern['pattern_type'] == pattern_type:
                    return concern
        
        return None
    
    def _get_concern_patterns(self, concern_id: int) -> List[int]:
        """Get pattern IDs linked to a concern."""
        cursor = self.db.conn.cursor()
        cursor.execute("""
        SELECT pattern_id FROM concern_patterns 
        WHERE concern_id = ?
        """, (concern_id,))
        
        return [row[0] for row in cursor.fetchall()]
    
    def _update_existing_concern(self, concern: Dict[str, Any], concern_level: int,
                                concern_description: str) -> Dict[str, Any]:
        """
        Update an existing concern with new information.
        
        Args:
            concern: Existing concern dictionary
            concern_level: New concern level
            concern_description: Updated description
            
        Returns:
            Updated concern dictionary
        """
        concern_id = concern['concern_id']
        
        # Update concern in database
        self.db.conn.cursor().execute("""
        UPDATE concerns 
        SET concern_level = ?, 
            description = ?, 
            updated_at = ?
        WHERE concern_id = ?
        """, (
            concern_level,
            concern_description,
            datetime.now().isoformat(),
            concern_id
        ))
        self.db.conn.commit()
        
        logger.info(f"Updated existing concern {concern_id} to level {concern_level}")
        
        # Return updated concern
        updated_concern = concern.copy()
        updated_concern['concern_level'] = concern_level
        updated_concern['description'] = concern_description
        updated_concern['updated_at'] = datetime.now().isoformat()
        updated_concern['action'] = 'updated'
        
        return updated_concern
    
    def _create_new_concern(self, user_id: str, pattern_type: str, concern_level: int,
                           concern_description: str) -> Dict[str, Any]:
        """
        Create a new concern record.
        
        Args:
            user_id: User identifier
            pattern_type: Pattern type
            concern_level: Concern level
            concern_description: Concern description
            
        Returns:
            Created concern dictionary
        """
        # Create concern
        concern_id = self.db.create_concern(
            user_id=user_id,
            concern_type=pattern_type,
            concern_level=concern_level,
            description=concern_description
        )
        
        # Link concern to relevant patterns
        patterns = self.pattern_recognizer.get_active_patterns(user_id)
        relevant_patterns = [p for p in patterns if p['pattern_type'] == pattern_type]
        
        for pattern in relevant_patterns:
            self.db.link_concern_to_pattern(
                concern_id=concern_id,
                pattern_id=pattern['pattern_id'],
                relevance=1.0
            )
        
        logger.info(f"Created new concern {concern_id} for {pattern_type} patterns (level {concern_level})")
        
        # Return concern details
        return {
            'concern_id': concern_id,
            'user_id': user_id,
            'concern_type': pattern_type,
            'concern_level': concern_level,
            'description': concern_description,
            'status': 'open',
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat(),
            'action': 'created',
            'linked_patterns': [p['pattern_id'] for p in relevant_patterns]
        }
    
    def get_active_concerns(self, user_id: str) -> List[Dict[str, Any]]:
        """
        Get all active concerns for a user.
        
        Args:
            user_id: User identifier
            
        Returns:
            List of active concern dictionaries
        """
        return self.db.get_open_concerns(user_id)
    
    def get_concern_details(self, concern_id: int) -> Dict[str, Any]:
        """
        Get detailed information about a specific concern.
        
        Args:
            concern_id: Concern identifier
            
        Returns:
            Concern dictionary with linked patterns and details
        """
        # Get concern info
        concerns = self.db.get_open_concerns(user_id="")  # Get all concerns
        concern = next((c for c in concerns if c['concern_id'] == concern_id), None)
        
        if not concern:
            return {}
        
        # Get linked patterns
        pattern_ids = self._get_concern_patterns(concern_id)
        patterns = []
        
        for pattern_id in pattern_ids:
            pattern_details = self.pattern_recognizer.get_pattern_details(pattern_id)
            if pattern_details and 'pattern' in pattern_details:
                patterns.append(pattern_details['pattern'])
        
        return {
            'concern': concern,
            'linked_patterns': patterns,
            'pattern_count': len(patterns)
        }
    
    def resolve_concern(self, concern_id: int, resolution_notes: str = "") -> bool:
        """
        Mark a concern as resolved.
        
        Args:
            concern_id: Concern identifier
            resolution_notes: Notes about the resolution
            
        Returns:
            True if concern was resolved, False otherwise
        """
        try:
            self.db.resolve_concern(concern_id, resolution_notes)
            logger.info(f"Resolved concern {concern_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to resolve concern {concern_id}: {e}")
            return False


class ConcernPrioritizer:
    """
    Prioritizes concerns based on severity, urgency, and user context.
    """
    
    def __init__(self):
        """Initialize the concern prioritizer."""
        # Priority weights
        self.priority_weights = {
            'severity': 0.5,
            'urgency': 0.3,
            'frequency': 0.2
        }
    
    def prioritize_concerns(self, concerns: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Prioritize a list of concerns.
        
        Args:
            concerns: List of concern dictionaries
            
        Returns:
            List of concerns sorted by priority
        """
        if not concerns:
            return []
        
        # Calculate priority score for each concern
        for concern in concerns:
            concern['priority_score'] = self._calculate_priority_score(concern)
        
        # Sort by priority score (descending)
        prioritized = sorted(concerns, key=lambda x: x['priority_score'], reverse=True)
        
        return prioritized
    
    def _calculate_priority_score(self, concern: Dict[str, Any]) -> float:
        """
        Calculate priority score for a concern.
        
        Args:
            concern: Concern dictionary
            
        Returns:
            Priority score (0-1)
        """
        # Normalize severity (1-5 scale to 0-1)
        severity_score = min(1.0, concern['concern_level'] / 3.0)
        
        # Calculate urgency based on concern age
        created_at = datetime.fromisoformat(concern['created_at'])
        age_hours = (datetime.now() - created_at).total_seconds() / 3600
        urgency_score = min(1.0, max(0.1, 1.0 - (age_hours / 24.0)))  # Higher for newer concerns
        
        # Frequency score (based on pattern count)
        pattern_count = len(concern.get('linked_patterns', []))
        frequency_score = min(1.0, pattern_count / 5.0)
        
        # Calculate weighted score
        priority_score = (
            self.priority_weights['severity'] * severity_score +
            self.priority_weights['urgency'] * urgency_score +
            self.priority_weights['frequency'] * frequency_score
        )
        
        return priority_score


# Example usage and testing
if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - [%(levelname)s] - %(name)s - %(message)s')
    
    print("Testing Behavior Analysis System...")
    
    # Initialize database and analyzer
    db = ProactiveIntelligenceDB("test_behavior_analysis.db")
    
    try:
        analyzer = BehaviorAnalyzer(db)
        
        # Create some test patterns first
        print("\n📊 Creating test patterns...")
        
        # Create sedentary pattern
        sedentary_pattern_id = db.create_pattern(
            user_id="test_user",
            pattern_type="sedentary",
            pattern_name="prolonged_sitting",
            description="User sits for extended periods",
            severity=2
        )
        db.log_pattern_instance(sedentary_pattern_id, confidence=0.85)
        
        # Create posture pattern
        posture_pattern_id = db.create_pattern(
            user_id="test_user",
            pattern_type="posture",
            pattern_name="poor_posture",
            description="User frequently has poor posture",
            severity=3
        )
        db.log_pattern_instance(posture_pattern_id, confidence=0.90)
        db.log_pattern_instance(posture_pattern_id, confidence=0.88)
        
        # Create nutrition pattern
        nutrition_pattern_id = db.create_pattern(
            user_id="test_user",
            pattern_type="nutrition",
            pattern_name="frequent_snacking",
            description="User snacks frequently",
            severity=1
        )
        db.log_pattern_instance(nutrition_pattern_id, confidence=0.75)
        
        print("✅ Created test patterns")
        
        # Analyze patterns
        print("\n🔍 Analyzing patterns for concerns...")
        
        # Get active patterns
        patterns = analyzer.pattern_recognizer.get_active_patterns('test_user')
        print(f"Active patterns found: {len(patterns)}")
        
        # Analyze patterns to identify concerns
        concerns = analyzer.analyze_patterns('test_user', patterns)
        
        print(f"Concerns identified: {len(concerns)}")
        for concern in concerns:
            print(f"  - {concern['concern_type']} (level {concern['concern_level']}): {concern['description']}")
        
        # Test concern prioritization
        print("\n📈 Prioritizing concerns...")
        prioritizer = ConcernPrioritizer()
        prioritized_concerns = prioritizer.prioritize_concerns(concerns)
        
        print("Prioritized concerns:")
        for i, concern in enumerate(prioritized_concerns, 1):
            print(f"  {i}. {concern['concern_type']} (priority: {concern['priority_score']:.2f})")
        
        # Test concern details
        print("\n📋 Getting concern details...")
        if prioritized_concerns:
            top_concern = prioritized_concerns[0]
            concern_details = analyzer.get_concern_details(top_concern['concern_id'])
            
            if concern_details:
                print(f"Top concern: {concern_details['concern']['concern_type']}")
                print(f"Description: {concern_details['concern']['description']}")
                print(f"Linked patterns: {concern_details['pattern_count']}")
        
        # Test concern resolution
        print("\n🎯 Testing concern resolution...")
        if concerns:
            test_concern = concerns[0]
            success = analyzer.resolve_concern(test_concern['concern_id'], "User addressed the concern")
            print(f"Concern resolution {'successful' if success else 'failed'}")
        
        print("\n✅ Behavior Analysis System test completed!")
        
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()