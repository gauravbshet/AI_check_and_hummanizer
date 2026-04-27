"""
Machine learning inference engine for AI content detection.
Handles model loading and chunk-wise prediction aggregation.
"""
import logging
from typing import List, Dict, Any
from transformers import pipeline, Pipeline
import torch
from ..core.config import settings
from .text_chunker import text_chunker

logger = logging.getLogger(__name__)


class MLEngine:
    """Manages ML model loading and inference for AI detection."""

    def __init__(self):
        """Initialize the ML engine and load the detector model."""
        self.detector: Pipeline = None
        self.model_loaded = False
        self._load_model()

    def _load_model(self) -> None:
        """Load the RoBERTa detector model from Hugging Face."""
        try:
            logger.info(f"Loading model: {settings.MODEL_NAME}")

            device = settings.MODEL_DEVICE
            if device == -1 and torch.cuda.is_available():
                logger.info("CUDA available but using CPU as configured")

            self.detector = pipeline(
                "text-classification",
                model=settings.MODEL_NAME,
                device=device,
                truncation=True,
                max_length=settings.MAX_CHUNK_LENGTH,
            )

            self.model_loaded = True
            logger.info("Model loaded successfully")

        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            self.model_loaded = False
            raise

    def analyze_text(self, text: str) -> Dict[str, Any]:
        """
        Analyze text for AI-generated content.

        Args:
            text: Text to analyze

        Returns:
            Dictionary with analysis results
        """
        if not self.model_loaded:
            raise RuntimeError("ML model not loaded")

        # Chunk the text
        chunks = text_chunker.chunk_text(text)

        if not chunks:
            raise ValueError("No valid text chunks extracted")

        # Analyze each chunk
        analyzed_chunks = []
        scores = []
        suspicious_count = 0

        for chunk in chunks:
            try:
                result = self._analyze_chunk(chunk)
                analyzed_chunks.append(result)
                scores.append(result["ai_score"])

                if result["is_suspicious"]:
                    suspicious_count += 1

            except Exception as e:
                logger.error(f"Error analyzing chunk: {e}")
                # Create a neutral result for failed chunks
                analyzed_chunks.append({
                    "text": chunk,
                    "ai_score": 0.5,
                    "is_suspicious": False,
                })
                scores.append(0.5)

        # Calculate aggregate score using weighted average
        overall_score, confidence = self._calculate_aggregate_score(
            analyzed_chunks, scores
        )

        # Create explanation text
        explanation = self._generate_explanation(
            overall_score, suspicious_count, len(chunks)
        )

        return {
            "overall_ai_probability": overall_score,
            "overall_ai_percentage": overall_score * 100,
            "chunks": analyzed_chunks,
            "suspicious_count": suspicious_count,
            "confidence_score": confidence,
            "explanation": explanation,
        }

    def _analyze_chunk(self, chunk: str) -> Dict[str, Any]:
        """
        Analyze a single text chunk.

        Args:
            chunk: Text chunk to analyze

        Returns:
            Dictionary with chunk analysis
        """
        try:
            result = self.detector(
                chunk, truncation=True, max_length=settings.MAX_CHUNK_LENGTH)
        except Exception as e:
            logger.error(f"Model inference failed: {e}")
            raise

        # Extract probability for "Fake" (AI) label
        # The model outputs: [{'label': 'Fake', 'score': 0.95}, ...]
        # or [{'label': 'Real', 'score': 0.95}, ...]

        if isinstance(result, list) and len(result) > 0:
            result = result[0]

        label = result.get("label", "").lower()
        score = float(result.get("score", 0.5))

        # If label is "Real", invert the score
        if "real" in label:
            ai_score = 1.0 - score
        else:
            ai_score = score

        return {
            "text": chunk,
            "ai_score": round(ai_score, 4),
            "is_suspicious": ai_score > settings.AI_SCORE_THRESHOLD,
        }

    @staticmethod
    def _calculate_aggregate_score(
        chunks: List[Dict[str, Any]], scores: List[float]
    ) -> tuple[float, float]:
        """
        Calculate weighted aggregate AI probability.
        Weights longer chunks more heavily.

        Args:
            chunks: List of analyzed chunks
            scores: List of AI scores for each chunk

        Returns:
            Tuple of (overall_score, confidence_score)
        """
        if not chunks or not scores:
            return 0.0, 0.0

        total_weight = 0
        weighted_sum = 0

        for chunk, score in zip(chunks, scores):
            # Weight by chunk length (word count)
            weight = max(len(chunk["text"].split()), 1)
            weighted_sum += score * weight
            total_weight += weight

        overall_score = weighted_sum / total_weight if total_weight > 0 else 0.0

        # Calculate confidence based on:
        # 1. Agreement among chunks (variance)
        # 2. Text length (longer texts are more reliable)

        if len(scores) > 1:
            # Lower variance = higher confidence
            mean_score = overall_score
            variance = sum((s - mean_score) ** 2 for s in scores) / len(scores)
            # Convert variance to confidence (0 to 1)
            agreement_confidence = max(0, 1 - variance)
        else:
            agreement_confidence = 0.5

        # Length confidence: more chunks = more confidence
        # 10+ chunks = full confidence
        length_confidence = min(len(chunks) / 10, 1.0)

        # Combine confidences
        confidence = (agreement_confidence * 0.6) + (length_confidence * 0.4)

        return round(overall_score, 4), round(confidence, 4)

    @staticmethod
    def _generate_explanation(
        overall_score: float, suspicious_count: int, total_chunks: int
    ) -> str:
        """
        Generate human-readable explanation of results.

        Args:
            overall_score: Overall AI probability (0-1)
            suspicious_count: Number of suspicious chunks
            total_chunks: Total chunks analyzed

        Returns:
            Explanation string
        """
        percentage = overall_score * 100

        if percentage < 30:
            verdict = "Low confidence of AI generation"
        elif percentage < 70:
            verdict = "Moderate confidence of AI generation"
        else:
            verdict = "High confidence of AI generation"

        return (
            f"{verdict}. "
            f"Overall AI probability: {percentage:.1f}%. "
            f"{suspicious_count} out of {total_chunks} analyzed chunks exhibit AI-like patterns."
        )


# Global ML engine instance
ml_engine = MLEngine()
