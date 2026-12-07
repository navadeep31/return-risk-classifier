
import {health} from './api.js';
const links=[['index.html','⌂','Overview','dashboard'],['assessment.html','✣','Risk assessment','assessment'],['products.html','▦','Product risk','products'],['categories.html','◫','Category risk','categories'],['revenue.html','£','Returned value','revenue'],['history.html','◷','Prediction history','history'],['dataset.html','▤','Dataset insights','dataset'],['model.html','◈','Model insights','model'],['settings.html','⚙','API settings','settings']];
export function shell(page,title,subtitle){
 document.querySelector('#app').innerHTML=`<div class="shell"><aside class="sidebar" id="sidebar"><div class="brand"><div class="brand-icon">R</div><div class="brand-name">risk<span style="color:#9a72b9">.</span>intel<small class="brand-sub">Order intelligence platform</small></div></div><div class="nav-caption">WORKSPACE</div><nav class="nav">${links.map(([href,ico,label,key])=>`<a href="${href}" class="${page===key?'active':''}"><span class="nav-ico">${ico}</span>${label}</a>`).join('')}</nav><div class="side-foot">ORDER RISK CLASSIFIER<br>Random Forest · v1.0<br><br>Powered by FastAPI</div></aside><div class="mobile-overlay" id="overlay"></div><main class="main"><header class="topbar"><div class="topbar-left"><button class="menu-btn" id="menuBtn">☰</button><div><div class="crumb">Workspace / ${title}</div><h1 class="heading">${title}</h1><p class="subheading">${subtitle}</p></div></div><div class="top-right"><div class="health-pill"><span class="health-dot" id="healthDot"></span><span id="healthText">Checking API…</span></div><div class="avatar">RI</div></div></header><section class="content" id="content"></section></main></div>`;
 document.querySelector('#menuBtn').onclick=()=>{document.querySelector('#sidebar').classList.toggle('open');document.querySelector('#overlay').classList.toggle('show')};
 document.querySelector('#overlay').onclick=()=>{document.querySelector('#sidebar').classList.remove('open');document.querySelector('#overlay').classList.remove('show')};
 checkHealth();
}
export function checkHealth(){health().then(d=>{const dot=document.querySelector('#healthDot'),txt=document.querySelector('#healthText');if(dot)dot.classList.add('ok');if(txt)txt.textContent='API connected'}).catch(()=>{const txt=document.querySelector('#healthText');if(txt)txt.textContent='API offline'})}
export const setContent=html=>document.querySelector('#content').innerHTML=html;
export const loading=msg=>`<div class="card loading"><span class="spinner"></span>${msg}</div>`;
export const errorBox=e=>`<div class="notice error"><b>API request failed</b><br>${esc(e.message||e)}<br><span class="muted">Check that FastAPI is running and the frontend origin is allowed by CORS.</span></div>`;
export const esc=v=>String(v??'—').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
export const fmtNum=v=>new Intl.NumberFormat('en-GB').format(Number(v)||0);
export const fmtMoney=v=>new Intl.NumberFormat('en-GB',{style:'currency',currency:'GBP'}).format(Number(v)||0);
export function toast(msg){const e=document.createElement('div');e.className='toast';e.textContent=msg;document.body.append(e);setTimeout(()=>e.remove(),3000)}
export function chart(id,type,data,extra={}){const el=document.getElementById(id);if(!el||!window.Chart)return;Chart.getChart(el)?.destroy();return new Chart(el,{type,data,options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{position:'bottom',labels:{usePointStyle:true,boxWidth:7,font:{family:'Galindo',size:10}}}},scales:type==='doughnut'?{}:{x:{grid:{display:false},ticks:{font:{family:'Galindo',size:9}}},y:{grid:{color:'#f1ebf4'},ticks:{font:{family:'Galindo',size:9}}}},...extra}})}
export const getHistory=()=>{try{return JSON.parse(localStorage.getItem('ori_prediction_history')||'[]')}catch{return []}};
export const saveHistory=item=>{const h=getHistory();h.unshift(item);localStorage.setItem('ori_prediction_history',JSON.stringify(h.slice(0,100)))};
