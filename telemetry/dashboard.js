'use strict';
const $=id=>document.getElementById(id);
const feed='https://raw.githubusercontent.com/plamenrmihaylov-stack/Conquer-the-flag/ffc-telemetry/ffc-samples.json';
const isFFC=s=>/^(?:findmax_ffc\(|ffc_)/.test(s);
const node=name=>({name,n:0,own:0,kids:new Map()});
function aggregate(rows,only){
 const root=node('All selected samples'), self=new Map();
 for(const [path,n] of Object.entries(rows)){
  const names=path.split(';');
  if(only&&!names.some(isFFC))continue;
  let a=root; a.n+=n;
  for(const name of names){
   if(!a.kids.has(name))a.kids.set(name,node(name));
   a=a.kids.get(name);a.n+=n;
  }
  a.own+=n;self.set(a.name,(self.get(a.name)||0)+n);
 }
 return {root,rank:[...self].sort((a,b)=>b[1]-a[1])};
}
const pct=(n,d)=>d?(100*n/d).toFixed(2)+'%':'—';
const short=s=>s.replace(/\(.*/,'').replace('double double_conversion::StringToDoubleConverter::','').replace(/^std::vector<.* time_it_ns.*/,'time_it_ns');
function el(tag,text,cls=''){let e=document.createElement(tag);e.textContent=text;e.className=cls;return e}
function flame(root){
 const graph=$('graph');graph.replaceChildren();$('detail').textContent='Hover or focus a frame for inclusive and self samples.';
 function frame(a,x,d){
  if(!graph.children[d])graph.append(el('div','','level'));
  let b=el('button',short(a.name));b.title=a.name;
  Object.assign(b.style,{left:100*x/root.n+'%',width:100*a.n/root.n+'%',background:isFFC(a.name)?'#64d9c3':a.name==='[unknown]'?'#ced6de':['#ffb270','#ff9772','#ffd384'][d%3]});
  b.onfocus=b.onmouseenter=()=>$('detail').textContent=a.name+' · '+a.n+' inclusive ('+pct(a.n,root.n)+' of zoom) · '+a.own+' self';
  b.onclick=()=>flame(a);graph.children[d].append(b);
  for(const k of a.kids.values()){frame(k,x,d+1);x+=k.n}
 }
 if(root.n)frame(root,0,0);
}
let data,blob;
function render(){
 if(!data)return;
 const r=$('row').value,raw=data.rows[r],{root,rank}=aggregate(raw,$('scope').value==='ffc');
 const unknown=new Map(rank).get('[unknown]')||0;
 $('stamp').textContent='Captured '+new Date(data.utc).toLocaleString()+' (local time)';
 $('sha').textContent='Binary SHA-256 '+data.sha;
 $('metrics').textContent=root.n+' selected samples · '+unknown+' unresolved leaves ('+pct(unknown,root.n)+')';
 $('bars').replaceChildren();
 for(const [name,n] of [['Function','Samples'],...rank.filter(([s])=>s!=='[unknown]').slice(0,10)]){
  let line=el('div','','line'),label=el('span',short(name),'name'),bar=el('div','','bar');label.title=name;
  if(typeof n==='number'){let fill=el('i','');fill.style.width=pct(n,root.n);bar.append(fill)}
  line.append(label,bar,el('span',typeof n==='number'?pct(n,root.n):'Self %','num'),el('span',typeof n==='number'?n:'Count','num'));$('bars').append(line)
 }
 $('note').textContent=root.n<100?'Sparse capture. Small counts make rankings uncertain.':'Top named functions. Hover for the full symbol.';
 flame(root);$('reset').onclick=()=>flame(root);
 const hist=[...(data.history||[]),{utc:data.utc,[r]:[aggregate(raw,true).root.n,aggregate(raw,false).root.n]}];
 $('trend').replaceChildren();
 for(const t of hist){let [n,d]=t[r],b=el('i','');b.style.height=pct(n,d);b.title=t.utc+' · '+pct(n,d);$('trend').append(b)}
 const [n,d]=hist.at(-1)[r];$('range').textContent=hist.length+' capture(s) · oldest first · latest '+n+'/'+d+' samples ('+pct(n,d)+') · scale 0–100%';
}
let busy=false;
async function refresh(){
 if(busy)return;busy=true;
 try{
  for(const url of data?[feed]:['snapshot.json',feed]){
   try{
    const rsp=await fetch(url,{cache:'no-store',signal:AbortSignal.timeout(12000)});
    if(!rsp.ok)throw Error();
    const next=await rsp.json();
    if(!Number.isFinite(Date.parse(next.utc))||!['random','canada','mesh'].every(r=>Object.keys(next.rows[r]).length&&Object.values(next.rows[r]).every(n=>Number.isSafeInteger(n)&&n>0)))throw Error();
    if(!data||Date.parse(next.utc)>Date.parse(data.utc)){
     data=next;render();if(blob)URL.revokeObjectURL(blob);
     $('download').href=blob=URL.createObjectURL(new Blob([JSON.stringify(data)],{type:'application/json'}));
    }
    $('status').textContent=url===feed?'Feed checked '+new Date().toLocaleTimeString()+' · polls every 60s':'Saved snapshot';
   }catch{$('status').textContent=data?'Feed unavailable · saved snapshot':'No samples available'}
  }
 }finally{busy=false}
}
$('row').onchange=$('scope').onchange=render;$('refresh').onclick=refresh;
refresh();setInterval(()=>{if(!document.hidden)refresh()},60000);
