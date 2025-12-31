"""
Module 01: Proactive Intelligence System

Main module for importing Module 01 components.
"""

from .database_schema import ProactiveIntelligenceDB
from .pattern_recognition import PatternRecognizer, RealTimePatternMonitor
from .behavior_analysis import BehaviorAnalyzer, ConcernPrioritizer
from .interruption_intelligence import InterruptionManager, AdaptiveInterruptionStrategy

__version__ = "1.0.0"
__author__ = "Dev_Mod1"
__description__ = "Proactive Intelligence System for ARCHER SWARM 2.0"

# Main components
__all__ = [
    'ProactiveIntelligenceDB',
    'PatternRecognizer',
    'RealTimePatternMonitor',
    'BehaviorAnalyzer',
    'ConcernPrioritizer',
    'InterruptionManager',
    'AdaptiveInterruptionStrategy'
]


def initialize_module(db_path: str = None):
    """
    Initialize all Module 01 components.
    
    Args:
        db_path: Optional path to database file
        
    Returns:
        Dictionary containing all initialized components
    """
    db = ProactiveIntelligenceDB(db_path)
    
    return {
        'db': db,
        'pattern_recognizer': PatternRecognizer(db),
        'realtime_monitor': RealTimePatternMonitor(db),
        'behavior_analyzer': BehaviorAnalyzer(db),
        'concern_prioritizer': ConcernPrioritizer(),
        'interruption_manager': InterruptionManager(db),
        'adaptive_strategy': AdaptiveInterruptionStrategy(db)
    }


def quick_start():
    """
    Quick start function to initialize and return all components.
    
    Returns:
        Dictionary with all Module 01 components
    """
    return initialize_module()