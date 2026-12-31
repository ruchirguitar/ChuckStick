/* The blueprint drawing, shared by the planner and the guide page. Needs solver.js. */
HS.fmt=(v,d=0)=>(v==null||!isFinite(v))?'–':Number(v).toLocaleString('en-IN',{minimumFractionDigits:d,maximumFractionDigits:d});
HS.half=v=>Math.round(v*2)/2;
HS.blueprint=function(p,r){
  const fmt=HS.fmt,half=HS.half;
  if(!r||r.noCoil)return '<text x="550" y="280" text-anchor="middle">Adjust the inputs to get a build.</text>';
  const X0=70,X1=1050,Y=278;const total=p.b0+p.Ls+p.lf+Math.max(r.Lw,r.LwMax);const s=(X1-X0)/total;const x=z=>X0+(p.b0+z)*s;
  const hP=22,hC=32,hW=4;let o='';
  // grid
  for(let gx=0;gx<=1100;gx+=50)o+=`<path class="grid" d="M${gx},0 V600"/>`;for(let gy=0;gy<=673;gy+=50)o+=`<path class="grid" d="M0,${gy} H1100"/>`;
  o+=`<defs><marker id="ba" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path class="fa" d="M0,1 L10,5 L0,9 z"/></marker></defs>`;
  const dim=(xa,xb,y,t,e1,e2)=>{o+=`<path class="ex" d="M${xa},${e1} V${y+4} M${xb},${e2} V${y+4}"/><path class="dm" d="M${xa},${y} H${xb}" marker-start="url(#ba)" marker-end="url(#ba)"/>`;if(t){const fits=xb-xa>t.length*7.3||t.length<5;o+=fits?`<text class="t-a" x="${(xa+xb)/2}" y="${y-5}" text-anchor="middle">${t}</text>`:`<text class="t-a" x="${xb+7}" y="${y+4}">${t}</text>`;}};
  const calls=[];const call=(px,py,tx,ty,lines)=>calls.push({px,py,tx,ty,lines});
  // Straight leaders: a label sits above every leader that would otherwise run through its text
  const flushCalls=()=>{calls.sort((a,b)=>b.px-a.px);calls.forEach((c,i)=>{const w=Math.max(...c.lines.map(l=>l.length))*7.2+10;c.flip=c.px+w>1092;
      const x0=c.flip?c.px-w:c.px,x1=c.flip?c.px:c.px+w;c.lv=0;for(let k=0;k<i;k++){const q=calls[k];if(q.px>=x0-4&&q.px<=x1+4)c.lv=Math.max(c.lv,q.lv+1);}
      const ty=Y-44-c.lv*33,ax=c.flip?'end':'start',tx=c.px+(c.flip?-5:5);
      o+=`<path class="lt" d="M${c.px},${c.py} V${ty-24}"/>`;c.lines.forEach((l,j)=>{o+=`<text ${j?'class="t-s"':''} x="${tx}" y="${ty-(c.lines.length-1-j)*14}" text-anchor="${ax}">${l}</text>`;});});};
  // mount
  if(p.b0>0)o+=`<rect class="fh ln" x="${X0}" y="${Y-5}" width="${p.b0*s}" height="10"/>`;
  // stud
  o+=`<rect class="ln" x="${x(0)-18}" y="${Y-6}" width="18" height="12"/>`;for(let k=0;k<5;k++)o+=`<path class="lt" d="M${x(0)-16+k*3.5},${Y-6} l2,12"/>`;
  // pipe
  o+=`<rect class="fh ln" x="${x(0)}" y="${Y-hP/2}" width="${p.Ls*s}" height="${hP}"/>`;
  o+=`<path class="ls" d="M${x(0)},${Y-5} H${x(p.Ls)} M${x(0)},${Y+5} H${x(p.Ls)}"/>`;
  // sleeve
  o+=`<rect class="ln" x="${x(0)}" y="${Y-hP/2-4}" width="${p.sleeve*s}" height="${hP+8}" style="stroke:var(--bp-cu)"/>`;
  // spirals
  const spiral=(za,zb)=>{const L=zb-za;if(L<=0)return;const n=Math.max(1,Math.round(L/p.lead));const step=L/n;for(let k=0;k<n;k++){const xa=x(za+k*step);o+=`<path class="cu" d="M${xa},${Y+hP/2} L${xa+Math.min(step*s,10)},${Y-hP/2}"/>`;}};
  spiral(p.sleeve,r.cb);spiral(r.ct,p.Ls-3);
  // coil
  o+=`<rect class="fcu" x="${x(r.cb)}" y="${Y-hC/2}" width="${Math.max(2,r.lcStart*s)}" height="${hC}" opacity=".9"/>`;
  const nl=Math.min(60,Math.round(r.lcStart*s/2.2));for(let k=1;k<nl;k++){const xx=x(r.cb)+k*(r.lcStart*s/nl);o+=`<path d="M${xx},${Y-hC/2} V${Y+hC/2}" style="stroke:var(--bp);stroke-width:.6"/>`;}
  // heat shrink over the whole pipe
  const x9=x(p.Ls)+5;o+=`<path class="hs" d="M${x(0)},${Y-19} H${x9} M${x(0)},${Y+19} H${x9} M${x(0)},${Y-19} V${Y+19} M${x9},${Y-19} V${Y+19}"/><path class="hs" d="M800,26 H830"/><text class="t-s" x="838" y="30">${r.hs} mm black heat shrink, whole pipe</text>`;
  // ferrule + lug
  o+=`<rect class="ln" x="${x(p.Ls)}" y="${Y-hP/2-5}" width="2" height="${hP+10}" style="stroke:var(--bp-cu)"/>`;
  o+=`<polygon class="ln fh" points="${x(p.Ls)+2},${Y-12} ${x(p.Ls+p.lf*0.45)},${Y-12} ${x(p.Ls+p.lf)},${Y-5} ${x(p.Ls+p.lf)},${Y+5} ${x(p.Ls+p.lf*0.45)},${Y+12} ${x(p.Ls)+2},${Y+12}"/>`;
  // whip
  o+=`<rect class="ln" x="${x(p.Ls+p.lf)}" y="${Y-hW/2}" width="${r.Lw*s}" height="${hW}"/>`;
  const zIn=p.Ls-r.insertNom;o+=`<path d="M${x(zIn)},${Y} H${x(p.Ls)}" style="stroke:var(--bp-line);stroke-width:3;stroke-dasharray:7 3"/>`;
  // tuning ranges
  o+=`<rect x="${x(p.Ls+p.lf+r.LwMin)}" y="${Y-12}" width="${(r.LwMax-r.LwMin)*s}" height="24" class="fa" opacity=".18"/>`;
  o+=`<rect x="${x(p.Ls-r.channel)}" y="${Y-hP/2-14}" width="${r.channel*s}" height="5" class="fa" opacity=".55"/>`;
  // callouts (above)
  call(x(0)-9,Y-6,x(0)-30,Y-82,['3/8"-24 thread','drill chuck adapter']);
  call(x(p.sleeve/2),Y-hP/2-4,x(p.sleeve/2)+20,Y-48,['Copper sleeve',`${p.sleeve} mm`]);
  call(x((p.sleeve+r.cb)/2),Y-hP/2,x((p.sleeve+r.cb)/2)-30,Y-88,['Spiral below the coil',`${half(r.nLow)} turns over ${fmt(r.lowLen)} mm`]);
  call(x((r.cb+r.ct)/2),Y-hC/2,x((r.cb+r.ct)/2)-20,Y-48,[`Coil: ${fmt(r.nStart)} turns`,`${r.awg} AWG close-wound, ${fmt(r.lcStart)} mm`]);
  call(x((r.ct+p.Ls)/2),Y-hP/2,x((r.ct+p.Ls)/2)-10,Y-92,['Spiral above the coil',`${half(r.nUp)} turns over ${fmt(r.upLen)} mm`]);
  call(x(p.Ls-r.channel/2),Y-hP/2-14,x(p.Ls-r.channel/2)+40,Y-56,['Whip channel',`${fmt(r.channel)} mm deep`]);
  call(x(p.Ls+p.lf/2),Y-12,x(p.Ls+p.lf/2)+30,Y-92,['Collet chuck + lug',`grips the Ø${p.dw} whip`]);
  call(x(p.Ls+p.lf+r.Lw*0.65),Y-2,x(p.Ls+p.lf+r.Lw*0.65)-40,Y-50,[`Whip Ø${p.dw} × ${fmt(r.W)}`,`tunes ${fmt(r.LwMin)}–${fmt(r.LwMax)} showing`]);
  flushCalls();
  // dims (below)
  const yb=Y+hC/2+4;
  dim(x(0),x(p.sleeve),Y+44,`${p.sleeve}`,Y+hP/2+5,Y+hP/2+5);
  dim(x(p.sleeve),x(r.cb),Y+44,`${fmt(r.cb-p.sleeve)}`,Y+hP/2+5,yb);
  dim(x(r.cb),x(r.ct),Y+44,`${fmt(r.lcStart)}`,yb,yb);
  dim(x(r.ct),x(p.Ls),Y+44,`${fmt(p.Ls-r.ct)}`,yb,Y+hP/2+5);
  dim(x(0),x(r.cb),Y+74,`coil bottom ${fmt(r.cb)}`,Y+48,Y+48);
  dim(x(0),x(r.ct),Y+100,`coil top ${fmt(r.ct)}`,Y+78,Y+48);
  dim(x(0),x(p.Ls),Y+126,`pipe ${fmt(p.Ls)} · Ø${p.OD} × Ø${p.ID}`,Y+104,Y+48);
  dim(x(p.Ls+p.lf),x(p.Ls+p.lf+r.Lw),Y+44,`${fmt(r.Lw)} showing at start`,Y+6,Y+6);
  dim(X0,x(p.Ls+p.lf+r.Lw),Y+152,`overall ${fmt(r.height)} above the mount`,Y+130,Y+20);
  // ---- details row ----
  const DY=483;o+=`<path class="lt" d="M20,${DY-30} H1080" style="opacity:.4"/>`;
  // A: section
  const ax=120,ay=DY+80;const sc=Math.min(6,90/(p.OD+2*r.od));const ro=p.OD/2*sc,ri=p.ID/2*sc;
  o+=`<text class="t-b" x="30" y="${DY}">A · Pipe section</text>`;
  o+=`<circle class="fcu" cx="${ax}" cy="${ay}" r="${ro+r.od*sc}" opacity=".85"/><circle cx="${ax}" cy="${ay}" r="${ro}" style="fill:var(--bp)"/><circle class="fh ln" cx="${ax}" cy="${ay}" r="${ro}"/><circle class="ln" cx="${ax}" cy="${ay}" r="${ri}" style="fill:var(--bp)"/>`;
  o+=`<circle cx="${ax}" cy="${ay}" r="${p.dw/2*sc}" style="fill:var(--bp-line)"/>`;
  o+=`<path class="dm" d="M${ax-ro},${ay+ro+16} H${ax+ro}" marker-start="url(#ba)" marker-end="url(#ba)"/><text class="t-a" x="${ax}" y="${ay+ro+32}" text-anchor="middle">OD ${p.OD}</text>`;
  o+=`<path class="dm" d="M${ax-ri},${ay} H${ax+ri}" marker-start="url(#ba)" marker-end="url(#ba)" style="opacity:.9"/><text class="t-a" x="${ax+ro+18}" y="${ay-6}">ID ${p.ID}</text><text class="t-s" x="${ax+ro+18}" y="${ay+10}">whip Ø${p.dw}</text><text class="t-s" x="${ax+ro+18}" y="${ay+24}">coil ${r.awg} AWG</text>`;
  // B: coil detail
  const bx=290;o+=`<text class="t-b" x="${bx}" y="${DY}">B · Coil, close-wound</text>`;
  const wr=7;o+=`<rect class="fh ln" x="${bx}" y="${DY+70}" width="230" height="40"/>`;
  for(let k=0;k<12;k++){o+=`<circle class="fcu" cx="${bx+60+k*2*wr}" cy="${DY+70-wr}" r="${wr-.6}"/>`;}
  o+=`<path class="cu" d="M${bx+5},${DY+110} L${bx+53},${DY+63}"/><path class="cu" d="M${bx+60+12*2*wr-wr},${DY+63} L${bx+226},${DY+30}"/>`;
  o+=`<text class="t-s" x="${bx}" y="${DY+136}">from spiral below</text><text class="t-s" x="${bx+230}" y="${DY+22}" text-anchor="end">to spiral above</text>`;
  o+=`<text x="${bx+40}" y="${DY+44}">${fmt(r.nStart)} turns, wire touching</text><text class="t-s" x="${bx}" y="${DY+156}">pitch = wire OD ${fmt(r.od,2)} mm</text><text class="t-s" x="${bx}" y="${DY+172}">coil ${fmt(r.lcStart)} mm long</text>`;
  // C: top detail
  const cx=560,cy=DY+87;o+=`<text class="t-b" x="${cx}" y="${DY}">C · Top: chuck and whip</text>`;
  o+=`<rect class="fh ln" x="${cx}" y="${cy-27}" width="130" height="54"/><path class="ls" d="M${cx},${cy-19} H${cx+130} M${cx},${cy+19} H${cx+130}"/>`;
  o+=`<rect class="fa" x="${cx+45}" y="${cy-19}" width="85" height="38" opacity=".22"/>`;
  o+=`<rect class="ln" x="${cx+130}" y="${cy-36}" width="3" height="72" style="stroke:var(--bp-cu)"/>`;
  o+=`<path class="ln fh" d="M${cx+133},${cy-27} H${cx+175} V${cy-20} H${cx+184} V${cy-29} H${cx+212} L${cx+240},${cy-13} V${cy+13} L${cx+212},${cy+29} H${cx+184} V${cy+20} H${cx+175} V${cy+27} H${cx+133} Z"/>`;
  o+=`<rect class="ln" x="${cx+45}" y="${cy-9}" width="125" height="18" style="stroke:var(--bp-cu)"/><rect x="${cx+15}" y="${cy-2.5}" width="265" height="5" style="fill:var(--bp-line)"/><rect class="ln" x="${cx+148}" y="${cy-27}" width="8" height="17"/>`;
  o+=`<path class="cu" d="M${cx+20},${cy+27} L${cx+45},${cy-27} M${cx+80},${cy+27} L${cx+130},${cy-36}"/><circle class="fa" cx="${cx+131}" cy="${cy-36}" r="3"/>`;
  o+=`<text class="t-s" x="${cx}" y="${DY+30}">whip slides through into the pipe</text><text class="t-s" x="${cx}" y="${DY+140}">5 mm brass tube, ${p.tubeIn} mm glued in</text><text class="t-s" x="${cx}" y="${DY+156}">chuck, tube and lug soldered</text>`;
  // D: base detail
  const dx=850;o+=`<text class="t-b" x="${dx}" y="${DY}">D · Base: drill chuck adapter</text>`;
  o+=`<rect class="ln" x="${dx}" y="${cy-18}" width="48" height="36"/>`;for(let k=0;k<9;k++)o+=`<path class="lt" d="M${dx+3+k*5},${cy-18} l2,36"/>`;
  o+=`<rect class="ln" x="${dx+48}" y="${cy-34}" width="3" height="68" style="stroke:var(--bp-cu)"/><rect class="ln fh" x="${dx+51}" y="${cy-27}" width="14" height="54"/>`;
  o+=`<rect class="fh ln" x="${dx+65}" y="${cy-25}" width="150" height="50"/><rect class="fa" x="${dx+65}" y="${cy-18}" width="100" height="36" opacity=".22"/><rect class="ln" x="${dx+65}" y="${cy-30}" width="120" height="60" style="stroke:var(--bp-cu)"/><path class="ln" d="M${dx+65},${cy-12} H${dx+130} L${dx+134},${cy-8} L${dx+138},${cy-12} H${dx+155} V${cy+12} H${dx+138} L${dx+134},${cy+8} L${dx+130},${cy+12} H${dx+65}"/>`;
  o+=`<path class="cu" d="M${dx+50},${cy-34} C${dx+50},${cy-46} ${dx+72},${cy-46} ${dx+76},${cy-30} M${dx+185},${cy-30} L${dx+208},${cy+25}"/><circle class="fa" cx="${dx+185}" cy="${cy-30}" r="3"/>`;
  o+=`<text class="t-s" x="${dx}" y="${DY+30}">lug and strap to the sleeve</text><text class="t-s" x="${dx}" y="${DY+140}">hex shank in tape and epoxy</text><text class="t-s" x="${dx}" y="${DY+156}">${p.sleeve} mm copper sleeve outside</text>`;
  return o;
};
document.head.insertAdjacentHTML('beforeend',`<style>
.bp{--bp:#143a66;--bp-line:#e8f1fb;--bp-soft:#8fb3d9;--bp-acc:#ffcf6b;--bp-cu:#f0a46a;background:var(--bp);color:var(--bp-line)}
.bp svg text{font-family:"IBM Plex Mono",ui-monospace,Menlo,monospace;font-size:12px;fill:var(--bp-line)}
.bp svg .t-s{font-size:11px;fill:var(--bp-soft)}
.bp svg .t-b{font-family:"IBM Plex Sans",system-ui,sans-serif;font-weight:600;font-size:13px}
.bp svg .t-a{fill:var(--bp-acc)}
.bp svg .ln{stroke:var(--bp-line);fill:none;stroke-width:1.3}
.bp svg .lt{stroke:var(--bp-line);fill:none;stroke-width:.7}
.bp svg .ls{stroke:var(--bp-soft);fill:none;stroke-width:.7;stroke-dasharray:3 3}
.bp svg .dm{stroke:var(--bp-acc);fill:none;stroke-width:.9}
.bp svg .ex{stroke:var(--bp-acc);fill:none;stroke-width:.5;stroke-dasharray:2 2;opacity:.8}
.bp svg .cu{stroke:var(--bp-cu);fill:none;stroke-width:1.3}
.bp svg .hs{stroke:var(--bp-line);fill:none;stroke-width:1.2;stroke-dasharray:7 3}
.bp svg .fcu{fill:var(--bp-cu)}
.bp svg .fh{fill:rgba(232,241,251,.08)}
.bp svg .fa{fill:var(--bp-acc)}
.bp svg .grid{stroke:rgba(232,241,251,.07);stroke-width:1}
</style>`);
