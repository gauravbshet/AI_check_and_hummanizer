import React from "react";

/**
 * ResultCard Component
 * Displays the overall analysis result with circular progress indicator.
 */
function ResultCard({ result }) {
    if (!result) return null;

    const { overall_ai_percentage, explanation, suspicious_count, total_chunks, confidence_score } = result;

    // Determine color based on percentage
    const getColorClasses = () => {
        if (overall_ai_percentage < 30) {
            return {
                bg: "bg-green-100",
                border: "border-green-300",
                circle: "text-green-600",
                badge: "bg-green-200 text-green-800",
            };
        } else if (overall_ai_percentage < 70) {
            return {
                bg: "bg-yellow-100",
                border: "border-yellow-300",
                circle: "text-yellow-600",
                badge: "bg-yellow-200 text-yellow-800",
            };
        } else {
            return {
                bg: "bg-red-100",
                border: "border-red-300",
                circle: "text-red-600",
                badge: "bg-red-200 text-red-800",
            };
        }
    };

    const colors = getColorClasses();

    // Determine verdict
    const getVerdict = () => {
        if (overall_ai_percentage < 30) return "Likely Human-Written";
        if (overall_ai_percentage < 70) return "Potentially AI-Assisted";
        return "Likely AI-Generated";
    };

    return (
        <div className={`${colors.bg} border-2 ${colors.border} rounded-lg p-8`}>
            <div className="flex flex-col md:flex-row items-center justify-between">
                {/* Circular Progress */}
                <div className="flex-shrink-0 mb-6 md:mb-0">
                    <div className="relative w-48 h-48">
                        <svg className="w-full h-full transform -rotate-90" viewBox="0 0 100 100">
                            {/* Background circle */}
                            <circle
                                cx="50"
                                cy="50"
                                r="45"
                                fill="none"
                                stroke="currentColor"
                                strokeWidth="8"
                                className="text-gray-300"
                            />
                            {/* Progress circle */}
                            <circle
                                cx="50"
                                cy="50"
                                r="45"
                                fill="none"
                                stroke="currentColor"
                                strokeWidth="8"
                                strokeDasharray={`${(overall_ai_percentage / 100) * 283} 283`}
                                className={colors.circle}
                            />
                        </svg>

                        {/* Center text */}
                        <div className="absolute inset-0 flex flex-col items-center justify-center">
                            <span className={`text-4xl font-bold ${colors.circle}`}>
                                {Math.round(overall_ai_percentage)}%
                            </span>
                            <span className="text-xs text-gray-600 mt-1">AI Probability</span>
                        </div>
                    </div>
                </div>

                {/* Analysis Details */}
                <div className="flex-1 md:ml-8">
                    <h2 className={`text-2xl font-bold ${colors.circle} mb-2`}>
                        {getVerdict()}
                    </h2>

                    <p className="text-gray-700 mb-4 leading-relaxed">
                        {explanation}
                    </p>

                    <div className="grid grid-cols-2 gap-4">
                        <div className="bg-white bg-opacity-60 rounded-lg p-3">
                            <p className="text-xs text-gray-600">Suspicious Chunks</p>
                            <p className="text-2xl font-semibold text-gray-800">
                                {suspicious_count}/{total_chunks}
                            </p>
                        </div>

                        <div className="bg-white bg-opacity-60 rounded-lg p-3">
                            <p className="text-xs text-gray-600">Confidence</p>
                            <p className="text-2xl font-semibold text-gray-800">
                                {Math.round(confidence_score * 100)}%
                            </p>
                        </div>
                    </div>

                    <div className="mt-4 text-xs text-gray-600">
                        <p>
                            ⓘ This analysis is based on linguistic patterns. It may have false positives
                            with formulaic writing or false negatives with sophisticated prompting.
                        </p>
                    </div>
                </div>
            </div>
        </div>
    );
}

export default ResultCard;
