/// <reference types="vite/client" />
import axios from 'axios';

const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'https://acadly-backend.onrender.com/api',
});

apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token && config.headers) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    // Don't redirect on login failure, let the component handle it to show the error
    if (error.response?.status === 401 && !error.config.url?.includes('/auth/login')) {
      localStorage.removeItem('token');
      window.location.href = '/professor/login';
    }
    return Promise.reject(error);
  }
);

export const api = {
  auth: {
    login: (data: any) => apiClient.post('/auth/login', data),
    register: (data: any) => apiClient.post('/auth/register', data),
    verifyEmail: (token: string) => apiClient.get(`/auth/verify/${token}`),
    forgotPassword: (data: { email: string }) => apiClient.post('/auth/forgot-password', data),
    resetPassword: (data: any) => apiClient.post('/auth/reset-password', data),
    resendVerification: (data: { email: string }) => apiClient.post('/auth/resend-verification', data),
    getMe: () => apiClient.get('/auth/me'),
  },
  assignments: {
    create: (data: FormData) => apiClient.post('/assignments', data, { headers: { 'Content-Type': 'multipart/form-data' } }),
    list: () => apiClient.get('/assignments'),
    getById: (id: string) => apiClient.get(`/assignments/${id}`),
  },
  student: {
    verifyToken: (token: string) => apiClient.get(`/student/verify/${token}`),
    getQuestions: (token: string) => apiClient.get(`/student/${token}/questions`),
    autosave: (token: string, data: any) => apiClient.post(`/student/${token}/autosave`, data),
    submit: (token: string) => apiClient.post(`/student/${token}/submit`),
    getResults: (token: string) => apiClient.get(`/student/${token}/results`),
    submitDispute: (token: string, data: any) => apiClient.post(`/student/${token}/dispute`, data),
    getDisputeThread: (token: string, questionId: string) => apiClient.get(`/student/${token}/dispute/${questionId}`),
  },
  dashboard: {
    getSummary: () => apiClient.get('/dashboard/summary'),
    getStudents: (assignmentId: string) => apiClient.get(`/dashboard/assignments/${assignmentId}/students`),
    getStudentDetail: (assignmentId: string, studentId: string) => apiClient.get(`/dashboard/assignments/${assignmentId}/students/${studentId}`),
    getPatterns: (assignmentId: string) => apiClient.get(`/dashboard/assignments/${assignmentId}/patterns`),
    exportCSV: (assignmentId: string) => apiClient.get(`/dashboard/assignments/${assignmentId}/export`, { responseType: 'blob' }),
  }
};
