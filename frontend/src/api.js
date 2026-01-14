import axios from 'axios';

// API Gateway is running on port 80 (default http)
const api = axios.create({
    baseURL: 'http://localhost',
    headers: {
        'Content-Type': 'application/json'
    }
});

export default api;
