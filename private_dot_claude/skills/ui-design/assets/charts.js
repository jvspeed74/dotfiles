// Chart helpers for SVG charts drawn at the element's clientWidth. Paste inside the page's last <script>, in a { } block.
// Reference use: studies/indianapolis-lmp2-setup-comp/build_page.py (tyre, did, forest, vmax, brk).
const NS="http://www.w3.org/2000/svg";
const css=n=>getComputedStyle(document.documentElement).getPropertyValue(n).trim();
const el=(t,a,p)=>{const e=document.createElementNS(NS,t);for(const k in a)e.setAttribute(k,a[k]);p.appendChild(e);return e};
const txt=(p,x,y,s,a)=>{const t=el("text",Object.assign({x,y},a||{}),p);t.textContent=s;return t};
const fmt=(v,d)=>(d==null?String(v):v.toFixed(d)).replace("-","−");
const sfmt=(v,d)=>(v>0?"+":"")+fmt(v,d);
// Plot frame: gridlines, 15 px ticks, axis titles. m = margins {l,r,t,b} of the plot area.
function frame(svg,W,H,m,x0,x1,y0,y1,xs,ys,xl,yl,xd,yd){
  const x=v=>m.l+(v-x0)/(x1-x0)*(W-m.l-m.r),y=v=>m.t+(y1-v)/(y1-y0)*(H-m.t-m.b);
  ys.forEach(v=>{el("line",{x1:m.l,x2:W-m.r,y1:y(v),y2:y(v),stroke:css("--grid")},svg);txt(svg,m.l-8,y(v)+5,fmt(v,yd),{"text-anchor":"end"})});
  xs.forEach(v=>txt(svg,x(v),H-m.b+22,fmt(v,xd),{"text-anchor":"middle"}));
  txt(svg,m.l+(W-m.l-m.r)/2,H-4,xl,{"text-anchor":"middle",class:"axt"});
  const yc=m.t+(H-m.t-m.b)/2;txt(svg,14,yc,yl,{"text-anchor":"middle",class:"axt",transform:`rotate(-90 14 ${yc})`});
  return [x,y];
}
function size(id,r,lo,hi){const svg=document.getElementById(id),W=svg.clientWidth,H=Math.max(lo,Math.min(hi,W*r));
  svg.setAttribute("viewBox",`0 0 ${W} ${H}`);svg.setAttribute("height",H);svg.replaceChildren();return [svg,W,H]}
// Direct labels in the right gutter: a swatch in the series style, the name in ink. Pushed apart to avoid overlap.
function gutter(svg,X,items){
  items.sort((a,b)=>a.y-b.y);for(let i=1;i<items.length;i++)items[i].y=Math.max(items[i].y,items[i-1].y+19);
  items.forEach(it=>{el("line",{x1:X,x2:X+16,y1:it.y,y2:it.y,stroke:it.c,"stroke-width":2.5,"stroke-linecap":"round","stroke-dasharray":it.dash||""},svg);
    txt(svg,X+22,it.y+5,it.s,{class:"lab"})});
}
function mark(svg,shape,X,Y,c,hollow){
  const a=hollow?{fill:"none",stroke:c,"stroke-width":2}:{fill:c,stroke:css("--page"),"stroke-width":1.5};
  if(shape==="square")return el("rect",Object.assign({x:X-5,y:Y-5,width:10,height:10},a),svg);
  if(shape==="diamond")return el("path",Object.assign({d:`M${X} ${Y-6.5}l6.5 6.5l-6.5 6.5l-6.5 -6.5z`},a),svg);
  return el("circle",Object.assign({cx:X,cy:Y,r:5},a),svg);
}
