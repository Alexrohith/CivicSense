import axios from 'axios';

const api = axios.create({
    baseURL: '/api/v1',
    headers: {
        'Content-Type': 'application/json',
    },
});

export const submitComplaint = async (formData) => {
    return api.post('/complaints/', formData, {
        headers: {
            'Content-Type': 'multipart/form-data',
        },
    });
};

export const getAnalyticsSummary = async () => {
    return api.get('/analytics/summary');
}

export const getComplaintTrends = async (days = 7) => {
    return api.get(`/analytics/trends?days=${days}`);
}

export const getMapData = async () => {
    return api.get('/analytics/map-data');
}

export const getRecentActivity = async () => {
    return api.get('/analytics/recent');
}

export const login = async (username, password) => {
    const formData = new FormData();
    formData.append('username', username);
    formData.append('password', password);
    return api.post('/login/access-token', formData, {
        headers: {
            'Content-Type': 'multipart/form-data', // axios handles boundary
        },
    });
};

export default api;
