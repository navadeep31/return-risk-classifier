import {shell,setContent,toast,esc,fmtNum,fmtMoney,loading,errorBox} from './shared.js';
import {searchProducts,productRisk,productDetail,analyzeOrder} from './api.js';
shell('products','Product risk','Historical credit/return risk per product, with reasons, plus a catalogue-based order builder.');
const cls=l=>l==='High'?'risk-high':l==='Moderate'?'risk-moderate':l==='Low'?'risk-low':'';
const badge=l=>`<span class="risk-label ${cls(l)}">${esc(l)}</span>`;
const cart=new Map();
setContent(`<div class="notice">Historical credit/return share = recorded returned units ÷ (sold + returned units), using the existing product summary. Credits may include cancellations; this is not a physical-return probability. Bands: Low 0–5%, Moderate above 5–15%, High above 15%. Products with fewer than 20 units sold show <b>Insufficient Data</b>. Thresholds are proposed starting points and are not yet validated.</div>
<div id="stats">${loading('Loading product risk…')}</div>
<div class="grid-2"><article class="card"><div class="card-head"><div><h3 class="card-title">Build an order from the catalogue</h3><div class="card-desc">Search by name or StockCode, add products, set quantities. Price, category and risk load automatically.</div></div><span class="stat-icon">▦</span></div>
<div class="api-url"><div class="field"><label for="q">Search products</label><input id="q" placeholder="e.g. heart, 84077, lantern" autocomplete="off"></div></div>
<div id="hits" class="table-wrap"></div></article>
<article class="card"><div class="card-head"><div><h3 class="card-title">Order lines</h3><div class="card-desc">Checkout context for the order-level model</div></div></div>
<div class="form-grid"><div class="field"><label for="g">Checkout type</label><select id="g"><option value="0">Registered customer</option><option value="1">Guest checkout</option></select></div><div class="field"><label for="i">Shipping destination</label><select id="i"><option value="0">United Kingdom (domestic)</option><option value="1">International</option></select></div><div class="field"><label for="h">Order hour (0–23)</label><input id="h" type="number" min="0" max="23" value="14"></div></div>
<div id="cart" class="table-wrap" style="margin-top:14px"></div><div class="form-actions"><button class="btn outline" id="clr">Clear</button><button class="btn" id="go">Analyse order →</button></div><div id="oerr"></div></article></div>
<div id="oresult"></div>
<article class="card"><div class="card-head"><div><h3 class="card-title">Product risk table</h3><div class="card-desc">Sorted by estimated returned value</div></div><div class="api-url"><div class="field"><select id="lvl"><option value="">All risk levels</option><option>High</option><option>Moderate</option><option>Low</option><option>Insufficient Data</option></select></div></div></div><div id="tbl"></div><div id="detail"></div></article>`);
async function loadTable(){
 const lv=document.querySelector('#lvl').value;
 try{const d=await productRisk('?limit=50'+(lv?'&level='+encodeURIComponent(lv):''));const s=d.summary.levels;
  document.querySelector('#stats').innerHTML=`<div class="stats">${[['High','High risk products'],['Moderate','Moderate risk products'],['Low','Low risk products'],['Insufficient Data','Insufficient data']].map(([k,t])=>`<article class="card stat"><div class="stat-top">${t}</div><div class="stat-value">${fmtNum(s[k]||0)}</div><div class="stat-foot">of ${fmtNum(d.summary.merchandise_products)} merchandise products</div></article>`).join('')}</div>`;
  document.querySelector('#tbl').innerHTML=`<div class="table-wrap"><table><thead><tr><th>Product</th><th>Category</th><th>Sold</th><th>Returned</th><th>Credit/return share</th><th>Est. returned value</th><th>Risk</th><th></th></tr></thead><tbody>${d.products.map(p=>`<tr><td class="strong">${esc(p.ProductName)}<br><span class="muted">${esc(p.StockCode)}</span></td><td>${esc(p.Category)}</td><td>${fmtNum(p.TotalSold)}</td><td>${fmtNum(p.TotalReturned)}</td><td>${Number(p.ReturnRate).toFixed(1)}%</td><td>${fmtMoney(p.ReturnedValue)}</td><td>${badge(p.RiskLevel)}</td><td><button class="btn light" data-why="${esc(p.StockCode)}">Why?</button></td></tr>`).join('')}</tbody></table></div>`;
 }catch(e){document.querySelector('#stats').innerHTML=errorBox(e)}
}
document.querySelector('#lvl').onchange=loadTable;
document.addEventListener('click',async e=>{
 const w=e.target.closest('[data-why]');
 if(w){try{const p=await productDetail(w.dataset.why);document.querySelector('#detail').innerHTML=`<div class="result show"><span class="risk-label ${cls(p.RiskLevel)}">${esc(p.RiskLevel)}</span><h2 class="result-title">${esc(p.ProductName)}</h2><p class="result-action">${esc(p.Explanation)}</p><div class="two-col" style="margin-top:14px"><div class="detail"><small>Retrospective model score (out-of-fold)</small><strong>${p.ReturnLikelihood==null?'Not available':Number(p.ReturnLikelihood).toFixed(3)+' / 1 (Jul–Dec 2011; not a live probability)'}</strong></div><div class="detail"><small>Category credit/return share</small><strong>${p.CategoryReturnRate==null?'—':Number(p.CategoryReturnRate).toFixed(1)+'%'}</strong></div><div class="detail"><small>Category assignment</small><strong>${esc(p.CategoryReview)}</strong></div></div></div>`}catch(err){toast(err.message)}}
 const a=e.target.closest('[data-add]');
 if(a){const c=a.dataset.add;if(!cart.has(c))cart.set(c,{...JSON.parse(a.dataset.p),qty:1});else cart.get(c).qty++;drawCart()}
 const r=e.target.closest('[data-rm]');if(r){cart.delete(r.dataset.rm);drawCart()}
});
function drawCart(){const el=document.querySelector('#cart');
 el.innerHTML=cart.size?`<table><thead><tr><th>Product</th><th>Price</th><th>Qty</th><th></th></tr></thead><tbody>${[...cart.entries()].map(([c,p])=>`<tr><td class="strong">${esc(p.ProductName)}<br><span class="muted">${esc(c)}</span></td><td>${fmtMoney(p.AveragePrice)}</td><td><input type="number" min="1" value="${p.qty}" data-qty="${esc(c)}" style="width:70px;border:1px solid #e9e2ed;border-radius:9px;padding:7px"></td><td><button class="btn danger" data-rm="${esc(c)}">Remove</button></td></tr>`).join('')}</tbody></table>`:'<div class="empty"><b>No products added</b>Search the catalogue and add products.</div>';
 el.querySelectorAll('[data-qty]').forEach(i=>i.oninput=()=>{cart.get(i.dataset.qty).qty=Math.max(1,parseInt(i.value)||1)})}
drawCart();
let t;document.querySelector('#q').oninput=ev=>{clearTimeout(t);const q=ev.target.value.trim();const el=document.querySelector('#hits');if(!q){el.innerHTML='';return}
 t=setTimeout(async()=>{try{const d=await searchProducts(q);el.innerHTML=d.results.length?`<table><thead><tr><th>Product</th><th>Price</th><th>Risk</th><th></th></tr></thead><tbody>${d.results.map(p=>`<tr><td class="strong">${esc(p.ProductName)}<br><span class="muted">${esc(p.StockCode)} · ${esc(p.Category)}</span></td><td>${fmtMoney(p.AveragePrice)}</td><td>${badge(p.RiskLevel)}</td><td><button class="btn light" data-add="${esc(p.StockCode)}" data-p='${esc(JSON.stringify({ProductName:p.ProductName,AveragePrice:p.AveragePrice}))}'>Add</button></td></tr>`).join('')}</tbody></table>`:'<div class="empty">No matching products</div>'}catch(err){el.innerHTML=errorBox(err)}},250)};
document.querySelector('#clr').onclick=()=>{cart.clear();drawCart();document.querySelector('#oresult').innerHTML=''};
document.querySelector('#go').onclick=async()=>{const err=document.querySelector('#oerr');err.innerHTML='';
 if(!cart.size){err.innerHTML='<div class="notice error">Add at least one product first.</div>';return}
 const h=Number(document.querySelector('#h').value);if(!Number.isInteger(h)||h<0||h>23){err.innerHTML='<div class="notice error">Order hour must be 0–23.</div>';return}
 const btn=document.querySelector('#go');btn.disabled=true;
 try{const r=await analyzeOrder({items:[...cart.entries()].map(([c,p])=>({stock_code:c,quantity:p.qty})),is_guest:Number(document.querySelector('#g').value),is_international:Number(document.querySelector('#i').value),order_hour:h});
  const o=r.order_risk;
  document.querySelector('#oresult').innerHTML=`<article class="card"><div class="card-head"><div><h3 class="card-title">Order analysis</h3><div class="card-desc">Order-level Random Forest result and per-product history</div></div></div>
  ${r.warnings.length?`<div class="notice warn" style="margin-bottom:12px">${r.overall_note?'<b>'+esc(r.overall_note)+'</b><br>':''}${r.warnings.map(esc).join('<br>')}</div>`:''}
  <div class="two-col"><div class="detail"><small>Order-level risk (Random Forest)</small><strong><span class="risk-label ${cls(o.risk_level.split(' ')[0])}">${esc(o.risk_level)}</span> ${esc(o.recommended_action)}</strong></div><div class="detail"><small>Value-weighted product risk</small><strong>${r.product_risk_level?badge(r.product_risk_level):'Insufficient data'} · historical exposure proxy ${fmtMoney(r.expected_return_exposure)} · ${r.rated_value_coverage}% of order value rated</strong></div></div>
  <div class="table-wrap" style="margin-top:14px"><table><thead><tr><th>Product</th><th>Qty</th><th>Line value</th><th>Credit/return share</th><th>Risk</th><th>Why</th></tr></thead><tbody>${r.lines.map(l=>`<tr><td class="strong">${esc(l.ProductName)}<br><span class="muted">${esc(l.StockCode)}</span></td><td>${l.quantity}</td><td>${fmtMoney(l.line_value)}</td><td>${Number(l.ReturnRate).toFixed(1)}%</td><td>${badge(l.RiskLevel)}</td><td>${esc(l.Explanation)}</td></tr>`).join('')}</tbody></table></div></article>`;
 }catch(e){err.innerHTML=`<div class="notice error">${esc(e.message)}</div>`}finally{btn.disabled=false}};
loadTable();
