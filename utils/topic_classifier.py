from transformers import pipeline
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)

class TopicClassifier:
    """Classify articles into topics using zero-shot classification"""
    
    def __init__(self):
        self.topics = [
            "politics",
            "business and finance",
            "technology",
            "sports",
            "entertainment",
            "health and medicine",
            "science",
            "education",
            "environment",
            "world news",
            "lifestyle",
            "crime and justice"
        ]
        
        try:
            logger.info("Initializing zero-shot classification model...")
            self.classifier = pipeline(
                "zero-shot-classification",
                model="facebook/bart-large-mnli",
                device=-1  # CPU
            )
            logger.info("Topic classifier initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing topic classifier: {str(e)}")
            self.classifier = None
    
    def classify_topic(self, text: str, top_n: int = 5) -> Optional[Dict]:
        """
        Classify text into topics
        
        Args:
            text (str): Input text
            top_n (int): Number of top topics to return
            
        Returns:
            Dict with topic classifications
        """
        try:
            if not self.classifier:
                logger.error("Topic classifier not initialized")
                return None
            
            if not text or len(text.strip()) < 50:
                return None
            
            # Use first 1000 characters for classification
            text_sample = text[:1000] if len(text) > 1000 else text
            
            logger.info("Classifying article topic...")
            
            # Perform classification
            result = self.classifier(
                text_sample,
                candidate_labels=self.topics,
                multi_label=True  # Allow multiple topics
            )
            
            # Format results
            classifications = []
            for i in range(min(top_n, len(result['labels']))):
                classifications.append({
                    'topic': result['labels'][i].title(),
                    'score': round(result['scores'][i], 3),
                    'confidence': self._get_confidence_level(result['scores'][i])
                })
            
            # Get primary topic
            primary_topic = classifications[0] if classifications else None
            
            formatted_result = {
                'primary_topic': primary_topic,
                'all_topics': classifications,
                'topic_count': len(classifications)
            }
            
            logger.info(f"Primary topic: {primary_topic['topic'] if primary_topic else 'Unknown'}")
            return formatted_result
            
        except Exception as e:
            logger.error(f"Topic classification error: {str(e)}")
            return None
    
    def _get_confidence_level(self, score: float) -> str:
        """Convert score to confidence level"""
        if score >= 0.7:
            return "High"
        elif score >= 0.4:
            return "Medium"
        else:
            return "Low"
    
    def get_primary_topic(self, text: str) -> str:
        """
        Get just the primary topic as a string
        
        Args:
            text (str): Input text
            
        Returns:
            Primary topic string
        """
        result = self.classify_topic(text, top_n=1)
        if not result or not result['primary_topic']:
            return "Uncategorized"
        
        return result['primary_topic']['topic']
    
    def get_topic_distribution(self, text: str) -> Dict[str, float]:
        """
        Get topic distribution as a dictionary
        
        Args:
            text (str): Input text
            
        Returns:
            Dict mapping topics to scores
        """
        result = self.classify_topic(text, top_n=len(self.topics))
        if not result:
            return {}
        
        return {
            topic['topic']: topic['score']
            for topic in result['all_topics']
        }
