from typing import Dict, List, Optional
import re
import logging

logger = logging.getLogger(__name__)

class CredibilityScorer:
    """Assess article credibility using multiple heuristics"""
    
    def __init__(self):
        # Clickbait indicators
        self.clickbait_patterns = [
            r'\byou won\'t believe\b',
            r'\bshocking\b',
            r'\bthis one trick\b',
            r'\bdoctors hate\b',
            r'\bnumber \d+ will\b',
            r'\bwhat happens next\b',
            r'\bamaze you\b',
            r'\bthis is why\b',
            r'\bthe reason why\b'
        ]
        
        # Sensational words
        self.sensational_words = [
            'shocking', 'unbelievable', 'outrageous', 'scandal', 'bombshell',
            'devastating', 'breaking', 'exclusive', 'leaked', 'exposed',
            'miracle', 'disaster', 'crisis', 'explosive', 'controversial'
        ]
        
        # Bias indicators
        self.bias_words = [
            'always', 'never', 'everyone', 'nobody', 'obviously',
            'clearly', 'undoubtedly', 'certainly', 'definitely'
        ]
        
        logger.info("Credibility scorer initialized")
    
    def score_credibility(self, text: str, title: str = "") -> Optional[Dict]:
        """
        Score article credibility
        
        Args:
            text (str): Article text
            title (str): Article title
            
        Returns:
            Dict with credibility score and indicators
        """
        try:
            if not text or len(text.strip()) < 100:
                return None
            
            logger.info("Scoring article credibility...")
            
            # Individual scores
            clickbait_score = self._check_clickbait(title or text[:200])
            sensationalism_score = self._check_sensationalism(text)
            writing_quality_score = self._check_writing_quality(text)
            bias_score = self._check_bias(text)
            structure_score = self._check_structure(text)
            
            # Calculate overall score (0-100)
            overall_score = (
                (100 - clickbait_score) * 0.25 +
                (100 - sensationalism_score) * 0.20 +
                writing_quality_score * 0.25 +
                (100 - bias_score) * 0.15 +
                structure_score * 0.15
            )
            
            # Get credibility level
            credibility_level = self._get_credibility_level(overall_score)
            
            # Identify issues
            issues = self._identify_issues(
                clickbait_score,
                sensationalism_score,
                bias_score,
                writing_quality_score
            )
            
            result = {
                'overall_score': round(overall_score, 1),
                'credibility_level': credibility_level,
                'scores': {
                    'clickbait': round(100 - clickbait_score, 1),
                    'sensationalism': round(100 - sensationalism_score, 1),
                    'writing_quality': round(writing_quality_score, 1),
                    'objectivity': round(100 - bias_score, 1),
                    'structure': round(structure_score, 1)
                },
                'issues_found': issues,
                'recommendation': self._get_recommendation(overall_score)
            }
            
            logger.info(f"Credibility score: {overall_score:.1f} ({credibility_level})")
            return result
            
        except Exception as e:
            logger.error(f"Credibility scoring error: {str(e)}")
            return None
    
    def _check_clickbait(self, text: str) -> float:
        """Check for clickbait patterns (0-100, higher = more clickbait)"""
        text_lower = text.lower()
        score = 0
        
        # Check patterns
        for pattern in self.clickbait_patterns:
            if re.search(pattern, text_lower):
                score += 20
        
        # Check for excessive caps
        if text:
            caps_ratio = sum(1 for c in text if c.isupper()) / len(text)
            if caps_ratio > 0.3:
                score += 30
        
        # Check for excessive punctuation
        exclamation_count = text.count('!')
        if exclamation_count > 2:
            score += min(exclamation_count * 10, 50)
        
        return min(score, 100)
    
    def _check_sensationalism(self, text: str) -> float:
        """Check for sensational language (0-100, higher = more sensational)"""
        text_lower = text.lower()
        words = text_lower.split()
        
        if not words:
            return 0
        
        sensational_count = sum(1 for word in words if word in self.sensational_words)
        ratio = (sensational_count / len(words)) * 100
        
        return min(ratio * 50, 100)
    
    def _check_writing_quality(self, text: str) -> float:
        """Check writing quality (0-100, higher = better quality)"""
        score = 100
        
        sentences = text.split('.')
        words = text.split()
        
        if not sentences or not words:
            return 50
        
        # Average sentence length
        avg_sentence_length = len(words) / len(sentences)
        if avg_sentence_length < 5 or avg_sentence_length > 40:
            score -= 20
        
        # Check for proper capitalization
        if text and not text[0].isupper():
            score -= 10
        
        # Check for spelling/grammar indicators (basic)
        # Count repeated words
        word_list = [w.lower() for w in words]
        unique_ratio = len(set(word_list)) / len(word_list) if word_list else 0
        if unique_ratio < 0.3:
            score -= 20
        
        return max(score, 0)
    
    def _check_bias(self, text: str) -> float:
        """Check for biased language (0-100, higher = more biased)"""
        text_lower = text.lower()
        words = text_lower.split()
        
        if not words:
            return 0
        
        bias_count = sum(1 for word in words if word in self.bias_words)
        ratio = (bias_count / len(words)) * 100
        
        return min(ratio * 30, 100)
    
    def _check_structure(self, text: str) -> float:
        """Check article structure (0-100, higher = better structure)"""
        score = 100
        
        # Check length
        word_count = len(text.split())
        if word_count < 100:
            score -= 30
        elif word_count > 5000:
            score -= 10
        
        # Check paragraphs
        paragraphs = text.split('\n\n')
        if len(paragraphs) < 2:
            score -= 20
        
        return max(score, 0)
    
    def _get_credibility_level(self, score: float) -> str:
        """Get credibility level from score"""
        if score >= 80:
            return "High"
        elif score >= 60:
            return "Moderate"
        elif score >= 40:
            return "Low"
        else:
            return "Very Low"
    
    def _identify_issues(self, clickbait: float, sensationalism: float, 
                        bias: float, quality: float) -> List[str]:
        """Identify specific issues"""
        issues = []
        
        if clickbait > 30:
            issues.append("Contains clickbait elements")
        if sensationalism > 30:
            issues.append("Uses sensational language")
        if bias > 40:
            issues.append("Shows potential bias")
        if quality < 60:
            issues.append("Writing quality concerns")
        
        return issues if issues else ["No major issues detected"]
    
    def _get_recommendation(self, score: float) -> str:
        """Get recommendation based on score"""
        if score >= 80:
            return "Appears to be a credible source"
        elif score >= 60:
            return "Generally credible, verify important claims"
        elif score >= 40:
            return "Verify information with other sources"
        else:
            return "Exercise caution, verify all claims"
