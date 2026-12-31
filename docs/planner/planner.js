/* The planner on the main page: form, build card, blueprint, band table and short steps. Needs solver.js and blueprint.js. */
(function(){
const $=id=>document.getElementById(id);
const IDS=HS.IDS;
const DEF=HS.DEF;
const BANDS=[['10 m',28.5],['12 m',24.94],['15 m',21.2],['17 m',18.11],['20 m',14.2],['30 m',10.125],['40 m',7.1],['80 m',3.65]];
const KEY='chuckstick.v1';
const num=(v,d)=>{const x=parseFloat(v);return isFinite(x)?x:d;};
const fmt=(v,d=0)=>(v==null||!isFinite(v))?'–':Number(v).toLocaleString('en-IN',{minimumFractionDigits:d,maximumFractionDigits:d});
const half=v=>Math.round(v*2)/2;
const bandName=f=>{const b=BANDS.find(x=>Math.abs(x[1]-f)<0.6);return b?b[0]:fmt(f,3)+' MHz';};
function write(o){IDS.forEach(k=>{const el=$('i_'+k);if(!el||o[k]===undefined)return;if(el.type==='checkbox')el.checked=!!o[k];else el.value=o[k];});}
function readRaw(){const o={};IDS.forEach(k=>{const el=$('i_'+k);o[k]=el.type==='checkbox'?el.checked:el.value;});return o;}
const params=HS.params;
let P=null,R=null,OK=false;
function update(user){
  const raw=readRaw();
  const bs=$('i_band');const m=[...bs.options].find(o=>o.value!=='custom'&&Math.abs(parseFloat(o.value)-num(raw.f,0))<1e-6);bs.value=m?m.value:'custom';
  P=params(raw);
  try{R=HS.solve(P);}catch(e){R=null;}
  OK=!!R&&!R.noCoil&&!R.warn.some(w=>w[0]==='bad');$('planner').classList.toggle('nobuild',!OK);
  $('i_W').disabled=P.autoWhip;$('i_gap').disabled=P.autoPos;
  if(R&&!R.noCoil){
    if(P.autoWhip)$('i_W').value=R.W;
    if(P.autoPos)$('i_gap').value=Math.round(R.gap/5)*5;
    $('o_gap').textContent=fmt(R.gap)+' mm';
  }
  render();save(raw);if(user&&!Q.get('sheet'))try{history.replaceState(null,'','?'+HS.toQuery(readRaw())+location.hash);}catch(e){}
  window.hamBuild={P,R,OK,name:bandName(P.f),raw:readRaw()};try{window.dispatchEvent(new CustomEvent('ham:update'));}catch(e){}
}
function render(){
  const warns=$('warns');warns.innerHTML='';
  if(!R||R.noCoil){
    ['k1','k2','k3','k4'].forEach(k=>$(k).textContent='–');['k1s','k2s','k3s','k4s'].forEach(k=>$(k).textContent='');
    $('stack').innerHTML='';$('recs').innerHTML='';
    const d=document.createElement('div');d.className='bad';d.textContent=R&&R.noCoil?'At this frequency the pipe and whip are already a quarter wave or longer, so no coil is needed. Shorten the whip or pick a lower band.':typeof HS==='undefined'?'The calculations did not load. Keep solver.js in the same folder as this page, and open the page in a normal browser.':'One of the inputs is out of range.';warns.appendChild(d);
    drawBP();sweep();steps();return;}
  $('k1').textContent=fmt(R.nStart)+' turns';$('k1s').textContent=`${R.awg} AWG, close-wound, ${fmt(R.lcStart)} mm long`;
  $('k2').textContent=`${fmt(R.cb)}–${fmt(R.ct)}`;$('k2s').textContent='mm above the pipe bottom';
  $('k3').textContent=fmt(R.W)+' mm';$('k3s').textContent=`cut length; ${fmt(R.Lw)} showing at start`;
  $('k4').textContent=fmt(R.wireTotal,1)+' m';$('k4s').textContent=`about ${fmt(R.weight)} g of ${R.awg} AWG`;
  const st=[
    ['WHIP',`<b>${fmt(R.W)} mm</b> Ø${P.dw} spring steel rod. Start with <b>${fmt(R.Lw)}</b> showing. It tunes from ${fmt(R.LwMin)} to ${fmt(R.LwMax)}, sliding up to <b>${fmt(R.channel)} mm</b> down into the pipe.`],
    ['TOP',`Brass collet chuck on a 5 mm brass tube, ${P.tubeIn} mm of it glued into the pipe. An M5 ring lug sits under the chuck, and the upper spiral is soldered to it.`],
    ['SPIRAL ABOVE',`<b>${half(R.nUp)} turns</b> over ${fmt(R.upLen)} mm (one turn per ${P.lead} mm), from the coil top up to the ring lug.`],
    ['COIL',`<b>${fmt(R.nStart)} turns</b> close-wound (wire touching), <b>${fmt(R.lcStart)} mm</b> long, from <b>${fmt(R.cb)}</b> to <b>${fmt(R.ct)} mm</b>. Calculated ${fmt(R.n,1)}; trim down from here.`],
    ['SPIRAL BELOW',`<b>${half(R.nLow)} turns</b> over ${fmt(R.lowLen)} mm (one turn per ${P.lead} mm), from the base sleeve up to the coil bottom.`],
    ['BASE',`${P.sleeve} mm copper sleeve over the pipe end. Drill chuck adapter with its hex shank glued in the bore, and an M10 lug on the thread side of its collar. The lower spiral is soldered to the sleeve top.`]];
  $('stack').innerHTML=st.map(([a,b])=>`<div>${a}</div><div>${b}</div>`).join('');
  R.warn.forEach(([c,t])=>{const d=document.createElement('div');d.className=c;d.textContent=t;warns.appendChild(d);});
  const tune=`<b>Tuning:</b> removing one coil turn raises the frequency by about ${fmt(R.dfTurn)} kHz; 1 cm of whip moves it about ${fmt(R.dfCm)} kHz. Expect roughly ${R.bw>1500?'more than 1.5 MHz':fmt(R.bw)+' kHz'} of 2:1 bandwidth.`;
  $('recs').innerHTML=R.rec.concat([tune]).map(x=>`<li>${x}</li>`).join('');
  drawBP();sweep();steps();
}
function drawBP(){$('bp_title').textContent=`ChuckStick, ${bandName(P.f)} (${fmt(P.f,3)} MHz)`;$('bp').innerHTML=HS.blueprint(P,OK?R:null);}
/* ---------- all bands ---------- */
function sweep(){
  const tb=$('sweep');tb.innerHTML='';
  BANDS.forEach(([nm,f])=>{let r;try{r=HS.solve(Object.assign({},P,{f}));}catch(e){return;}
    const tr=document.createElement('tr');if(Math.abs(f-P.f)<1e-6)tr.className='sel';
    let cells;
    if(r.noCoil)cells=[nm,'no coil','','','','','','',''];
    else{const bad=r.cb<P.sleeve+20;if(bad)tr.classList.add('no');
      cells=[nm,fmt(r.nStart),fmt(r.lcStart)+' mm',bad?"doesn't fit":`${fmt(r.cb)}–${fmt(r.ct)}`,bad?'–':half(r.nLow)+' t',half(r.nUp)+' t',fmt(r.W),fmt(r.LwMin)+'–'+fmt(r.LwMax),fmt(r.wireTotal,1)+' m'];}
    cells.forEach((c,i)=>{const td=document.createElement('td');td.textContent=c;if(i)td.className='n';tr.appendChild(td);});
    tr.addEventListener('click',()=>{$('i_f').value=f;update(true);});tb.appendChild(tr);});
}
/* ---------- steps ---------- */
function steps(){
  const el=$('steps');if(!OK){el.innerHTML='<li><strong>No steps yet</strong>This build will not work as set. Follow the advice in the build card above, then the steps appear here.</li>';return;}
  const p=P,r=R,n=v=>`<b>${Math.round(v)}</b>`;
  const L=[
    ['Check the parts',`Fit the ${p.dw} mm collet and push a ${p.dw} mm rod right through the chuck. Take the small screw out of the drill chuck adapter. Check by hand that the adapter screws smoothly into your mount.`],
    ['Cut and mark the pipe',`Cut the pipe to ${n(p.Ls)} mm and square the ends. Wear a dust mask. From the bottom, mark ${n(p.sleeve)} mm (sleeve top), ${n(r.cb)} mm (coil bottom) and ${n(r.ct)} mm (coil top).`],
    ['Make the whip end',`Take off the nose and collet. Solder the chuck body, 5 mm brass tube and M5 ring lug together, and keep solder out of the bore. When it is cool, glue ${p.tubeIn} mm of the tube into the pipe with glass tape and epoxy.`],
    ['Make the mount end',`Glue the adapter's hex shank into the pipe with glass tape and epoxy. Glue the ${n(p.sleeve)} mm copper sleeve over the outside. Leave it for 24 hours. Put the M10 lug on the thread side of the collar, then solder a flat copper strap from the lug to the sleeve.`],
    ['Wind the upper spiral',`Cut <b>${r.wireTotal.toFixed(1)}</b> m of ${r.awg} AWG wire and solder one end to the top lug. Wind <b>${half(r.nUp)}</b> open turns down to the ${n(r.ct)} mm mark, one every ${p.lead} mm.`],
    ['Wind the coil',`Keep going in the same direction. Wind ${n(r.nStart)} turns, each touching the last. You should finish near the ${n(r.cb)} mm mark. Tape the end.`],
    ['Wind the lower spiral',`Wind <b>${half(r.nLow)}</b> open turns down to the sleeve. Leave about 100 mm of spare wire and tack-solder it to the sleeve.`],
    ['Tune it',`Cut the whip to ${n(r.W)} mm and fit it with ${n(r.Lw)} mm showing. Put the antenna on its real mount and find the dip with a NanoVNA. If the dip is too low, take off coil turns. Each turn raises it by about ${fmt(r.dfTurn,r.dfTurn<10?1:0)} kHz. If it is too high, add turns. Slide the whip for the last small change, about ${fmt(r.dfCm)} kHz per cm.`],
    ['Solder and varnish',`Solder the lower spiral to the sleeve and trim the spare wire. File off sharp points. Varnish the coil and let it dry.`],
    ['Cover the whole pipe',`Take the whip out. Slide ${n(r.hsLen)} mm of black ${r.hs} mm heat shrink over everything, from the adapter collar to the chuck body. Heat it gently from the middle outwards, then trim the ends. Leave the chuck nose free.`],
    ['Seal and check',`Drill a 1.5 mm drain hole just above the sleeve, clear of the wire. Oil or lacquer the whip so it does not rust, but keep the part in the collet bare. Check the tuning once more.`]];
  el.innerHTML=L.map(([a,b])=>`<li><strong>${a}</strong>${b}</li>`).join('');
}
function copy(){if(!R||R.noCoil)return;const p=P,r=R;
  const t=[`ChuckStick, ${bandName(p.f)} (${p.f} MHz)`,`Pipe ${p.Ls} mm, OD ${p.OD}, ID ${p.ID}; wire ${r.awg} AWG; whip Ø${p.dw} spring steel`,
    `Coil: ${r.nStart} turns close-wound, ${Math.round(r.lcStart)} mm, from ${Math.round(r.cb)} to ${Math.round(r.ct)} mm above the base`,
    `Spiral below: ${half(r.nLow)} turns over ${Math.round(r.lowLen)} mm; spiral above: ${half(r.nUp)} turns over ${Math.round(r.upLen)} mm`,
    `Whip: cut ${r.W} mm, start with ${Math.round(r.Lw)} showing, tunes ${Math.round(r.LwMin)}–${Math.round(r.LwMax)}; channel ${Math.round(r.channel)} mm deep`,
    `Wire to cut: ${r.wireTotal.toFixed(1)} m (${Math.round(r.weight)} g)`,`Heat shrink: ${r.hs} mm black, ${r.hsLen} mm long, over the whole pipe`,`Tuning: +${Math.round(r.dfTurn)} kHz per turn removed, ${Math.round(r.dfCm)} kHz per cm of whip`].join('\n');
  const b=$('b_copy');const ok=()=>{b.textContent='Copied';setTimeout(()=>b.textContent='Copy build card',1500);};
  const fb=()=>{const ta=document.createElement('textarea');ta.value=t;document.body.appendChild(ta);ta.select();try{document.execCommand('copy');ok();}catch(e){}ta.remove();};
  try{navigator.clipboard.writeText(t).then(ok,fb);}catch(e){fb();}
}
function save(raw){if(new URLSearchParams(location.search).get('sheet'))return;try{localStorage.setItem(KEY,JSON.stringify(raw));}catch(e){}}
let saved=null;try{saved=JSON.parse(localStorage.getItem(KEY)||'null');}catch(e){}
/* ?f=7.1&awg=18 (any setting) opens a build directly; &sheet=1 shows only the blueprint, from the default build */
const Q=new URLSearchParams(location.search),over=HS.fromQuery(Q);
if(Q.get('sheet')){saved=null;document.head.insertAdjacentHTML('beforeend','<style>body>*:not(main),main>*:not(#planner),#planner>*:not(#blueprint),#blueprint h3{display:none!important}main,#planner,#blueprint,.bp{padding:0!important;margin:0!important;max-width:none!important;border-radius:0!important}</style>');}
write(Object.assign({},DEF,Object.keys(over).length?over:saved||{}));
$('f').addEventListener('input',e=>{if(e.target.id==='i_band'&&e.target.value!=='custom')$('i_f').value=e.target.value;update(true);});
$('f').addEventListener('submit',e=>e.preventDefault());
$('b_reset').addEventListener('click',()=>{write(DEF);update(true);});
$('b_copy').addEventListener('click',copy);
$('b_pdf').addEventListener('click',()=>print());
update();
})();
