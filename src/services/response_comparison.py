"""
Response Comparison Module
Compares responses from multiple AI services to detect contradictions and inconsistencies

Features:
- Semantic similarity analysis
- Contradiction detection
- Consistency scoring
- Response quality assessment
"""

import logging
import re
from typing import List, Dict, Any, Optional
from dataclasses import dataclass

logger = logging.getLogger(__name__)


# ============================================================================
# DATA STRUCTURES
# ============================================================================

@dataclass
class ComparisonResult:
    """Result of response comparison"""
    similarity_score: float  # 0.0 (completely different) to 1.0 (identical)
    contradictions: List[Dict[str, Any]]  # List of detected contradictions
    consistency_score: float  # 0.0 (inconsistent) to 1.0 (consistent)
    quality_scores: List[float]  # Quality scores for each response
    best_response_index: int  # Index of highest quality response
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "similarity_score": self.similarity_score,
            "contradictions": self.contradictions,
            "consistency_score": self.consistency_score,
            "quality_scores": self.quality_scores,
            "best_response_index": self.best_response_index,
            "has_contradictions": len(self.contradictions) > 0,
            "is_consistent": self.consistency_score >= 0.7
        }


# ============================================================================
# COMPARISON FUNCTIONS
# ============================================================================

def compare_responses(responses: List[str]) -> Dict[str, Any]:
    """
    Compare multiple responses from AI services.
    
    Args:
        responses: List of response strings
        
    Returns:
        Dictionary with comparison results
        
    Example:
        comparison = compare_responses([
            "The capital of France is Paris.",
            "Paris is the capital of France.",
            "The capital of France is London."
        ])
        
        print(comparison['similarity_score'])  # 0.67
        print(comparison['contradictions'])    # [{"type": "factual", ...}]
    """
    if len(responses) < 2:
        return {
            "error": "At least 2 responses required for comparison",
            "similarity_score": 1.0,
            "contradictions": [],
            "consistency_score": 1.0,
            "quality_scores": [1.0] * len(responses),
            "best_response_index": 0
        }
    
    # Calculate similarity scores
    similarity_score = calculate_similarity(responses)
    
    # Detect contradictions
    contradictions = detect_contradictions(responses)
    
    # Calculate consistency score
    consistency_score = calculate_consistency(similarity_score, contradictions)
    
    # Calculate quality scores
    quality_scores = calculate_quality_scores(responses, contradictions)
    
    # Find best response
    best_response_index = quality_scores.index(max(quality_scores))
    
    # Create comparison result
    result = ComparisonResult(
        similarity_score=similarity_score,
        contradictions=contradictions,
        consistency_score=consistency_score,
        quality_scores=quality_scores,
        best_response_index=best_response_index
    )
    
    return result.to_dict()


def calculate_similarity(responses: List[str]) -> float:
    """
    Calculate semantic similarity between responses.
    
    Args:
        responses: List of response strings
        
    Returns:
        Similarity score (0.0 to 1.0)
    """
    if len(responses) < 2:
        return 1.0
    
    # Simple approach: calculate pairwise similarity and average
    total_pairs = 0
    total_similarity = 0.0
    
    for i in range(len(responses)):
        for j in range(i + 1, len(responses)):
            # Calculate similarity between response i and j
            pair_similarity = _calculate_pair_similarity(responses[i], responses[j])
            total_similarity += pair_similarity
            total_pairs += 1
    
    if total_pairs == 0:
        return 1.0
    
    # Average similarity across all pairs
    average_similarity = total_similarity / total_pairs
    
    return min(max(average_similarity, 0.0), 1.0)


def _calculate_pair_similarity(text1: str, text2: str) -> float:
    """
    Calculate similarity between two text responses.
    
    Args:
        text1: First text
        text2: Second text
        
    Returns:
        Similarity score (0.0 to 1.0)
    """
    # Normalize texts
    norm1 = _normalize_text(text1)
    norm2 = _normalize_text(text2)
    
    if not norm1 or not norm2:
        return 0.0
    
    # Simple token-based similarity
    tokens1 = set(norm1.split())
    tokens2 = set(norm2.split())
    
    intersection = tokens1.intersection(tokens2)
    union = tokens1.union(tokens2)
    
    if len(union) == 0:
        return 0.0
    
    # Jaccard similarity
    jaccard_similarity = len(intersection) / len(union)
    
    # Add some semantic understanding (very basic)
    semantic_factor = _calculate_semantic_factor(text1, text2)
    
    # Combine scores
    combined_score = (jaccard_similarity * 0.7) + (semantic_factor * 0.3)
    
    return min(max(combined_score, 0.0), 1.0)


def _normalize_text(text: str) -> str:
    """
    Normalize text for comparison.
    
    Args:
        text: Input text
        
    Returns:
        Normalized text
    """
    # Convert to lowercase
    text = text.lower()
    
    # Remove punctuation
    text = re.sub(r'[^\w\s]', ' ', text)
    
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    
    # Remove common stop words
    stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for'}
    tokens = text.split()
    tokens = [token for token in tokens if token not in stop_words]
    
    return ' '.join(tokens)


def _calculate_semantic_factor(text1: str, text2: str) -> float:
    """
    Calculate basic semantic factor between two texts.
    
    Args:
        text1: First text
        text2: Second text
        
    Returns:
        Semantic factor (0.0 to 1.0)
    """
    # Check for negation contradictions
    negation_words = ['not', 'no', 'never', 'none', 'nobody', 'nothing']
    
    text1_lower = text1.lower()
    text2_lower = text2.lower()
    
    # If one text has negation and the other doesn't, reduce semantic factor
    text1_has_negation = any(word in text1_lower for word in negation_words)
    text2_has_negation = any(word in text2_lower for word in negation_words)
    
    if text1_has_negation != text2_has_negation:
        return 0.3  # Lower semantic factor for negation mismatches
    
    # Check for common semantic patterns
    semantic_patterns = [
        ('capital', 'country'),
        ('president', 'country'),
        ('invented', 'invention'),
        ('cause', 'effect')
    ]
    
    pattern_matches = 0
    for pattern in semantic_patterns:
        if pattern[0] in text1_lower and pattern[1] in text1_lower:
            pattern_matches += 1
        if pattern[0] in text2_lower and pattern[1] in text2_lower:
            pattern_matches += 1
    
    # Higher pattern matches indicate better semantic alignment
    if pattern_matches >= 2:
        return 0.8
    elif pattern_matches == 1:
        return 0.6
    else:
        return 0.5


def detect_contradictions(responses: List[str]) -> List[Dict[str, Any]]:
    """
    Detect contradictions between responses.
    
    Args:
        responses: List of response strings
        
    Returns:
        List of detected contradictions
    """
    contradictions = []
    
    # Check for factual contradictions
    factual_contradictions = _detect_factual_contradictions(responses)
    contradictions.extend(factual_contradictions)
    
    # Check for logical contradictions
    logical_contradictions = _detect_logical_contradictions(responses)
    contradictions.extend(logical_contradictions)
    
    # Check for numerical contradictions
    numerical_contradictions = _detect_numerical_contradictions(responses)
    contradictions.extend(numerical_contradictions)
    
    return contradictions


def _detect_factual_contradictions(responses: List[str]) -> List[Dict[str, Any]]:
    """
    Detect factual contradictions between responses.
    
    Args:
        responses: List of response strings
        
    Returns:
        List of factual contradictions
    """
    contradictions = []
    
    # Simple factual contradiction patterns
    factual_patterns = [
        {
            'pattern': r"(capital of \w+ is \w+)",
            'extract': lambda match: (match.group(1), match.group(2)),
            'type': 'capital'
        },
        {
            'pattern': r"(president of \w+ is \w+ \w+)",
            'extract': lambda match: (match.group(1), match.group(2)),
            'type': 'president'
        },
        {
            'pattern': r"(\w+ was invented in \d+)",
            'extract': lambda match: (match.group(1), match.group(2)),
            'type': 'invention_year'
        }
    ]
    
    # Extract facts from each response
    response_facts = []
    for i, response in enumerate(responses):
        facts = []
        for pattern_info in factual_patterns:
            matches = re.findall(pattern_info['pattern'], response, re.IGNORECASE)
            for match in matches:
                facts.append({
                    'type': pattern_info['type'],
                    'fact': match,
                    'response_index': i
                })
        response_facts.append(facts)
    
    # Compare facts across responses
    fact_groups = _group_facts_by_type(response_facts)
    
    for fact_type, facts in fact_groups.items():
        if len(facts) >= 2:
            # Check if facts contradict
            unique_facts = set(fact['fact'] for fact in facts)
            if len(unique_facts) > 1:
                contradiction = {
                    'type': 'factual',
                    'fact_type': fact_type,
                    'values': list(unique_facts),
                    'response_indices': [fact['response_index'] for fact in facts],
                    'severity': 'high'
                }
                contradictions.append(contradiction)
    
    return contradictions


def _group_facts_by_type(facts_list: List[List[Dict[str, Any]]]) -> Dict[str, List[Dict[str, Any]]]:
    """
    Group facts by type across responses.
    
    Args:
        facts_list: List of facts from each response
        
    Returns:
        Dictionary mapping fact types to lists of facts
    """
    fact_groups = {}
    
    for facts in facts_list:
        for fact in facts:
            fact_type = fact['type']
            if fact_type not in fact_groups:
                fact_groups[fact_type] = []
            fact_groups[fact_type].append(fact)
    
    return fact_groups


def _detect_logical_contradictions(responses: List[str]) -> List[Dict[str, Any]]:
    """
    Detect logical contradictions between responses.
    
    Args:
        responses: List of response strings
        
    Returns:
        List of logical contradictions
    """
    contradictions = []
    
    # Simple logical contradiction detection
    # Check for opposite statements
    
    # Extract key phrases from each response
    response_phrases = []
    for i, response in enumerate(responses):
        # Extract nouns and verbs
        phrases = _extract_key_phrases(response)
        response_phrases.append({
            'phrases': phrases,
            'response_index': i
        })
    
    # Compare phrases across responses
    for i in range(len(response_phrases)):
        for j in range(i + 1, len(response_phrases)):
            phrases_i = response_phrases[i]['phrases']
            phrases_j = response_phrases[j]['phrases']
            
            # Check for opposite phrases
            for phrase_i in phrases_i:
                for phrase_j in phrases_j:
                    if _are_opposite_phrases(phrase_i, phrase_j):
                        contradiction = {
                            'type': 'logical',
                            'phrase1': phrase_i,
                            'phrase2': phrase_j,
                            'response_indices': [i, j],
                            'severity': 'medium'
                        }
                        contradictions.append(contradiction)
    
    return contradictions


def _extract_key_phrases(text: str) -> List[str]:
    """
    Extract key phrases from text.
    
    Args:
        text: Input text
        
    Returns:
        List of key phrases
    """
    # Simple approach: extract noun phrases
    # In a real implementation, use NLP libraries
    
    phrases = []
    words = text.lower().split()
    
    # Look for common noun patterns
    for i in range(len(words) - 1):
        if len(words[i]) > 3 and len(words[i + 1]) > 3:
            phrases.append(f"{words[i]} {words[i + 1]}")
    
    return phrases


def _are_opposite_phrases(phrase1: str, phrase2: str) -> bool:
    """
    Check if two phrases are opposites.
    
    Args:
        phrase1: First phrase
        phrase2: Second phrase
        
    Returns:
        True if phrases are opposites
    """
    # Simple opposite detection
    opposites = [
        ('good', 'bad'),
        ('yes', 'no'),
        ('true', 'false'),
        ('possible', 'impossible'),
        ('easy', 'hard'),
        ('fast', 'slow')
    ]
    
    for opp1, opp2 in opposites:
        if (opp1 in phrase1 and opp2 in phrase2) or (opp2 in phrase1 and opp1 in phrase2):
            return True
    
    return False


def _detect_numerical_contradictions(responses: List[str]) -> List[Dict[str, Any]]:
    """
    Detect numerical contradictions between responses.
    
    Args:
        responses: List of response strings
        
    Returns:
        List of numerical contradictions
    """
    contradictions = []
    
    # Extract numbers from each response
    response_numbers = []
    for i, response in enumerate(responses):
        numbers = re.findall(r'\d+', response)
        response_numbers.append({
            'numbers': [int(num) for num in numbers],
            'response_index': i
        })
    
    # Compare numbers across responses
    # Look for the same context with different numbers
    
    # Simple approach: check for numbers in similar contexts
    for i in range(len(response_numbers)):
        for j in range(i + 1, len(response_numbers)):
            numbers_i = response_numbers[i]['numbers']
            numbers_j = response_numbers[j]['numbers']
            
            # If both have numbers, check for contradictions
            if numbers_i and numbers_j:
                # Check if numbers are significantly different
                for num_i in numbers_i:
                    for num_j in numbers_j:
                        if abs(num_i - num_j) > max(num_i, num_j) * 0.1:  # >10% difference
                            contradiction = {
                                'type': 'numerical',
                                'number1': num_i,
                                'number2': num_j,
                                'response_indices': [i, j],
                                'severity': 'high'
                            }
                            contradictions.append(contradiction)
    
    return contradictions


def calculate_consistency(similarity_score: float, contradictions: List[Dict[str, Any]]) -> float:
    """
    Calculate consistency score based on similarity and contradictions.
    
    Args:
        similarity_score: Similarity score
        contradictions: List of contradictions
        
    Returns:
        Consistency score (0.0 to 1.0)
    """
    # Start with similarity score
    consistency = similarity_score
    
    # Reduce consistency based on contradictions
    if contradictions:
        # High severity contradictions reduce consistency more
        high_severity = sum(1 for c in contradictions if c.get('severity') == 'high')
        medium_severity = sum(1 for c in contradictions if c.get('severity') == 'medium')
        
        # Each high severity contradiction reduces consistency by 0.15
        # Each medium severity contradiction reduces consistency by 0.08
        consistency -= (high_severity * 0.15) + (medium_severity * 0.08)
    
    # Ensure consistency is between 0.0 and 1.0
    return min(max(consistency, 0.0), 1.0)


def calculate_quality_scores(responses: List[str], contradictions: List[Dict[str, Any]]) -> List[float]:
    """
    Calculate quality scores for each response.
    
    Args:
        responses: List of response strings
        contradictions: List of contradictions
        
    Returns:
        List of quality scores (0.0 to 1.0)
    """
    quality_scores = []
    
    for i, response in enumerate(responses):
        # Start with base quality score
        quality = 0.7
        
        # Adjust based on response length (longer responses generally better)
        length_factor = min(len(response.split()) / 50, 1.0)  # Cap at 50 words
        quality += length_factor * 0.1
        
        # Reduce quality if response contains contradictions
        response_contradictions = [
            c for c in contradictions 
            if i in c.get('response_indices', [])
        ]
        
        if response_contradictions:
            # Each contradiction reduces quality
            contradiction_penalty = len(response_contradictions) * 0.1
            quality = max(quality - contradiction_penalty, 0.1)
        
        # Adjust based on response completeness
        completeness_factor = _calculate_completeness(response)
        quality += completeness_factor * 0.1
        
        # Ensure quality is between 0.0 and 1.0
        quality = min(max(quality, 0.1), 1.0)
        quality_scores.append(quality)
    
    return quality_scores


def _calculate_completeness(response: str) -> float:
    """
    Calculate response completeness score.
    
    Args:
        response: Response text
        
    Returns:
        Completeness score (0.0 to 1.0)
    """
    # Check for complete sentences
    sentences = re.split(r'[.!?]', response)
    complete_sentences = [s for s in sentences if len(s.split()) >= 3]
    
    if len(sentences) > 0:
        completeness = len(complete_sentences) / len(sentences)
        return min(completeness, 1.0)
    
    return 0.5


# ============================================================================
# ADVANCED COMPARISON FUNCTIONS
# ============================================================================

def compare_responses_advanced(responses: List[str]) -> Dict[str, Any]:
    """
    Advanced response comparison with additional analysis.
    
    Args:
        responses: List of response strings
        
    Returns:
        Dictionary with advanced comparison results
    """
    # Basic comparison
    basic_result = compare_responses(responses)
    
    # Add advanced analysis
    advanced_analysis = {
        'response_lengths': [len(r.split()) for r in responses],
        'response_structures': [_analyze_structure(r) for r in responses],
        'confidence_scores': [_estimate_confidence(r) for r in responses]
    }
    
    return {**basic_result, **advanced_analysis}


def _analyze_structure(response: str) -> Dict[str, Any]:
    """
    Analyze response structure.
    
    Args:
        response: Response text
        
    Returns:
        Dictionary with structure analysis
    """
    lines = response.split('\n')
    paragraphs = response.split('\n\n')
    sentences = re.split(r'[.!?]', response)
    
    return {
        'lines': len(lines),
        'paragraphs': len(paragraphs),
        'sentences': len(sentences),
        'has_bullets': bool(re.search(r'[•·-]\s+', response)),
        'has_numbers': bool(re.search(r'\d+', response)),
        'has_code': bool('```' in response)
    }


def _estimate_confidence(response: str) -> float:
    """
    Estimate confidence level of response.
    
    Args:
        response: Response text
        
    Returns:
        Confidence score (0.0 to 1.0)
    """
    # Higher confidence for responses with references, citations, or structured information
    confidence = 0.5
    
    # Increase confidence for structured responses
    if '```' in response:
        confidence += 0.2
    
    # Increase confidence for responses with references
    if any(word in response.lower() for word in ['according to', 'source:', 'reference']):
        confidence += 0.15
    
    # Decrease confidence for hedging language
    hedging_words = ['may', 'might', 'could', 'possibly', 'perhaps']
    hedging_count = sum(1 for word in hedging_words if word in response.lower())
    confidence -= hedging_count * 0.05
    
    return min(max(confidence, 0.1), 1.0)


# ============================================================================
# MODULE INITIALIZATION
# ============================================================================

def initialize_response_comparison():
    """
    Initialize response comparison module.
    
    This module is stateless and doesn't require initialization,
    but this function can be used for any setup if needed.
    """
    logger.info("Response comparison module initialized")


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def format_comparison_results(comparison: Dict[str, Any]) -> str:
    """
    Format comparison results for display.
    
    Args:
        comparison: Comparison results dictionary
        
    Returns:
        Formatted string for display
    """
    lines = []
    
    lines.append("=== Response Comparison ===")
    lines.append(f"Similarity: {comparison['similarity_score']:.2f}")
    lines.append(f"Consistency: {comparison['consistency_score']:.2f}")
    lines.append(f"Best Response: #{comparison['best_response_index'] + 1}")
    
    if comparison['has_contradictions']:
        lines.append(f"\n⚠️  Contradictions Detected ({len(comparison['contradictions'])}):")
        for i, contradiction in enumerate(comparison['contradictions'], 1):
            lines.append(f"  {i}. {contradiction['type']} contradiction")
            if contradiction['type'] == 'factual':
                lines.append(f"     Values: {', '.join(contradiction['values'])}")
            elif contradiction['type'] == 'numerical':
                lines.append(f"     Numbers: {contradiction['number1']} vs {contradiction['number2']}")
    else:
        lines.append("\n✅ No contradictions detected")
    
    lines.append("\nQuality Scores:")
    for i, score in enumerate(comparison['quality_scores'], 1):
        lines.append(f"  Response {i}: {score:.2f}")
    
    return '\n'.join(lines)


# ============================================================================
# EXPORT FUNCTIONS
# ============================================================================

__all__ = [
    'compare_responses',
    'ComparisonResult',
    'format_comparison_results',
    'initialize_response_comparison'
]