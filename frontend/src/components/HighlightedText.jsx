import React from "react";

/**
 * HighlightedText Component
 * Displays analyzed text with chunk highlighting based on AI probability.
 */
function HighlightedText({ chunks }) {
    if (!chunks || chunks.length === 0) return null;

    const getHighlightClass = (aiScore) => {
        if (aiScore > 0.85) return "bg-red-300 border-b-2 border-red-600";
        if (aiScore > 0.75) return "bg-red-200 border-b-2 border-red-500";
        if (aiScore > 0.65) return "bg-orange-200 border-b-2 border-orange-500";
        if (aiScore > 0.55) return "bg-yellow-200 border-b-2 border-yellow-500";
        return "";
    };

    return (
        <div className="w-full">
            <h3 className="text-lg font-semibold text-gray-800 mb-4">
                Highlighted Text Analysis
            </h3>

            <div className="bg-white border border-gray-200 rounded-lg p-6 shadow-sm">
                {/* Legend */}
                <div className="grid grid-cols-2 md:grid-cols-4 gap-2 mb-6 pb-4 border-b border-gray-200">
                    <div className="flex items-center gap-2">
                        <span className="w-4 h-4 bg-red-300 border-b-2 border-red-600 rounded"></span>
                        <span className="text-xs text-gray-600">&gt;85% AI</span>
                    </div>
                    <div className="flex items-center gap-2">
                        <span className="w-4 h-4 bg-red-200 border-b-2 border-red-500 rounded"></span>
                        <span className="text-xs text-gray-600">75-85% AI</span>
                    </div>
                    <div className="flex items-center gap-2">
                        <span className="w-4 h-4 bg-orange-200 border-b-2 border-orange-500 rounded"></span>
                        <span className="text-xs text-gray-600">65-75% AI</span>
                    </div>
                    <div className="flex items-center gap-2">
                        <span className="w-4 h-4 bg-yellow-200 border-b-2 border-yellow-500 rounded"></span>
                        <span className="text-xs text-gray-600">55-65% AI</span>
                    </div>
                </div>

                {/* Text with highlights */}
                <div className="text-gray-700 leading-relaxed text-sm md:text-base">
                    {chunks.map((chunk, index) => (
                        <ChunkSpan key={index} chunk={chunk} highlightClass={getHighlightClass(chunk.ai_score)} />
                    ))}
                </div>
            </div>
        </div>
    );
}

/**
 * ChunkSpan Component
 * Individual chunk with hover tooltip showing AI score.
 */
function ChunkSpan({ chunk, highlightClass }) {
    const [showTooltip, setShowTooltip] = React.useState(false);

    return (
        <span
            className={`relative inline ${highlightClass} cursor-help transition-all duration-200 hover:opacity-80`}
            onMouseEnter={() => setShowTooltip(true)}
            onMouseLeave={() => setShowTooltip(false)}
        >
            {chunk.text}

            {/* Tooltip */}
            {showTooltip && (
                <div className="absolute bottom-full left-1/2 transform -translate-x-1/2 mb-2 z-10">
                    <div className="bg-gray-900 text-white text-xs rounded-lg py-2 px-3 whitespace-nowrap">
                        <p>AI Score: <span className="font-semibold">{Math.round(chunk.ai_score * 100)}%</span></p>
                        {chunk.is_suspicious && <p className="text-red-300">⚠ Suspicious</p>}
                        {/* Triangle pointer */}
                        <div className="absolute top-full left-1/2 transform -translate-x-1/2 w-0 h-0 border-l-4 border-r-4 border-t-4 border-l-transparent border-r-transparent border-t-gray-900"></div>
                    </div>
                </div>
            )}

            {/* Space between chunks */}
            {/* Space is naturally preserved in the text */}
        </span>
    );
}

export default HighlightedText;
