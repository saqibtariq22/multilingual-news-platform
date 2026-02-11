from transformers import pipeline, AutoTokenizer
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)

class NERExtractor:
    """Extract named entities using multilingual NER model"""
    
    def __init__(self):
        try:
            logger.info("Initializing NER model...")
            self.ner_pipeline = pipeline(
                "ner",
                model="dslim/bert-base-NER",
                aggregation_strategy="simple",
                device=-1  # CPU
            )
            logger.info("NER model initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing NER model: {str(e)}")
            self.ner_pipeline = None
    
    def extract_entities(self, text: str) -> Optional[Dict]:
        """
        Extract named entities from text
        
        Args:
            text (str): Input text
            
        Returns:
            Dict with categorized entities
        """
        try:
            if not self.ner_pipeline:
                logger.error("NER pipeline not initialized")
                return None
            
            if not text or len(text.strip()) < 20:
                return None
            
            # Limit text length for performance
            if len(text) > 5000:
                text = text[:5000]
            
            logger.info("Extracting named entities...")
            
            # Extract entities
            entities = self.ner_pipeline(text)
            
            # Categorize entities
            categorized = self._categorize_entities(entities)
            
            # Get statistics
            stats = self._calculate_stats(categorized)
            
            result = {
                'entities': categorized,
                'statistics': stats,
                'total_count': stats['total']
            }
            
            logger.info(f"Extracted {stats['total']} entities")
            return result
            
        except Exception as e:
            logger.error(f"NER extraction error: {str(e)}")
            return None
    
    def _categorize_entities(self, entities: List) -> Dict[str, List]:
        """Categorize entities by type"""
        categorized = {
            'PERSON': [],
            'ORGANIZATION': [],
            'LOCATION': [],
            'MISC': []
        }
        
        # Track unique entities
        seen = {key: set() for key in categorized.keys()}
        
        for entity in entities:
            entity_type = entity['entity_group']
            entity_text = entity['word'].strip()
            
            # Map entity types
            if entity_type in ['PER', 'PERSON']:
                entity_type = 'PERSON'
            elif entity_type in ['ORG', 'ORGANIZATION']:
                entity_type = 'ORGANIZATION'
            elif entity_type in ['LOC', 'LOCATION', 'GPE']:
                entity_type = 'LOCATION'
            else:
                entity_type = 'MISC'
            
            # Avoid duplicates (case-insensitive)
            entity_lower = entity_text.lower()
            if entity_lower not in seen[entity_type]:
                seen[entity_type].add(entity_lower)
                categorized[entity_type].append({
                    'text': entity_text,
                    'score': round(entity['score'], 3)
                })
        
        # Sort by score
        for key in categorized:
            categorized[key].sort(key=lambda x: x['score'], reverse=True)
        
        return categorized
    
    def _calculate_stats(self, categorized: Dict) -> Dict:
        """Calculate entity statistics"""
        stats = {
            'total': 0,
            'by_type': {}
        }
        
        for entity_type, entities in categorized.items():
            count = len(entities)
            stats['by_type'][entity_type] = count
            stats['total'] += count
        
        return stats
    
    def get_entity_summary(self, text: str) -> str:
        """
        Get a simple text summary of entities
        
        Args:
            text (str): Input text
            
        Returns:
            Summary string
        """
        result = self.extract_entities(text)
        if not result:
            return "No entities extracted"
        
        entities = result['entities']
        summary_parts = []
        
        for entity_type, entity_list in entities.items():
            if entity_list:
                top_entities = [e['text'] for e in entity_list[:3]]
                summary_parts.append(f"{entity_type}: {', '.join(top_entities)}")
        
        return "; ".join(summary_parts) if summary_parts else "No significant entities found"
