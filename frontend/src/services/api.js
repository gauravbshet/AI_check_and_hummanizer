/**
 * API service for communicating with the backend.
 * Handles PDF upload and analysis requests.
 */

import axios from "axios";

// API base URL - adjust based on environment
const API_BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

// Create axios instance
const api = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        "Content-Type": "application/json",
    },
});

/**
 * Upload a PDF file for analysis.
 * @param {File} file - The PDF file to upload
 * @param {Function} onProgress - Progress callback function
 * @returns {Promise} Analysis results from backend
 */
export const uploadPDF = async (file, onProgress) => {
    const formData = new FormData();
    formData.append("file", file);

    try {
        const response = await api.post("/api/analyze", formData, {
            headers: {
                "Content-Type": "multipart/form-data",
            },
            onUploadProgress: (progressEvent) => {
                if (onProgress) {
                    const percentCompleted = Math.round(
                        (progressEvent.loaded * 100) / progressEvent.total
                    );
                    onProgress(percentCompleted);
                }
            },
        });

        return response.data;
    } catch (error) {
        if (error.response) {
            // Server responded with error status
            throw new Error(error.response.data.detail || "Analysis failed");
        } else if (error.request) {
            // Request made but no response
            throw new Error("No response from server. Is the backend running?");
        } else {
            // Error in request setup
            throw error;
        }
    }
};

/**
 * Check backend health status.
 * @returns {Promise} Health check response
 */
export const checkHealth = async () => {
    try {
        const response = await api.get("/api/health");
        return response.data;
    } catch (error) {
        throw new Error("Failed to connect to backend");
    }
};

export default api;
