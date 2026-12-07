
export const DEFAULT_API_BASE='https://return-risk-classifier.onrender.com';
export const getApiBase=()=> (localStorage.getItem('ori_api_base')||DEFAULT_API_BASE).replace(/\/+$/,'');
export const API={health:'/health',home:'/',predict:'/predict'};
