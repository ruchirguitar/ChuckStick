// Print the band table for the reference build, as JSON or Markdown: node scripts/band_table.js [--md]
const HS=require('../docs/planner/solver.js');
const rows=[];
for(const [name,f] of HS.BANDS)for(const awg of name==='80 m'?['18','20']:['18']){
  const r=HS.solve(Object.assign({},HS.REF,{f,awg}));
  rows.push({name,f,awg,fits:r.cb>=HS.REF.sleeve+20,L:r.L,XL:r.XL,n:r.n,wind:r.nStart,len:r.lcStart,cb:r.cb,ct:r.ct,low:Math.round(r.nLow*2)/2,up:Math.round(r.nUp*2)/2,lowLen:r.lowLen,upLen:r.upLen,W:r.W,Lw:r.Lw,LwMin:r.LwMin,LwMax:r.LwMax,channel:r.channel,wire:r.wireTotal,g:r.weight,dfTurn:r.dfTurn,dfCm:r.dfCm,bw:r.bw,height:r.height,gap:r.gap,whipDeep:r.whipDeep});
}
const R=Math.round;
if(process.argv.includes('--md')){
  console.log('| Band | Wire | Wind first | Calculated | Coil length | Coil from–to | Spiral below | Spiral above | Whip cut | Whip showing: start (range) | Wire to cut |\n|---|---|---|---|---|---|---|---|---|---|---|');
  for(const r of rows)console.log(r.fits?`| ${r.name} (${r.f} MHz) | ${r.awg} AWG | **${r.wind} turns** | ${r.n.toFixed(1)} | ${R(r.len)} mm | ${R(r.cb)}–${R(r.ct)} mm | ${r.low} turns | ${r.up} turns | ${r.W} mm | ${R(r.Lw)} (${R(r.LwMin)}–${R(r.LwMax)}) mm | ${r.wire.toFixed(1)} m |`:`| ${r.name} (${r.f} MHz) | ${r.awg} AWG | Does not fit | ${r.n.toFixed(1)} | ${R(r.len)} mm | – | – | – | – | – | – |`);
}else console.log(JSON.stringify(rows,null,1));
