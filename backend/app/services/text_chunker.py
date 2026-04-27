"""
Text chunking and preprocessing module.
Splits long texts into manageable chunks for model inference.
"""
import logging
import re
from typing import List, Tuple

logger = logging.getLogger(__name__)


class TextChunker:
    """Splits text into chunks suitable for transformer models."""

    def __init__(self, max_chunk_tokens: int = 512, min_chunk_tokens: int = 20, overlap: int = 50):
        """
        Initialize text chunker.

        Args:
            max_chunk_tokens: Maximum tokens per chunk
            min_chunk_tokens: Minimum tokens per chunk
            overlap: Number of tokens to overlap between chunks
        """
        self.max_chunk_tokens = max_chunk_tokens
        self.min_chunk_tokens = min_chunk_tokens
        self.overlap = overlap

    def chunk_text(self, text: str) -> List[str]:
        """
        Split text into chunks by sentences for better readability.

        Args:
            text: Text to chunk

        Returns:
            List of text chunks
        """
        # First, try to split by sentences
        sentences = self._split_sentences(text)

        if not sentences:
            # If sentence splitting fails, use basic splitting
            return self._chunk_by_tokens(text)

        # Combine sentences into chunks
        chunks = []
        current_chunk = []
        current_tokens = 0

        for sentence in sentences:
            sentence_tokens = self._estimate_tokens(sentence)

            # If single sentence is too long, split it
            if sentence_tokens > self.max_chunk_tokens:
                # Save current chunk if not empty
                if current_chunk:
                    chunks.append(" ".join(current_chunk))
                    current_chunk = []
                    current_tokens = 0

                # Split long sentence into parts
                sentence_parts = self._chunk_by_tokens(sentence)
                chunks.extend(sentence_parts)
                continue

            # If adding this sentence would exceed limit
            if current_tokens + sentence_tokens > self.max_chunk_tokens and current_chunk:
                chunks.append(" ".join(current_chunk))
                current_chunk = [sentence]
                current_tokens = sentence_tokens
            else:
                current_chunk.append(sentence)
                current_tokens += sentence_tokens

        # Add remaining chunk
        if current_chunk:
            chunks.append(" ".join(current_chunk))

        # Filter out very small chunks
        chunks = [chunk for chunk in chunks if self._estimate_tokens(
            chunk) >= self.min_chunk_tokens]

        return chunks

    def _split_sentences(self, text: str) -> List[str]:
        """
        Split text into sentences using simple regex patterns.

        Args:
            text: Text to split

        Returns:
            List of sentences
        """
        # Split on common sentence boundaries
        # This is a simple regex-based approach; more sophisticated methods use spaCy/NLTK
        sentences = re.split(r'(?<=[.!?])\s+', text)

        # Clean and filter empty sentences
        sentences = [s.strip() for s in sentences if s.strip()]

        return sentences

    def _chunk_by_tokens(self, text: str) -> List[str]:
        """
        Split text by approximate token count when sentence splitting isn't suitable.

        Args:
            text: Text to chunk

        Returns:
            List of text chunks
        """
        words = text.split()
        chunks = []
        current_chunk = []
        current_tokens = 0

        for word in words:
            # Rough token estimation: 1 word ≈ 1.3 tokens
            word_tokens = int(len(word) / 4) + 1

            if current_tokens + word_tokens > self.max_chunk_tokens and current_chunk:
                chunks.append(" ".join(current_chunk))
                current_chunk = [word]
                current_tokens = word_tokens
            else:
                current_chunk.append(word)
                current_tokens += word_tokens

        if current_chunk:
            chunks.append(" ".join(current_chunk))

        return chunks

    @staticmethod
    def _estimate_tokens(text: str) -> int:
        """
        Estimate token count for text.
        Uses rough heuristic: average 4 characters per token.

        Args:
            text: Text to estimate

        Returns:
            Approximate token count
        """
        # More precise estimation could use tiktoken library
        return len(text) // 4 + 1


# Global chunker instance with default settings
text_chunker = TextChunker()
