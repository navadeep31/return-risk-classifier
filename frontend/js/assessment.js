
import {shell,setContent,toast,esc,fmtMoney,saveHistory} from './shared.js';
import {predict} from './api.js';
shell('assessment','Risk assessment','Evaluate a single order using the deployed Random Forest classifier.');
setContent(`<div class="grid-2"><article class="card"><div class="card-head"><div><h3 class="card-title">Order details</h3><div class="card-desc">Complete the five fields required by the FastAPI request model.</div></div><span class="stat-icon">✣</span></div>
 <form id="riskForm"><div class="form-grid">
 <div class="field"><label for="total_amount">Total order amount (£)</label><input id="total_amount" name="total_amount" type="number" min="0.01" step="0.01" placeholder="e.g. 150.00" required></div>
 <div class="field"><label for="total_items">Total items</label><input id="total_items" name="total_items" type="number" min="1" step="1" placeholder="e.g. 3" required></div>
 <div class="field"><label for="is_guest">Checkout type</label><select id="is_guest" name="is_guest"><option value="0">Registered customer</option><option value="1">Guest checkout</option></select></div>
 <div class="field"><label for="is_international">Shipping destination</label><select id="is_international" name="is_international"><option value="0">United Kingdom (domestic)</option><option value="1">International</option></select></div>
 <div class="field"><label for="order_hour">Order hour (0–23)</label><input id="order_hour" name="order_hour" type="number" min="0" max="23" step="1" value="14" required></div>
 </div><p class="hint">Average price is calculated automatically by the backend as total amount ÷ total items. You do not need to enter it.</p><div class="form-actions"><button type="reset" class="btn outline">Reset</button><button type="submit" class="btn" id="submitBtn">Analyse order →</button></div></form>
 <div id="formError"></div></article>
 <aside class="card"><h3 class="card-title">What the model evaluates</h3><p class="card-desc">These are the model input features, including the derived average price.</p><div style="display:grid;gap:12px;margin-top:19px"><div class="detail"><small>01 · Total amount</small><strong>Overall order value in GBP</strong></div><div class="detail"><small>02 · Total items</small><strong>Number of units in the order</strong></div><div class="detail"><small>03 · Average price</small><strong>Calculated automatically by FastAPI</strong></div><div class="detail"><small>04 · Checkout type</small><strong>Guest or registered checkout</strong></div><div class="detail"><small>05 · Destination</small><strong>Domestic or international order</strong></div><div class="detail"><small>06 · Order hour</small><strong>Purchase time, from 0 to 23</strong></div></div></aside></div>
 <article class="card"><div class="card-head"><div><h3 class="card-title">Prediction result</h3><div class="card-desc">The result appears here after the API responds.</div></div></div><div id="resultPlaceholder" class="empty"><b>No prediction yet</b>Submit an order profile to see its risk classification.</div><div id="result" class="result"></div></article>`);
 document.querySelector('#riskForm').addEventListener('submit',async e=>{
  e.preventDefault();const f=new FormData(e.currentTarget);
  const payload={total_amount:Number(f.get('total_amount')),total_items:Number(f.get('total_items')),is_guest:Number(f.get('is_guest')),is_international:Number(f.get('is_international')),order_hour:Number(f.get('order_hour'))};
  const err=document.querySelector('#formError');err.innerHTML='';
  if(!(payload.total_amount>0)||!Number.isInteger(payload.total_items)||payload.total_items<1||!Number.isInteger(payload.order_hour)||payload.order_hour<0||payload.order_hour>23){err.innerHTML='<div class="notice error">Enter a positive amount, at least one whole item, and an order hour from 0 to 23.</div>';return}
  const btn=document.querySelector('#submitBtn');btn.disabled=true;btn.innerHTML='<span class="spinner"></span>Analysing…';
  try{
   const r=await predict(payload);
   const code=Number(r.risk_code),cls=code===0?'risk-low':code===1?'risk-moderate':code===2?'risk-high':'';
   const result=document.querySelector('#result');document.querySelector('#resultPlaceholder').style.display='none';
   result.className='result show';
   result.innerHTML=`<span class="risk-label ${cls}">${esc(r.risk_level)}</span><h2 class="result-title">${esc(r.risk_level)}</h2><p class="result-action">${esc(r.recommended_action)}</p><div class="two-col" style="margin-top:14px"><div class="detail"><small>Predicted risk code</small><strong>${esc(r.risk_code)}</strong></div><div class="detail"><small>Computed average price</small><strong>${fmtMoney(r.computed_average_price)}</strong></div></div>`;
   saveHistory({id:Date.now(),created_at:new Date().toISOString(),input:payload,result:r});toast('Prediction received from FastAPI');
  }catch(e){err.innerHTML=`<div class="notice error">${esc(e.message)}</div>`}
  finally{btn.disabled=false;btn.textContent='Analyse order →'}
 });
