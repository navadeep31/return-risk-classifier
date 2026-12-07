
import {getApiBase,API} from './config.js';
export class ApiError extends Error{constructor(message,status=0,data=null){super(message);this.status=status;this.data=data}}
export async function request(path,{method='GET',body}={}){
 let response;try{response=await fetch(getApiBase()+path,{method,headers:{Accept:'application/json',...(body!==undefined?{'Content-Type':'application/json'}:{})},body:body===undefined?undefined:JSON.stringify(body)})}
 catch(e){throw new ApiError(`Cannot reach ${getApiBase()}. Start FastAPI and check CORS settings.`,0)}
 const raw=await response.text();let data=null;try{data=raw?JSON.parse(raw):null}catch{data=raw}
 if(!response.ok){const detail=data?.detail||data?.message||`Request failed (${response.status})`;throw new ApiError(typeof detail==='string'?detail:JSON.stringify(detail),response.status,data)}
 return data;
}
export const health=()=>request(API.health);
export const predict=payload=>request(API.predict,{method:'POST',body:payload});

export const searchProducts=(q,limit=12)=>request(`/products/search?q=${encodeURIComponent(q)}&limit=${limit}`);
export const productRisk=(params='')=>request('/products/risk'+params);
export const productDetail=code=>request('/products/'+encodeURIComponent(code));
export const categoryRisk=()=>request('/categories/risk');
export const revenueLoss=(limit=15)=>request('/revenue-loss?limit='+limit);
export const returnMetrics=()=>request('/model/return-metrics');
export const analyzeOrder=payload=>request('/order/analyze',{method:'POST',body:payload});
