"""
Pydantic schemas for request and response validation.
"""
from pydantic import BaseModel, Field
from typing import List, Optional


class ChunkAnalysis(BaseModel):
    """Analysis result for a single text chunk."""
    text: str = Field(..., description="The original text chunk")
    ai_score: float = Field(..., ge=0.0, le=1.0,
                            description="AI probability score (0.0-1.0)")
    is_suspicious: bool = Field(...,
                                description="Whether the chunk is flagged as suspicious")


class AnalysisRequest(BaseModel):
    """Request schema for PDF analysis."""
    # The file is typically sent via multipart/form-data, not JSON body
    pass


class AnalysisResponse(BaseModel):
    """Response schema for PDF analysis results."""
    document_name: str = Field(..., description="Name of the analyzed PDF")
    overall_ai_probability: float = Field(..., ge=0.0, le=1.0,
                                          description="Overall AI probability (0.0-1.0)")
    overall_ai_percentage: float = Field(..., ge=0.0, le=100.0,
                                         description="Overall AI probability as percentage (0-100)")
    explanation: str = Field(...,
                             description="Human-readable explanation of the results")
    chunks: List[ChunkAnalysis] = Field(...,
                                        description="Analysis results for each text chunk")
    total_chunks: int = Field(...,
                              description="Total number of chunks analyzed")
    suspicious_count: int = Field(...,
                                  description="Number of chunks flagged as suspicious")
    confidence_score: float = Field(..., ge=0.0, le=1.0,
                                    description="Confidence in the overall prediction")


class HealthCheckResponse(BaseModel):
    """Response schema for health check endpoint."""
    status: str = Field(..., description="Health status")
    version: str = Field(..., description="API version")
    model_loaded: bool = Field(...,
                               description="Whether the ML model is loaded")
