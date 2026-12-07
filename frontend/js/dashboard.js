
import {shell,setContent,loading,chart,fmtNum,fmtMoney,esc,errorBox} from './shared.js';
shell('dashboard','Overview','A clear view of the supplied retail dataset and the order-risk model.');
setContent(loading('Loading project snapshot…'));
try{
 const d=await fetch('./data/project-summary.json').then(r=>{if(!r.ok)throw Error('Could not load project summary');return r.json()});
 setContent(`<div class="notice" style="margin-bottom:1px">Snapshot derived from <b>${esc(d.source_file)}</b> in your uploaded project. Dashboard metrics are local dataset aggregates; live predictions are served by FastAPI.</div>
 <div class="stats">
 <article class="card stat"><div class="stat-top">Raw dataset rows <span class="stat-icon">▤</span></div><div class="stat-value">${fmtNum(d.raw_rows)}</div><div class="stat-foot">Original Online Retail file</div></article>
 <article class="card stat"><div class="stat-top">Clean sales orders <span class="stat-icon">▧</span></div><div class="stat-value">${fmtNum(d.orders)}</div><div class="stat-foot">${fmtNum(d.clean_sales_rows)} cleaned sales line items</div></article>
 <article class="card stat"><div class="stat-top">Registered customers <span class="stat-icon">♙</span></div><div class="stat-value">${fmtNum(d.registered_customers)}</div><div class="stat-foot">After notebook preprocessing</div></article>
 <article class="card stat"><div class="stat-top">Sales revenue <span class="stat-icon">£</span></div><div class="stat-value">${fmtMoney(d.revenue)}</div><div class="stat-foot">Clean positive-quantity sales</div></article></div>
 <div class="grid-2"><article class="card"><div class="card-head"><div><h3 class="card-title">Monthly revenue</h3><div class="card-desc">Calculated from the cleaned sales data</div></div></div><div class="chart-box"><canvas id="revenueChart"></canvas></div></article>
 <article class="card"><div class="card-head"><div><h3 class="card-title">Risk class distribution</h3><div class="card-desc">Notebook-generated target classes used for training</div></div></div><div class="chart-box"><canvas id="riskChart"></canvas></div><div class="risk-legend">${d.risk_class_counts.map((x,i)=>`<div class="risk-row"><span class="risk-name"><span class="swatch" style="background:${['#64a88c','#d6a44f','#d87580'][i]}"></span>${x.label}</span><b>${fmtNum(x.count)}</b></div>`).join('')}</div></article></div>
 <div class="grid-equal"><article class="card"><div class="card-head"><div><h3 class="card-title">Top countries by revenue</h3><div class="card-desc">Top 8 markets in the supplied dataset</div></div></div><div class="chart-box small"><canvas id="countryChart"></canvas></div></article>
 <article class="card"><div class="card-head"><div><h3 class="card-title">Orders by hour</h3><div class="card-desc">Order creation hour aggregated from transactions</div></div></div><div class="chart-box small"><canvas id="hourChart"></canvas></div></article></div>
 <div class="card"><div class="card-head"><div><h3 class="card-title">Start a risk assessment</h3><div class="card-desc">Send an order profile to the live Random Forest API.</div></div><a class="btn" href="assessment.html">New assessment →</a></div><div class="notice warn">${esc(d.risk_target_note)}</div></div>`);
 chart('revenueChart','line',{labels:d.monthly_revenue.map(x=>x.period),datasets:[{label:'Revenue (£)',data:d.monthly_revenue.map(x=>x.revenue),borderColor:'#9064b4',backgroundColor:'#9064b41b',fill:true,tension:.35,pointRadius:2}]});
 chart('riskChart','doughnut',{labels:d.risk_class_counts.map(x=>x.label),datasets:[{data:d.risk_class_counts.map(x=>x.count),backgroundColor:['#64a88c','#d6a44f','#d87580'],borderWidth:0}]});
 chart('countryChart','bar',{labels:d.top_countries.map(x=>x.country),datasets:[{label:'Revenue (£)',data:d.top_countries.map(x=>x.revenue),backgroundColor:'#a987c5',borderRadius:5}]},{indexAxis:'y',plugins:{legend:{display:false}}});
 chart('hourChart','bar',{labels:d.orders_by_hour.map(x=>String(x.hour).padStart(2,'0')+':00'),datasets:[{label:'Orders',data:d.orders_by_hour.map(x=>x.orders),backgroundColor:'#8e65b4',borderRadius:4}]},{plugins:{legend:{display:false}}});
}catch(e){setContent(`<div class="notice error">${esc(e.message)}</div>`)}
