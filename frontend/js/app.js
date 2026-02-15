const API="/api";
let charts={},scanData=[],allScanData=[];

document.addEventListener("DOMContentLoaded",function(){
  loadCategories();
  document.getElementById("search-input").addEventListener("input",filterResults);
});

async function loadCategories(){
  try{
    var r1=await fetch(API+"/themes");var themes=await r1.json();
    var r2=await fetch(API+"/sectors");var sectors=await r2.json();
    var tg=document.getElementById("theme-grid");
    themes.forEach(function(t){
      var d=document.createElement("div");d.className="cat-card theme-card";
      d.onclick=function(){scanCategory("theme",t.key,t.label)};
      d.innerHTML='<div class="cat-icon">'+t.icon+'</div><div class="cat-name">'+t.label+'</div><div class="cat-card-desc">'+t.desc+'</div><div class="cat-meta">'+t.count+' stocks</div>';
      tg.appendChild(d);
    });
    var sg=document.getElementById("sector-grid");
    sectors.forEach(function(s){
      var d=document.createElement("div");d.className="cat-card sector-card";
      d.onclick=function(){scanCategory("sector",s.key,s.label)};
      d.innerHTML='<div class="cat-icon">'+s.icon+'</div><div class="cat-name">'+s.label+'</div><div class="cat-meta">'+s.count+' stocks</div>';
      sg.appendChild(d);
    });
  }catch(e){console.error(e)}
}

function showView(name){
  document.querySelectorAll(".view").forEach(function(v){v.style.display="none"});
  var t=document.getElementById("view-"+name);if(t)t.style.display="block";
}

async function scanCategory(type,key,label){
  showView("ranking");
  document.getElementById("ranking-title").textContent=label+" \u30e9\u30f3\u30ad\u30f3\u30b0";
  showLoading(true,label+" \u3092MAGI\u5206\u6790\u4e2d...","\u5168\u9298\u67c4\u3092\u81ea\u52d5\u30b9\u30ad\u30e3\u30f3\u4e2d");
  try{
    var url=API+"/scan?limit=200&"+type+"="+encodeURIComponent(key);
    var r=await fetch(url);
    if(!r.ok)throw new Error("API error: "+r.status);
    allScanData=await r.json();scanData=allScanData.slice();
    renderRanking(scanData);
    document.getElementById("stock-count").textContent=scanData.length+"\u9298\u67c4\u5206\u6790\u6e08\u307f";
    document.getElementById("status-text").textContent=scanData.length+"\u9298\u67c4 \u5b8c\u4e86";
    document.getElementById("status-text").className="status-text";
  }catch(e){console.error(e);alert("\u30a8\u30e9\u30fc: "+e.message)}
  showLoading(false);
}

function filterResults(){
  var q=document.getElementById("search-input").value.trim().toLowerCase();
  if(!allScanData.length)return;
  if(!q){scanData=allScanData.slice();renderRanking(scanData);return}
  scanData=allScanData.filter(function(s){
    return s.code.toLowerCase().indexOf(q)!==-1||s.name.toLowerCase().indexOf(q)!==-1||(s.sector&&s.sector.toLowerCase().indexOf(q)!==-1);
  });
  renderRanking(scanData);
}

function renderRanking(stocks){
  var body=document.getElementById("ranking-body");
  if(!stocks.length){body.innerHTML='<tr><td colspan="13" class="empty-msg">\u8a72\u5f53\u9298\u67c4\u306a\u3057</td></tr>';return}
  var html="";
  stocks.forEach(function(s,i){
    var cls=s.change_pct>=0?"change-up":"change-down";
    var sign=s.change_pct>=0?"+":"";
    var sc=scoreClass(s.total_score);
    html+='<tr onclick="openDetail(\''+s.code+'\')">'
      +'<td class="rank-col">'+rankBadge(i+1)+'</td>'
      +'<td class="code-col">'+s.code+'</td>'
      +'<td class="name-col">'+s.name+'</td>'
      +'<td class="sector-col">'+s.sector+'</td>'
      +'<td class="price-col">'+fmtYen(s.price)+'</td>'
      +'<td class="change-col '+cls+'">'+sign+s.change_pct+'%</td>'
      +'<td class="score-col"><span class="score-badge '+sc+'">'+s.total_score+'</span></td>'
      +'<td class="ai-col"><span class="ai-chip '+s.m_vote+'">'+s.melchior+'</span></td>'
      +'<td class="ai-col"><span class="ai-chip '+s.b_vote+'">'+s.balthasar+'</span></td>'
      +'<td class="ai-col"><span class="ai-chip '+s.c_vote+'">'+s.caspar+'</span></td>'
      +'<td class="rsi-col">'+s.rsi+'</td>'
      +'<td class="vol-col">'+s.volume_ratio+'x</td>'
      +'<td class="detail-col">\u25B6</td></tr>';
  });
  body.innerHTML=html;
  document.getElementById("stock-count").textContent=stocks.length+"\u9298\u67c4\u8868\u793a\u4e2d";
}

function rankBadge(n){
  if(n<=3)return'<span style="color:var(--red);font-weight:700">\u2605 '+n+'</span>';
  if(n<=10)return'<span style="color:var(--orange);font-weight:600">'+n+'</span>';
  return n;
}
function scoreClass(s){if(s>=60)return"score-s";if(s>=40)return"score-a";if(s>=20)return"score-b";if(s>=0)return"score-c";return"score-d"}

async function openDetail(code){
  showView("detail");showLoading(true,code+" \u3092\u8a73\u7d30\u5206\u6790\u4e2d...","5AI + 4\u30bf\u30a4\u30e0\u30d5\u30ec\u30fc\u30e0\u53d6\u5f97\u4e2d");
  try{
    var results=await Promise.all([
      fetch(API+"/stock/"+code+"/magi").then(function(r){return r.json()}),
      fetch(API+"/stock/"+code+"/simple").then(function(r){return r.json()}).catch(function(){return null})
    ]);
    var magi=results[0],fin=results[1];
    document.getElementById("detail-name").textContent=magi.stock_name+" ("+magi.stock_code+")";
    document.getElementById("detail-price").textContent=fmtYen(magi.entry_point.entry_price);
    renderAICards(magi);renderJudgment(magi);renderSeele(magi.seele);
    if(fin)renderFinancials(fin);
    await loadAllCharts(code);
  }catch(e){console.error(e);alert(e.message)}
  showLoading(false);
}

async function loadAllCharts(code){
  Object.keys(charts).forEach(function(k){if(charts[k])charts[k].chart.remove();delete charts[k]});
  var cfgs=[{id:"chart-5m",period:"5d",interval:"5m"},{id:"chart-15m",period:"1mo",interval:"15m"},{id:"chart-1d",period:"1y",interval:"1d"},{id:"chart-1w",period:"5y",interval:"1wk"}];
  for(var i=0;i<cfgs.length;i++){
    try{var r=await fetch(API+"/stock/"+code+"/price?period="+cfgs[i].period+"&interval="+cfgs[i].interval);var d=await r.json();createChart(cfgs[i].id,d)}catch(e){console.error(cfgs[i].id,e)}
  }
}

function createChart(cid,data){
  var el=document.getElementById(cid);if(!el)return;el.innerHTML="";
  var ch=LightweightCharts.createChart(el,{width:el.clientWidth,height:el.clientHeight,layout:{background:{type:"solid",color:"#fff"},textColor:"#555d6e",fontFamily:"Inter, Noto Sans JP"},grid:{vertLines:{color:"#f0f2f5"},horzLines:{color:"#f0f2f5"}},crosshair:{mode:LightweightCharts.CrosshairMode.Normal},rightPriceScale:{borderColor:"#e0e3e8"},timeScale:{borderColor:"#e0e3e8",timeVisible:true,secondsVisible:false}});
  var candles=[],vols=[];
  for(var i=0;i<data.dates.length;i++){var t=Math.floor(new Date(data.dates[i]).getTime()/1000);candles.push({time:t,open:data.open[i],high:data.high[i],low:data.low[i],close:data.close[i]});vols.push({time:t,value:data.volume[i],color:data.close[i]>=(data.open[i]||data.close[i])?"rgba(211,47,47,0.22)":"rgba(21,101,192,0.22)"})}
  ch.addCandlestickSeries({upColor:"#d32f2f",downColor:"#1565c0",borderDownColor:"#1565c0",borderUpColor:"#d32f2f",wickDownColor:"#1565c0",wickUpColor:"#d32f2f"}).setData(candles);
  var vs=ch.addHistogramSeries({priceFormat:{type:"volume"},priceScaleId:"vol"});ch.priceScale("vol").applyOptions({scaleMargins:{top:0.82,bottom:0}});vs.setData(vols);
  addMA(ch,data,5,"#e6a700");addMA(ch,data,25,"#d32f2f");addMA(ch,data,75,"#1565c0");
  ch.timeScale().fitContent();charts[cid]={chart:ch};
  new ResizeObserver(function(){ch.applyOptions({width:el.clientWidth})}).observe(el);
}

function addMA(ch,data,p,color){var d=[];for(var i=0;i<data.dates.length;i++){if(i<p-1)continue;var sum=0;for(var j=0;j<p;j++)sum+=data.close[i-j];d.push({time:Math.floor(new Date(data.dates[i]).getTime()/1000),value:Math.round(sum/p*100)/100})}ch.addLineSeries({color:color,lineWidth:1,priceLineVisible:false,lastValueVisible:false}).setData(d)}

function renderAICards(magi){
  var el=document.getElementById("ai-cards"),html="";
  [{k:"melchior",c:"melchior",t:"MELCHIOR",s:"\u30d5\u30a1\u30f3\u30c0\u30e1\u30f3\u30bf\u30eb"},{k:"balthasar",c:"balthasar",t:"BALTHASAR",s:"\u30e2\u30e1\u30f3\u30bf\u30e0"},{k:"caspar",c:"caspar",t:"CASPAR",s:"\u30ea\u30b9\u30af\u7ba1\u7406"},{k:"magi4",c:"magi4",t:"MAGI-4",s:"\u7dcf\u5408"}].forEach(function(a){
    var ai=magi[a.k];if(!ai)return;
    var sc=a.k==="magi4"?(ai.overall_grade||"--"):((ai.score>=0?"+":"")+ai.score);
    var col=a.k==="caspar"?(ai.score>=60?"var(--red)":ai.score>=40?"var(--yellow)":"var(--green)"):a.k==="magi4"?gradeCol(ai.overall_grade):(ai.score>=0?"var(--green)":"var(--red)");
    html+='<div class="ai-card '+a.c+'"><div class="ai-card-title">'+a.t+'</div><div class="ai-card-sub">'+a.s+'</div><div class="ai-card-score" style="color:'+col+'">'+sc+'</div><span class="ai-chip '+(ai.vote||"conditional")+'">'+((ai.label||ai.vote)||"?")+'</span><ul class="ai-card-reasons">';
    (ai.reasons||[]).slice(0,5).forEach(function(r){html+="<li>"+r+"</li>"});
    html+='</ul><div class="source-tag">'+(ai.source||"")+'</div></div>';
  });el.innerHTML=html;
}

function renderJudgment(magi){
  var el=document.getElementById("judgment-section"),ep=magi.entry_point;
  var stars="\u2605".repeat(magi.priority_stars)+"\u2606".repeat(5-magi.priority_stars);
  el.innerHTML='<div class="judgment-title">MAGI\u7d71\u5408\u5224\u5b9a</div><div class="judgment-grid">'+ji("\u512a\u5148\u5ea6",magi.priority_rank+" "+stars,rankCol(magi.priority_rank))+ji("\u30a8\u30f3\u30c8\u30ea\u30fc",fmtYen(ep.entry_price),"")+ji("\u76ee\u6a19",fmtYen(ep.target_price),"var(--green)")+ji("\u640d\u5207\u308a",fmtYen(ep.stop_loss),"var(--red)")+ji("\u52dd\u7387",ep.win_rate+"%",ep.win_rate>=55?"var(--green)":"var(--yellow)")+ji("R:R","1:"+ep.risk_reward_ratio,"")+ji("\u671f\u5f85\u5024",ep.expected_value,ep.expected_value>0?"var(--green)":"var(--red)")+'</div>'+(magi.caution&&magi.caution!=="No significant warnings"?'<div class="judgment-caution">'+magi.caution+'</div>':"");
}
function ji(l,v,c){return'<div class="judgment-item"><div class="judgment-label">'+l+'</div><div class="judgment-val"'+(c?' style="color:'+c+'"':'')+'>'+ v+'</div></div>'}

function renderSeele(se){
  var el=document.getElementById("seele-section");
  var c=se.hype_score>=75?"var(--red)":se.hype_score>=50?"var(--orange)":se.hype_score>=25?"var(--yellow)":"var(--green)";
  el.innerHTML='<div class="seele-title">SEELE\u904e\u71b1: '+se.label+' ('+se.hype_score+'/100)</div><div class="hype-meter"><div class="hype-fill" style="width:'+se.hype_score+'%;background:'+c+'"></div></div><div class="seele-grid">'+si("\u51fa\u6765\u9ad8",se.volume_ratio+"x")+si("RSI",se.rsi_value)+si("X",se.x_attention+"x")+si("BBS",se.bbs_attention+"x")+'</div>'+(se.recommendation?'<div style="margin-top:6px;font-size:.78rem;color:var(--text-sub)">'+se.recommendation+'</div>':"");
}
function si(l,v){return'<div class="seele-item"><span class="seele-item-label">'+l+'</span><span class="seele-item-val">'+v+'</span></div>'}

function renderFinancials(data){
  var el=document.getElementById("fin-section");
  el.innerHTML='<h3 class="section-title">\u304b\u3093\u305f\u3093\u6c7a\u7b97</h3>'+fb("\u58f2\u4e0a\u9ad8",data.revenue,data.revenue_comment)+fb("\u55b6\u696d\u5229\u76ca",data.operating_income,data.income_comment)+fb("\u914d\u5f53\u91d1",data.dividends,data.dividend_comment)+'<div class="source-tag">\u51fa\u5178: '+(data.source||"Yahoo Finance")+'</div>';
}
function fb(title,rows,comment){
  if(!rows||!rows.length)return"";
  var h='<div class="fin-block"><h4>'+title+'</h4>';if(comment)h+='<div class="comment">'+comment+'</div>';
  h+='<table class="fin-tbl"><thead><tr><th>\u5e74\u5ea6</th><th>\u91d1\u984d</th><th>\u524d\u5e74\u6bd4</th></tr></thead><tbody>';
  rows.forEach(function(r){var cls=r.yoy_change>0?"change-up":r.yoy_change<0?"change-down":"";var yoy=r.yoy_change!=null?(r.yoy_change>0?"+":"")+r.yoy_change+"%":"-";h+="<tr><td>"+r.year+"</td><td>"+r.formatted+'</td><td class="'+cls+'">'+yoy+"</td></tr>"});
  return h+"</tbody></table></div>";
}

function setStatus(t,a){var el=document.getElementById("status-text");el.textContent=t;el.className="status-text"+(a?" active":"")}
function showLoading(show,msg,sub){document.getElementById("loading").style.display=show?"flex":"none";if(msg)document.getElementById("loading-msg").textContent=msg;var s=document.getElementById("loading-sub");if(s&&sub)s.textContent=sub}
function fmtYen(n){return n?"\u00a5"+Number(Math.round(n)).toLocaleString("ja-JP"):"--"}
function rankCol(r){return{S:"var(--red)",A:"var(--orange)",B:"var(--blue)",C:"var(--text-sub)",D:"var(--text-muted)"}[r]||""}
function gradeCol(g){return{A:"var(--green)",B:"var(--blue)",C:"var(--yellow)",D:"var(--orange)",E:"var(--red)"}[g]||""}
