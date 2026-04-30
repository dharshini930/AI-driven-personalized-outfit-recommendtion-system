import axios from 'axios';

const API_BASE = process.env.REACT_APP_API_URL || 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE,
  withCredentials: true,
  timeout: 60000,
});

export const uploadImage = (formData, onProgress) =>
  api.post('/upload-image/', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
    onUploadProgress: e => onProgress && onProgress(Math.round((e.loaded * 100) / e.total)),
  });

export const analyzeImage = (imageId) =>
  api.post('/analyze-face/', { image_id: imageId });

export const getRecommendations = (imageId) =>
  api.get(`/get-recommendations/${imageId}/`);

export const getHistory = () => api.get('/history/');

export default api;
