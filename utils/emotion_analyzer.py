from transformers import pipeline
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)

class EmotionAnalyzer:
    """Analyze emotions in text using emotion classification model"""
    
    def __init__(self):
        try:
            logger.info("Initializing emotion analysis model...")
            self.emotion_pipeline = pipeline(
                "text-classification",
                model="j-hartmann/emotion-english-distilroberta-base",
                top_k=None,  # Return all emotions
                device=-1  # CPU
            )
            
            # Emotion labels and their properties
            self.emotion_info = {
                'joy': {'emoji': '😊', 'color': '#10b981'},
                'sadness': {'emoji': '😢', 'color': '#3b82f6'},
                'anger': {'emoji': '😠', 'color': '#ef4444'},
                'fear': {'emoji': '😨', 'color': '#8b5cf6'},
                'surprise': {'emoji': '😲', 'color': '#f59e0b'},
                'disgust': {'emoji': '🤢', 'color': '#84cc16'},
                'neutral': {'emoji': '😐', 'color': '#6b7280'}
            }
            
            logger.info("Emotion analyzer initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing emotion analyzer: {str(e)}")
            self.emotion_pipeline = None
    
    def analyze_emotions(self, text: str) -> Optional[Dict]:
        """
        Analyze emotions in text
        
        Args:
            text (str): Input text
            
        Returns:
            Dict with emotion analysis results
        """
        try:
            if not self.emotion_pipeline:
                logger.error("Emotion pipeline not initialized")
                return None
            
            if not text or len(text.strip()) < 20:
                return None
            
            # Use chunks for long text
            chunks = self._chunk_text(text)
            
            logger.info(f"Analyzing emotions in {len(chunks)} chunks...")
            
            # Analyze each chunk
            all_results = []
            for chunk in chunks:
                try:
                    result = self.emotion_pipeline(chunk)[0]
                    all_results.append(result)
                except Exception as e:
                    logger.warning(f"Error analyzing chunk: {str(e)}")
                    continue
            
            if not all_results:
                return None
            
            # Aggregate results
            aggregated = self._aggregate_emotions(all_results)
            
            # Get dominant emotion
            dominant = max(aggregated.items(), key=lambda x: x[1])
            
            # Format results
            formatted_emotions = []
            for emotion, score in sorted(aggregated.items(), key=lambda x: x[1], reverse=True):
                emotion_data = {
                    'emotion': emotion.title(),
                    'score': round(score, 3),
                    'percentage': round(score * 100, 1),
                    'emoji': self.emotion_info.get(emotion, {}).get('emoji', ''),
                    'color': self.emotion_info.get(emotion, {}).get('color', '#6b7280'),
                    'intensity': self._get_intensity_level(score)
                }
                formatted_emotions.append(emotion_data)
            
            result = {
                'dominant_emotion': {
                    'emotion': dominant[0].title(),
                    'score': round(dominant[1], 3),
                    'emoji': self.emotion_info.get(dominant[0], {}).get('emoji', '')
                },
                'all_emotions': formatted_emotions,
                'emotion_diversity': self._calculate_diversity(aggregated)
            }
            
            logger.info(f"Dominant emotion: {dominant[0]} ({dominant[1]:.3f})")
            return result
            
        except Exception as e:
            logger.error(f"Emotion analysis error: {str(e)}")
            return None
    
    def _chunk_text(self, text: str, max_length: int = 500) -> List[str]:
        """Split text into chunks for analysis"""
        words = text.split()
        chunks = []
        
        current_chunk = []
        current_length = 0
        
        for word in words:
            current_chunk.append(word)
            current_length += len(word) + 1
            
            if current_length >= max_length:
                chunks.append(' '.join(current_chunk))
                current_chunk = []
                current_length = 0
        
        if current_chunk:
            chunks.append(' '.join(current_chunk))
        
        return chunks[:5]  # Limit to 5 chunks
    
    def _aggregate_emotions(self, results: List[List[Dict]]) -> Dict[str, float]:
        """Aggregate emotion scores from multiple chunks"""
        emotion_scores = {}
        
        for chunk_results in results:
            for emotion_data in chunk_results:
                emotion = emotion_data['label']
                score = emotion_data['score']
                
                if emotion not in emotion_scores:
                    emotion_scores[emotion] = []
                emotion_scores[emotion].append(score)
        
        # Average scores
        aggregated = {}
        for emotion, scores in emotion_scores.items():
            aggregated[emotion] = sum(scores) / len(scores)
        
        return aggregated
    
    def _get_intensity_level(self, score: float) -> str:
        """Convert score to intensity level"""
        if score >= 0.6:
            return "Strong"
        elif score >= 0.3:
            return "Moderate"
        else:
            return "Weak"
    
    def _calculate_diversity(self, emotions: Dict[str, float]) -> str:
        """Calculate emotion diversity"""
        # Count emotions above threshold
        significant_emotions = sum(1 for score in emotions.values() if score > 0.2)
        
        if significant_emotions >= 4:
            return "High diversity"
        elif significant_emotions >= 2:
            return "Moderate diversity"
        else:
            return "Low diversity"
