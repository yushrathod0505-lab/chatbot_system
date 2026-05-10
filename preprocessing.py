"""
Text preprocessing module for NLP
Handles tokenization, stopword removal, and text normalization
"""

import re
import string
from typing import List, Tuple
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Common English stopwords
STOPWORDS = {
    'a', 'about', 'above', 'after', 'again', 'against', 'all', 'am', 'an', 'and', 
    'any', 'are', "aren't", 'as', 'at', 'be', 'because', 'been', 'before', 'being', 
    'below', 'between', 'both', 'but', 'by', "can't", 'cannot', 'could', "couldn't", 
    'did', "didn't", 'do', 'does', "doesn't", 'doing', "don't", 'down', 'during', 'each', 
    'few', 'for', 'from', 'further', 'had', "hadn't", 'has', "hasn't", 'have', "haven't", 
    'having', 'he', "he'd", "he'll", "he's", 'her', 'here', "here's", 'hers', 'herself', 
    'him', 'himself', 'his', 'how', "how's", 'i', "i'd", "i'll", "i'm", "i've", 'if', 
    'in', 'into', 'is', "isn't", 'it', "it's", 'its', 'itself', "let's", 'me', "me", 
    'might', 'more', 'most', "mustn't", 'my', 'myself', 'no', 'nor', 'not', 'of', 'off', 
    'on', 'once', 'only', 'or', 'other', 'ought', 'our', 'ours', 'ourselves', 'out', 
    'over', 'own', 'same', "shan't", 'she', "she'd", "she'll", "she's", 'should', 
    "shouldn't", 'so', 'some', 'such', 'than', 'that', "that's", 'the', 'their', 
    'theirs', 'them', 'themselves', 'then', 'there', "there's", 'these', 'they', "they'd", 
    "they'll", "they're", "they've", 'this', 'those', 'through', 'to', 'too', 'under', 
    'until', 'up', 'very', 'was', "wasn't", 'we', "we'd", "we'll", "we're", "we've", 
    'were', "weren't", 'what', "what's", 'when', "when's", 'where', "where's", 'which', 
    'while', 'who', "who's", 'whom', 'why', "why's", 'with', "won't", 'would', 
    "wouldn't", 'you', "you'd", "you'll", "you're", "you've", 'your', 'yours', 'yourself', 
    'yourselves'
}


class TextPreprocessor:
    """Handles text preprocessing for NLP tasks"""
    
    def __init__(self, use_stopword_removal: bool = True, 
                 use_lowercasing: bool = True,
                 use_punctuation_removal: bool = False):
        """
        Initialize preprocessor with configuration
        
        Args:
            use_stopword_removal: Whether to remove stopwords
            use_lowercasing: Whether to convert text to lowercase
            use_punctuation_removal: Whether to remove punctuation
        """
        self.use_stopword_removal = use_stopword_removal
        self.use_lowercasing = use_lowercasing
        self.use_punctuation_removal = use_punctuation_removal
        logger.info("TextPreprocessor initialized")
    
    def preprocess_input(self, text: str, max_length: int = 1000) -> Tuple[str, str]:
        """
        Preprocess user input for model inference
        Performs full preprocessing pipeline
        
        Args:
            text: Raw user input
            max_length: Maximum input length
            
        Returns:
            Tuple of (cleaned_text, original_text)
        """
        if not isinstance(text, str):
            raise ValueError("Input must be a string")
        
        if len(text) == 0:
            raise ValueError("Input cannot be empty")
        
        if len(text) > max_length:
            text = text[:max_length]
            logger.warning(f"Input truncated to {max_length} characters")
        
        original_text = text.strip()
        
        # Normalize whitespace
        text = ' '.join(text.split())
        
        # Lowercase
        if self.use_lowercasing:
            text = text.lower()
        
        # Remove punctuation (optional)
        if self.use_punctuation_removal:
            text = self._remove_punctuation(text)
        
        return text, original_text
    
    def tokenize(self, text: str) -> List[str]:
        """
        Tokenize text into words
        
        Args:
            text: Text to tokenize
            
        Returns:
            List of tokens
        """
        # Simple word tokenization
        tokens = re.findall(r'\b\w+\b', text.lower())
        return tokens
    
    def remove_stopwords(self, tokens: List[str]) -> List[str]:
        """
        Remove stopwords from token list
        
        Args:
            tokens: List of tokens
            
        Returns:
            Filtered token list
        """
        if not self.use_stopword_removal:
            return tokens
        
        return [token for token in tokens if token not in STOPWORDS]
    
    def _remove_punctuation(self, text: str) -> str:
        """
        Remove punctuation from text
        
        Args:
            text: Input text
            
        Returns:
            Text without punctuation
        """
        return text.translate(str.maketrans('', '', string.punctuation))
    
    def extract_keywords(self, text: str, num_keywords: int = 5) -> List[str]:
        """
        Extract important keywords from text
        
        Args:
            text: Input text
            num_keywords: Number of keywords to extract
            
        Returns:
            List of keywords
        """
        tokens = self.tokenize(text)
        filtered = self.remove_stopwords(tokens)
        
        # Return most common tokens (simple approach)
        from collections import Counter
        if filtered:
            freq_dist = Counter(filtered)
            return [word for word, _ in freq_dist.most_common(num_keywords)]
        return []
    
    def get_text_stats(self, text: str) -> dict:
        """
        Get text statistics
        
        Args:
            text: Input text
            
        Returns:
            Dictionary with statistics
        """
        tokens = self.tokenize(text)
        unique_tokens = set(tokens)
        filtered = self.remove_stopwords(tokens)
        
        return {
            'character_count': len(text),
            'word_count': len(tokens),
            'unique_word_count': len(unique_tokens),
            'meaningful_word_count': len(filtered),
            'average_word_length': round(sum(len(t) for t in tokens) / len(tokens), 2) if tokens else 0
        }


# Global preprocessor instance
preprocessor = TextPreprocessor(
    use_stopword_removal=True,
    use_lowercasing=True,
    use_punctuation_removal=False
)


def clean_text(text: str) -> str:
    """Quick text cleaning utility"""
    text, _ = preprocessor.preprocess_input(text)
    return text
