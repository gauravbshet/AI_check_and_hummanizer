import React, { useState, useEffect } from "react";
import FileUpload from "../components/FileUpload";
import ResultCard from "../components/ResultCard";
import HighlightedText from "../components/HighlightedText";
import { uploadPDF, checkHealth } from "../services/api";

/**
 * Dashboard Page
 * Main page displaying file upload and analysis results.
 */
function Dashboard() {
    const [result, setResult] = useState(null);
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState(null);
    const [backendStatus, setBackendStatus] = useState(null);

    // Check backend health on mount
    useEffect(() => {
        const checkBackend = async () => {
            try {
                const health = await checkHealth();
                setBackendStatus(health);
            } catch (err) {
                setBackendStatus({ error: err.message });
            }
        };

        checkBackend();
    }, []);

    const handleFileSelected = async (file) => {
        setError(null);
        setResult(null);
        setIsLoading(true);

        try {
            const analysisResult = await uploadPDF(file, (progress) => {
                console.log(`Upload progress: ${progress}%`);
            });

            setResult(analysisResult);
        } catch (err) {
            setError(err.message || "An error occurred during analysis");
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-blue-50">
            {/* Header */}
            <header className="bg-white shadow-sm border-b border-gray-200">
                <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
                    <div className="flex items-center justify-between">
                        <div>
                            <h1 className="text-3xl font-bold text-gray-900">
                                AI Content Detector
                            </h1>
                            <p className="text-gray-600 mt-1">
                                Detect AI-generated content in PDF documents
                            </p>
                        </div>

                        {/* Backend Status Badge */}
                        <div className="hidden md:block">
                            {backendStatus?.status === "healthy" ? (
                                <div className="flex items-center gap-2 text-green-600 text-sm">
                                    <span className="w-2 h-2 bg-green-600 rounded-full"></span>
                                    Backend Online
                                </div>
                            ) : backendStatus?.error ? (
                                <div className="flex items-center gap-2 text-red-600 text-sm">
                                    <span className="w-2 h-2 bg-red-600 rounded-full animate-pulse"></span>
                                    {backendStatus.error}
                                </div>
                            ) : (
                                <div className="flex items-center gap-2 text-gray-500 text-sm">
                                    <span className="w-2 h-2 bg-gray-400 rounded-full animate-pulse"></span>
                                    Checking...
                                </div>
                            )}
                        </div>
                    </div>
                </div>
            </header>

            {/* Main Content */}
            <main className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
                {/* File Upload Section */}
                <div className="mb-12">
                    <FileUpload
                        onFileSelected={handleFileSelected}
                        disabled={isLoading}
                        isLoading={isLoading}
                    />
                </div>

                {/* Error Message */}
                {error && (
                    <div className="mb-8 p-4 bg-red-50 border border-red-200 rounded-lg">
                        <div className="flex items-start">
                            <span className="text-red-600 text-2xl mr-3">⚠️</span>
                            <div>
                                <h3 className="font-semibold text-red-800">Error</h3>
                                <p className="text-red-700 text-sm mt-1">{error}</p>
                            </div>
                        </div>
                    </div>
                )}

                {/* Results Section */}
                {result && (
                    <div className="space-y-8 animate-fadeIn">
                        {/* Result Card */}
                        <div>
                            <ResultCard result={result} />
                        </div>

                        {/* Highlighted Text */}
                        <div>
                            <HighlightedText chunks={result.chunks} />
                        </div>

                        {/* Document Info */}
                        <div className="bg-blue-50 border border-blue-200 rounded-lg p-6">
                            <h3 className="font-semibold text-gray-900 mb-3">Document Information</h3>
                            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
                                <div>
                                    <p className="text-gray-600">Document Name</p>
                                    <p className="font-medium text-gray-900">{result.document_name}</p>
                                </div>
                                <div>
                                    <p className="text-gray-600">Total Chunks</p>
                                    <p className="font-medium text-gray-900">{result.total_chunks}</p>
                                </div>
                                <div>
                                    <p className="text-gray-600">Suspicious Chunks</p>
                                    <p className="font-medium text-gray-900">{result.suspicious_count}</p>
                                </div>
                                <div>
                                    <p className="text-gray-600">Confidence</p>
                                    <p className="font-medium text-gray-900">
                                        {Math.round(result.confidence_score * 100)}%
                                    </p>
                                </div>
                            </div>
                        </div>

                        {/* Disclaimer */}
                        <div className="bg-amber-50 border border-amber-200 rounded-lg p-6">
                            <h3 className="font-semibold text-amber-900 mb-2">⚠️ Important Disclaimer</h3>
                            <ul className="text-sm text-amber-800 space-y-1 list-disc list-inside">
                                <li>This tool uses linguistic pattern analysis and may have false positives/negatives</li>
                                <li>Formulaic human writing (legal, technical) may be flagged as AI</li>
                                <li>Advanced AI-humanization tools can bypass detection</li>
                                <li>For academic integrity, manual review is recommended</li>
                            </ul>
                        </div>

                        {/* Reset Button */}
                        <button
                            onClick={() => {
                                setResult(null);
                                setError(null);
                            }}
                            className="w-full bg-blue-600 hover:bg-blue-700 text-white font-semibold py-3 rounded-lg transition-colors duration-200"
                        >
                            Analyze Another PDF
                        </button>
                    </div>
                )}

                {/* Empty State */}
                {!result && !isLoading && !error && (
                    <div className="text-center py-12">
                        <p className="text-gray-500 text-lg">
                            Upload a PDF to get started with AI detection analysis
                        </p>
                    </div>
                )}
            </main>

            {/* Footer */}
            <footer className="bg-gray-50 border-t border-gray-200 mt-16">
                <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-8 text-center text-gray-600 text-sm">
                    <p>
                        AI Content Detector v1.0 • Uses{" "}
                        <span className="font-semibold">roberta-base-openai-detector</span>
                    </p>
                    <p className="mt-2">
                        Model trained on GPT-2/GPT-3 text patterns • May struggle with newer models
                    </p>
                </div>
            </footer>
        </div>
    );
}

export default Dashboard;
