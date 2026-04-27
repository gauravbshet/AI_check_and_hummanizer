import React, { useState, useCallback } from "react";
import { useDropzone } from "react-dropzone";

/**
 * FileUpload Component
 * Handles PDF file upload with drag-and-drop support.
 */
function FileUpload({ onFileSelected, disabled, isLoading }) {
    const [error, setError] = useState(null);

    const onDrop = useCallback((acceptedFiles, rejectedFiles) => {
        setError(null);

        // Check for rejected files
        if (rejectedFiles.length > 0) {
            setError("Only PDF files are accepted");
            return;
        }

        // Validate file type
        const file = acceptedFiles[0];
        if (file && file.type === "application/pdf") {
            onFileSelected(file);
        } else {
            setError("Please upload a valid PDF file");
        }
    }, [onFileSelected]);

    const { getRootProps, getInputProps, isDragActive } = useDropzone({
        onDrop,
        accept: { "application/pdf": [".pdf"] },
        disabled: disabled || isLoading,
        maxFiles: 1,
    });

    return (
        <div className="w-full">
            <div
                {...getRootProps()}
                className={`
          border-2 border-dashed rounded-lg p-8 text-center cursor-pointer
          transition-colors duration-200
          ${isDragActive ? "border-blue-500 bg-blue-50" : "border-gray-300 bg-white"}
          ${(disabled || isLoading) ? "opacity-50 cursor-not-allowed" : "hover:border-blue-400"}
        `}
            >
                <input {...getInputProps()} />

                <svg
                    className="mx-auto h-12 w-12 text-gray-400 mb-4"
                    stroke="currentColor"
                    fill="none"
                    viewBox="0 0 48 48"
                >
                    <path
                        d="M28 8H12a4 4 0 00-4 4v20a4 4 0 004 4h24a4 4 0 004-4V20"
                        strokeWidth={2}
                        strokeLinecap="round"
                        strokeLinejoin="round"
                    />
                    <path
                        d="M14 20l10-10 10 10M24 12v16"
                        strokeWidth={2}
                        strokeLinecap="round"
                        strokeLinejoin="round"
                    />
                </svg>

                {isDragActive ? (
                    <div>
                        <p className="text-lg font-semibold text-blue-600">
                            Drop your PDF here
                        </p>
                    </div>
                ) : (
                    <div>
                        <p className="text-lg font-semibold text-gray-700">
                            Drag and drop your PDF here
                        </p>
                        <p className="text-sm text-gray-500 mt-2">
                            or click to browse your computer
                        </p>
                        <p className="text-xs text-gray-400 mt-4">
                            Maximum file size: 50MB
                        </p>
                    </div>
                )}

                {isLoading && (
                    <div className="mt-4">
                        <div className="inline-block">
                            <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-blue-600"></div>
                        </div>
                        <p className="text-sm text-gray-600 mt-2">Analyzing...</p>
                    </div>
                )}
            </div>

            {error && (
                <div className="mt-4 p-3 bg-red-50 border border-red-200 rounded-lg">
                    <p className="text-sm text-red-600">{error}</p>
                </div>
            )}
        </div>
    );
}

export default FileUpload;
