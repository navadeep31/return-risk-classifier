import {shell,setContent,loading,chart,fmtNum,fmtMoney,esc,errorBox} from './shared.js';
import {categoryRisk} from './api.js';
shell('categories','Category risk','Historical credit/return behaviour by product category. Categories are keyword-based and preliminary.');
setContent(loading('Loading category risk…'));
const cls=l=>l==='High'?'risk-high':l==='Moderate'?'risk-moderate':l==='Low'?'risk-low':'';
try{
 const {categories:c}=await categoryRisk();
 setContent(`<div class="notice warn">Categories are assigned by word-boundary and object-type rules on product descriptions from the supplied dataset and have not been manually verified. Fee/adjustment codes (POST, M, DOT, etc.) are excluded.</div>
 <div class="grid-equal"><article class="card"><div class="card-head"><div><h3 class="card-title">Credit/return share by category</h3><div class="card-desc">Recorded returned units ÷ (sold + returned); not a verified return probability</div></div></div><div class="chart-box"><canvas id="rate"></canvas></div></article>
 <article class="card"><div class="card-head"><div><h3 class="card-title">Estimated returned value</h3><div class="card-desc">Returned units × average price</div></div></div><div class="chart-box"><canvas id="val"></canvas></div></article></div>
 <article class="card"><div class="card-head"><div><h3 class="card-title">Category detail</h3></div></div><div class="table-wrap"><table><thead><tr><th>Category</th><th>Products</th><th>Units sold</th><th>Units returned</th><th>Credit/return share</th><th>High-risk products</th><th>Est. returned value</th><th>Risk</th></tr></thead><tbody>${c.map(x=>`<tr><td class="strong">${esc(x.Category)}</td><td>${fmtNum(x.Products)}</td><td>${fmtNum(x.UnitsSold)}</td><td>${fmtNum(x.UnitsReturned)}</td><td>${Number(x.ReturnRate).toFixed(2)}%</td><td>${fmtNum(x.HighRiskProducts)}</td><td>${fmtMoney(x.ReturnedValue)}</td><td><span class="risk-label ${cls(x.RiskLevel)}">${esc(x.RiskLevel)}</span></td></tr>`).join('')}</tbody></table></div></article>`);
 chart('rate','bar',{labels:c.map(x=>x.Category),datasets:[{label:'Credit/return share (%)',data:c.map(x=>x.ReturnRate),backgroundColor:'#a987c5',borderRadius:5}]},{indexAxis:'y',plugins:{legend:{display:false}}});
 chart('val','bar',{labels:c.map(x=>x.Category),datasets:[{label:'Returned value (£)',data:c.map(x=>x.ReturnedValue),backgroundColor:'#8d61b2',borderRadius:5}]},{indexAxis:'y',plugins:{legend:{display:false}}});
}catch(e){setContent(errorBox(e))}
