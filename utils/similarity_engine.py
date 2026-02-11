from sentence_transformers import SentenceTransformer, util
from typing import List, Dict, Optional
import logging
import torch

logger = logging.getLogger(__name__)

class SimilarityEngine:
    """Calculate semantic similarity between texts using embeddings"""
    
    def __init__(self):
        try:
            logger.info("Initializing sentence transformer model...")
            self.model = SentenceTransformer('all-MiniLM-L6-v2')
            logger.info("Similarity engine initialized successfully")
            
            # Cache for embeddings
            self.embedding_cache = {}
            
        except Exception as e:
            logger.error(f"Error initializing similarity engine: {str(e)}")
            self.model = None
    
    def get_embedding(self, text: str) -> Optional[torch.Tensor]:
        """
        Get embedding for text
        
        Args:
            text (str): Input text
            
        Returns:
            Embedding tensor
        """
        try:
            if not self.model:
                logger.error("Model not initialized")
                return None
            
            if not text or len(text.strip()) < 10:
                return None
            
            # Truncate if too long
            if len(text) > 5000:
                text = text[:5000]
            
            # Check cache
            text_hash = hash(text)
            if text_hash in self.embedding_cache:
                return self.embedding_cache[text_hash]
            
            # Generate embedding
            embedding = self.model.encode(text, convert_to_tensor=True)
            
            # Cache it
            self.embedding_cache[text_hash] = embedding
            
            return embedding
            
        except Exception as e:
            logger.error(f"Embedding generation error: {str(e)}")
            return None
    
    def calculate_similarity(self, text1: str, text2: str) -> Optional[float]:
        """
        Calculate similarity between two texts
        
        Args:
            text1 (str): First text
            text2 (str): Second text
            
        Returns:
            Similarity score (0-1)
        """
        try:
            embedding1 = self.get_embedding(text1)
            embedding2 = self.get_embedding(text2)
            
            if embedding1 is None or embedding2 is None:
                return None
            
            # Calculate cosine similarity
            similarity = util.pytorch_cos_sim(embedding1, embedding2)
            
            return float(similarity.item())
            
        except Exception as e:
            logger.error(f"Similarity calculation error: {str(e)}")
            return None
    
    def find_similar_texts(self, query_text: str, corpus: List[str], 
                          top_k: int = 5) -> Optional[List[Dict]]:
        """
        Find most similar texts from a corpus
        
        Args:
            query_text (str): Query text
            corpus (List[str]): List of texts to search
            top_k (int): Number of results to return
            
        Returns:
            List of dicts with text index and similarity score
        """
        try:
            if not self.model or not corpus:
                return None
            
            logger.info(f"Finding {top_k} similar texts from corpus of {len(corpus)}")
            
            # Get query embedding
            query_embedding = self.get_embedding(query_text)
            if query_embedding is None:
                return None
            
            # Get corpus embeddings
            corpus_embeddings = []
            for text in corpus:
                emb = self.get_embedding(text)
                if emb is not None:
                    corpus_embeddings.append(emb)
                else:
                    corpus_embeddings.append(torch.zeros_like(query_embedding))
            
            # Stack embeddings
            corpus_embeddings = torch.stack(corpus_embeddings)
            
            # Calculate similarities
            similarities = util.pytorch_cos_sim(query_embedding, corpus_embeddings)[0]
            
            # Get top-k results
            top_results = torch.topk(similarities, k=min(top_k, len(corpus)))
            
            # Format results
            results = []
            for score, idx in zip(top_results[0], top_results[1]):
                results.append({
                    'index': int(idx),
                    'similarity': round(float(score), 3),
                    'match_quality': self._get_match_quality(float(score))
                })
            
            logger.info(f"Found {len(results)} similar texts")
            return results
            
        except Exception as e:
            logger.error(f"Similar texts search error: {str(e)}")
            return None
    
    def _get_match_quality(self, score: float) -> str:
        """Convert similarity score to match quality"""
        if score >= 0.8:
            return "Excellent"
        elif score >= 0.6:
            return "Good"
        elif score >= 0.4:
            return "Fair"
        else:
            return "Poor"
    
    def clear_cache(self):
        """Clear embedding cache"""
        self.embedding_cache = {}
        logger.info("Embedding cache cleared")
