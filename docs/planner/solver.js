const HS=(function(){
const C=299.792458;
const AWG={'14':[1.628,1.70],'16':[1.291,1.36],'18':[1.024,1.09],'20':[0.812,0.87],'22':[0.644,0.70],'24':[0.511,0.56],'26':[0.405,0.45]};
const Z0=(h,d)=>60*(Math.log(4*h/d)-1);
const TARGET_TOTAL=2250; // mm, shaft + chuck + exposed whip (typical full-size commercial stick)
/* reactance the coil must supply; geometry in metres */
function xreq(f,g,lc){
  const beta=2*Math.PI*f/C;
  const h1=g.b0+g.ct-lc/2;
  const secs=[[lc/2+g.gap,g.D],[g.lf+g.Lw,g.dw]];
  const top=secs[0][0]+secs[1][0];
  let X=-Z0(top,secs[1][1])/Math.tan(beta*secs[1][0]);
  const Z=Z0(top,secs[0][1]),t=Math.tan(beta*secs[0][0]);
  X=Z*(X+Z*t)/(Z-X*t);
  return {XL:-X-Z0(h1,g.D)*Math.tan(beta*h1),h1,top};
}
const wheelerN=(L,D,p)=>{const a=D*D,b=-40*L*p,c=-18*D*L;return(-b+Math.sqrt(b*b-4*a*c))/(2*a);};
const wheelerL=(n,D,p)=>D*D*n*n/(18*D+40*n*p);
function coil(f,g,Din,pin,pitchmm){
  let lc=0.05,L=0,n=0,X;
  for(let i=0;i<60;i++){X=xreq(f,g,lc);L=X.XL/(2*Math.PI*f);if(L<=0)return null;n=wheelerN(L,Din,pin);lc=n*pitchmm/1000;}
  const fres=(Lt,gg)=>{let lo=f*0.3,hi=f*3;for(let i=0;i<80;i++){const m=(lo+hi)/2;if(xreq(m,gg,lc).XL/(2*Math.PI*m)>Lt)lo=m;else hi=m;}return(lo+hi)/2;};
  return {L,n,lc,XL:X.XL,fres,X};
}
function solve(p){
  const [bare,od]=AWG[p.awg];
  const pitch=od, D=p.OD, Dm=D+od, Din=Dm/25.4, pin=pitch/25.4;
  const seat=p.seat, clear=15;
  let travel=230, gapMm=p.autoPos?60:p.gap, Lw, W, r=null, LwMin=0, LwMax=0;
  for(let it=0;it<6;it++){
    const channel=seat+travel+10;
    if(p.autoPos)gapMm=channel+clear;
    if(p.autoWhip){Lw=Math.max(500,TARGET_TOTAL-p.Ls-p.lf);W=Math.ceil((Lw+p.lf+seat+travel/2)/10)*10;}
    else{W=p.whip;Lw=W-p.lf-seat-travel/2;}
    const g={b0:p.b0/1000,ct:(p.Ls-gapMm)/1000,gap:gapMm/1000,D:D/1000,lf:p.lf/1000,Lw:Lw/1000,dw:p.dw/1000};
    r=coil(p.f,g,Din,pin,pitch);
    if(!r)break;
    const lwFor=ft=>{let lo=0.03,hi=5;for(let i=0;i<70;i++){const m=(lo+hi)/2;if(r.fres(r.L,Object.assign({},g,{Lw:m}))>ft)lo=m;else hi=m;}return(lo+hi)/2*1000;};
    LwMax=lwFor(p.f*(1-p.tr/100));LwMin=lwFor(p.f*(1+p.tr/100));
    const nt=LwMax-LwMin; if(Math.abs(nt-travel)<1){travel=nt;r.g=g;break;} travel=nt; r.g=g;
  }
  const out={f:p.f,awg:p.awg,bare,od,pitch,Dm,gap:gapMm,Lw,W,travel};
  if(!r){out.noCoil=true;return out;}
  const g=r.g;
  out.L=r.L;out.XL=r.XL;out.n=r.n;
  out.nStart=Math.ceil(r.n*(1+p.margin/100));
  out.lcStart=out.nStart*pitch;
  out.ct=p.Ls-gapMm; out.cb=out.ct-out.lcStart;
  out.tubeIn=p.tubeIn; out.LwMin=LwMin; out.LwMax=LwMax; out.channel=seat+travel+10;
  out.whipDeep=p.Ls-(seat+travel); out.inCoil=out.whipDeep<out.ct+5;
  out.insertNom=W-p.lf-Lw;
  // spirals
  const P=p.lead, Ds=D+od;
  out.lowLen=Math.max(0,out.cb-p.sleeve); out.nLow=out.lowLen/P;
  out.upLen=Math.max(0,p.Ls-out.ct-3); out.nUp=out.upLen/P;
  const turnLen=Math.hypot(Math.PI*Ds,P)/P; // mm wire per mm of shaft
  out.lowWire=out.lowLen*turnLen/1000; out.upWire=out.upLen*turnLen/1000;
  out.coilWire=out.nStart*Math.PI*Dm/1000;
  out.wireTotal=(out.coilWire+out.lowWire+out.upWire+0.15)*(1+p.spare/100);
  out.weight=out.wireTotal*Math.PI*bare*bare/4*8.96;
  out.height=p.b0+p.Ls+p.lf+Lw;
  // tuning steps
  const Ln=n=>wheelerL(n,Din,pin);
  const f0=r.fres(r.L,g); out.dfTurn=(r.fres(Ln(r.n-1),g)-f0)*1000;
  out.dfCm=(r.fres(r.L,Object.assign({},g,{Lw:g.Lw-0.01}))-r.fres(r.L,Object.assign({},g,{Lw:g.Lw+0.01})))/2*1000;
  // rough bandwidth (matched), assume 10 ohm mount loss
  const lam=C/p.f, hEff=r.X.h1+r.X.top/2, Rr=Math.min(1579*Math.pow(hEff/lam,2),36);
  const Rs=Math.sqrt(Math.PI*p.f*1e6*4e-7*Math.PI/5.8e7), Rc=3*Rs*out.coilWire/(Math.PI*bare/1000);
  const Rf=Rr+Rc+10, Qa=(r.XL+0.785*Z0(Math.max(0.2,r.X.top),g.dw))/Rf;
  out.bw=p.f*1000/(Math.SQRT2*Qa); out.Rfeed=Rf;
  // recommendations / checks
  const rec=[],warn=[];
  // end fittings: 1/4" hex drill chuck adapter below, 5 mm brass tube and collet chuck above
  if(p.dw>3)warn.push(['bad',`The chuck's largest collet is 3 mm, so a ${p.dw} mm whip will not fit it.`]);
  if(p.ID<7.5)warn.push(['bad',`The pipe bore (${p.ID} mm) is too small for the 1/4" hex shank, which is about 7.3 mm across its corners. Use a pipe with a bore of at least 7.5 mm.`]);
  else if(p.ID<=11)rec.push(`<b>Base adapter:</b> wrap the 1/4" hex shank in epoxy-soaked glass tape until it is a snug push fit in the ${p.ID} mm bore.`);
  else rec.push(`<b>Base adapter:</b> the ${p.ID} mm bore is too wide to fill with tape alone. Glue a drilled plug into the pipe first, then fit the hex shank into that.`);
  rec.push(`<b>Whip end:</b> a brass tube, 5 mm outside and at least ${(p.dw+0.3).toFixed(1)} mm inside, joins the collet chuck to the pipe. Set ${p.tubeIn} mm of it in a glass-tape and epoxy bush.`);
  // copper sleeve
  const CU=[['1/2" AC copper pipe',11.1],['15 mm plumbing pipe',13.6],['5/8" AC copper pipe',14.4],['3/4" AC copper pipe',17.4],['22 mm plumbing pipe',20.2],['7/8" AC copper pipe',20.6]];
  const cu=CU.find(c=>c[1]>=p.OD+0.2&&c[1]<=p.OD+1.5);
  rec.push(cu?`<b>Base sleeve:</b> ${cu[0]} (about ${cu[1]} mm inside) fits over your ${p.OD} mm pipe with room for epoxy. Cut it ${p.sleeve} mm long.`:`<b>Base sleeve:</b> none of the common copper pipes fits a ${p.OD} mm pipe closely. Use the next size up and fill the gap with epoxy-soaked glass tape, ${p.sleeve} mm long.`);
  // heat shrink
  const coilOD=p.OD+2*od, needs=Math.max(coilOD,cu?cu[1]+1.5:p.OD+2,16);   // it also has to pass over the chuck
  const HSZ=[12.7,16,19,25,32,38];const hs=HSZ.find(s=>s>=needs+1&&s/2<=p.OD);out.hs=hs?String(hs):String(Math.ceil(needs+1));out.hsLen=Math.round(p.Ls*1.1/10)*10;
  rec.push(`<b>Heat shrink:</b> ${hs?hs+' mm':'a size that opens to at least '+Math.ceil(needs+1)+' mm'} 2:1 black, cut ${out.hsLen} mm long. It covers the whole pipe, from the adapter collar to the chuck body. Fit it last, after tuning.`);
  // whip
  rec.push(`<b>Whip:</b> cut ${W} mm of Ø${p.dw} spring steel rod. Start with ${Math.round(Lw)} mm showing above the chuck; it tunes from ${Math.round(LwMin)} to ${Math.round(LwMax)} mm.`);
  if(p.material==='pc')rec.push(`<b>Polycarbonate:</b> it's fine electrically, but it is far more flexible than FRP. It's good for balcony or portable use; keep the heat shrink on it to block UV, and shrink it with gentle heat.`);
  if(p.material==='pvc')rec.push(`<b>CPVC / PVC:</b> it works electrically, but it's floppy and goes brittle in sunlight. Use it for fixed or portable setups only. A heat gun softens it, so shrink the cover with very gentle heat.`);
  // warnings
  if(out.cb<p.sleeve+20)warn.push(['bad',`The coil doesn't fit: it would run down to ${Math.round(out.cb)} mm, into the base fitting. Use thinner wire, a thicker pipe or a longer shaft, or reduce the tuning range.`]);
  if(out.inCoil)warn.push(['warn',`At its shortest setting the whip reaches ${Math.round(out.ct-out.whipDeep)} mm into the coil. Move the coil lower (larger gap) to keep it clear.`]);
  if(out.coilWire/lam>0.15)warn.push(['warn','The coil wire is long compared with the wavelength, so the turn count is less accurate here. Expect to trim more turns.']);
  if(p.f<5&&out.cb>=p.sleeve+20)warn.push(['warn',`With ${p.awg} AWG the 80 m coil is long (${Math.round(out.lcStart)} mm). It fits on this pipe.`]);
  if(out.cb<p.sleeve+20&&!p._probe){
    const fit=['14','16','18','20','22','24','26'].find(a=>{if(+a<=+p.awg)return false;const q=solve(Object.assign({},p,{awg:a,_probe:true}));return q&&!q.noCoil&&q.cb>=p.sleeve+20;});
    if(fit)warn.push(['warn',`${fit} AWG would fit on this pipe for this band (${Math.round(solve(Object.assign({},p,{awg:fit,_probe:true})).lcStart)} mm coil).`]);
  }
  out.rec=rec;out.warn=warn;
  return out;
}
return {solve,AWG};
})();
/* Settings shared by the planner and the guide page */
HS.DEF={band:'14.2',f:14.2,mat:'frp',OD:14,ID:10,Ls:1000,awg:'18',dw:3,autoW:true,W:1410,autoP:true,gap:330,tr:3,lead:50,sleeve:60,lf:35,margin:10,b0:0};
HS.IDS=Object.keys(HS.DEF);
HS.params=function(raw){
  const num=k=>{const x=parseFloat(raw[k]);return isFinite(x)?x:HS.DEF[k];};
  return {f:num('f'),material:raw.mat,OD:num('OD'),ID:num('ID'),Ls:num('Ls'),awg:String(raw.awg),dw:num('dw'),autoWhip:raw.autoW,whip:num('W'),autoPos:raw.autoP,gap:num('gap'),
    tr:num('tr'),lead:num('lead'),sleeve:num('sleeve'),lf:num('lf'),margin:num('margin'),b0:num('b0'),seat:40,spare:20,tubeIn:30};
};
HS.toQuery=raw=>HS.IDS.filter(k=>k!=='band').map(k=>k+'='+encodeURIComponent(raw[k]===true?1:raw[k]===false?0:raw[k])).join('&');
HS.fromQuery=function(q){                 // only known settings with sensible values are accepted
  const o={};HS.IDS.forEach(k=>{const v=q.get(k);if(v===null||k==='band')return;
    if(k==='autoW'||k==='autoP')o[k]=v==='1';else if(k==='mat'){if(['frp','pc','pvc'].includes(v))o[k]=v;}else if(k==='awg'){if(HS.AWG[v])o[k]=v;}else if(isFinite(parseFloat(v)))o[k]=parseFloat(v);});
  return o;
};
if(typeof module!=='undefined')module.exports=HS;
/* The reference build used in the guides and drawings. seat = least whip length kept inside the pipe. */
HS.REF={f:14.2,material:'frp',OD:14,ID:10,Ls:1000,awg:'18',dw:3,autoWhip:true,whip:1410,autoPos:true,gap:330,tr:3,lead:50,sleeve:60,lf:35,margin:10,b0:0,seat:40,spare:20,tubeIn:30};
HS.BANDS=[['10 m',28.5],['12 m',24.94],['15 m',21.2],['17 m',18.11],['20 m',14.2],['30 m',10.125],['40 m',7.1],['80 m',3.65]];
