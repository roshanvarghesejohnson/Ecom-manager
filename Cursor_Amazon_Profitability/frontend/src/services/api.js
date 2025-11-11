import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Dashboard
export const getDashboardStats = (days = 30) => {
  return api.get(`/dashboard/stats?days=${days}`);
};

// Reports
export const uploadReport = (file, reportType = 'amazon_orders') => {
  const formData = new FormData();
  formData.append('file', file);
  
  return api.post(`/upload/report?report_type=${reportType}`, formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
};

export const getReports = () => {
  return api.get('/reports');
};

// Orders
export const getOrders = (params = {}) => {
  return api.get('/orders', { params });
};

export const getOrder = (orderId) => {
  return api.get(`/orders/${orderId}`);
};

// SKUs
export const getSKUs = (params = {}) => {
  return api.get('/skus', { params });
};

export const getSKU = (skuCode) => {
  return api.get(`/skus/${skuCode}`);
};

export const getSKUProfitability = (skuCode, params = {}) => {
  return api.get(`/skus/${skuCode}/profitability`, { params });
};

export const updateSKUCosts = (skuCode, productCost, shippingCost = 0) => {
  return api.put(`/skus/${skuCode}/costs`, {
    product_cost: productCost,
    shipping_cost: shippingCost
  });
};

export const getCurrency = () => {
  return api.get('/currency');
};

export default api;

