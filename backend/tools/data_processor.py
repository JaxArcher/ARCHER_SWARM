from typing import Dict, Any
import logging
import json

logger = logging.getLogger(__name__)

class DataProcessor:
    '''Data processing tool for cleaning and transforming data.
    
    This tool provides basic data processing capabilities including:
    - JSON validation and parsing
    - Data cleaning and normalization
    - Simple transformations
    '''
    
    def __init__(self):
        """Initialize data processor."""
        self.processed_count = 0
    
    def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Process input data according to specified operations.
        
        Args:
            params: Dictionary containing:
                - 'data': Input data to process (string or dict)
                - 'operation': Type of operation ('validate_json', 'clean_text', etc.)
                - Optional operation-specific parameters
            
        Returns:
            Dictionary with processing results or error information
        """
        try:
            data = params.get('data', '')
            operation = params.get('operation', 'validate_json')
            
            if operation == 'validate_json':
                result = self._validate_json(data)
            elif operation == 'clean_text':
                result = self._clean_text(data)
            elif operation == 'normalize':
                result = self._normalize_data(data)
            else:
                return {'success': False, 'error': f'Unknown operation: {operation}'}
            
            self.processed_count += 1
            logger.info(f'Processed data with operation: {operation}')
            
            return {'success': True, 'result': result, 'processed_count': self.processed_count}
            
        except Exception as e:
            logger.error(f'Data processing error: {e}')
            return {'success': False, 'error': str(e)}
    
    def _validate_json(self, data: Any) -> Dict[str, Any]:
        '''Validate and parse JSON data.'''
        if isinstance(data, str):
            try:
                parsed = json.loads(data)
                return {'valid': True, 'parsed_data': parsed}
            except json.JSONDecodeError as e:
                return {'valid': False, 'error': str(e)}
        elif isinstance(data, dict):
            return {'valid': True, 'parsed_data': data}
        else:
            return {'valid': False, 'error': 'Data must be string or dict'}
    
    def _clean_text(self, text: str) -> str:
        '''Clean and normalize text data.'''
        if not isinstance(text, str):
            text = str(text)
        
        # Basic text cleaning
        cleaned = text.strip()
        cleaned = ' '.join(cleaned.split())  # Normalize whitespace
        return cleaned
    
    def _normalize_data(self, data: Any) -> Dict[str, Any]:
        '''Normalize data structure.'''
        if isinstance(data, dict):
            return {k.lower().strip(): v for k, v in data.items()}
        elif isinstance(data, str):
            return self._clean_text(data)
        else:
            return {'normalized': str(data).strip()}