from keybert import KeyBERT
from typing import List, Tuple, Optional, Dict
import logging
import re

logger = logging.getLogger(__name__)

class KeywordExtractor:
    """Extract keywords and keyphrases using KeyBERT"""
    
    def __init__(self):
        try:
            logger.info("Initializing KeyBERT model...")
            self.model = KeyBERT()
            logger.info("KeyBERT model initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing KeyBERT: {str(e)}")
            self.model = None
    
    def extract_keywords(self, text: str, top_n: int = 15) -> Optional[List[Dict]]:
        """
        Extract top keywords from text
        
        Args:
            text (str): Input text
            top_n (int): Number of keywords to extract
            
        Returns:
            List of dicts with keyword and score
        """
        try:
            if not self.model:
                logger.error("KeyBERT model not initialized")
                return None
            
            if not text or len(text.strip()) < 50:
                return None
            
            # Clean text
            clean_text = self._clean_text(text)
            
            # Extract keywords
            logger.info(f"Extracting top {top_n} keywords...")
            keywords = self.model.extract_keywords(
                clean_text,
                keyphrase_ngram_range=(1, 3),  # 1-3 word phrases
                stop_words='english',
                top_n=top_n,
                diversity=0.7  # Diverse keywords
            )
            
            # Format results
            results = [
                {
                    'keyword': kw[0],
                    'score': round(kw[1], 3),
                    'relevance': self._get_relevance_label(kw[1])
                }
                for kw in keywords
            ]
            
            logger.info(f"Extracted {len(results)} keywords")
            return results
            
        except Exception as e:
            logger.error(f"Keyword extraction error: {str(e)}")
            return None
    
    def _clean_text(self, text: str) -> str:
        """Clean text for keyword extraction"""
        if not text:
            return ""
        
        # Remove URLs
        text = re.sub(r'http[s]?://\S+', '', text)
        
        # Remove email addresses
        text = re.sub(r'\S+@\S+', '', text)
        
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        return text.strip()
    
    def _get_relevance_label(self, score: float) -> str:
        """Convert score to relevance label"""
        if score >= 0.6:
            return "High"
        elif score >= 0.4:
            return "Medium"
        else:
            return "Low"
    
    def get_top_keywords_simple(self, text: str, n: int = 10) -> List[str]:
        """
        Get simple list of top keywords
        
        Args:
            text (str): Input text
            n (int): Number of keywords
            
        Returns:
            List of keyword strings
        """
        results = self.extract_keywords(text, top_n=n)
        if not results:
            return []
        
        return [kw['keyword'] for kw in results]
