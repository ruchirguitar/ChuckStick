/* The 3D view in the planner. Needs three.js r128 with OrbitControls, and planner.js. */
(function(){
const host=document.getElementById('m3c');
if(!window.THREE||!THREE.OrbitControls){host.innerHTML='<p class="m3-err">The 3D viewer could not load in this browser. The blueprint above shows the same build.</p>';return;}
const PI=Math.PI,PH0=PI/2,PHL=1.5*PI,VIS=2*PI/3+0.25;
const cssv=n=>getComputedStyle(host).getPropertyValue(n).trim();
const NAMES={stud:'Drill chuck adapter, 3/8"-24',lugB:'Ring lug (base)',strap:'Copper strap',sleeve:'Copper sleeve',epoxy:'Glass tape and epoxy',pipe:'Pipe',low:'Spiral below the coil',coil:'Coil, close-wound',up:'Spiral above the coil',lugT:'Ring lug (top)',tube:'Brass tube, 5 mm',ferrule:'Brass collet chuck',grub:'Grub screw',whip:'Whip (design setting)',range:'Whip tuning travel',solder:'Solder joint',shrink:'Heat shrink, whole pipe'};
const ORDER=['stud','lugB','strap','sleeve','epoxy','pipe','solder','low','coil','up','lugT','tube','ferrule','grub','whip','range','shrink'];
const EX={A:{stud:[0,-40],lugB:[0,-55],strap:[0,-14],sleeve:[0,-6],epoxy:[0,-3],solder:[0,-6],shrink:[-26,0]},B:{shrink:[-26,0]},C:{shrink:[-26,0],lugT:[0,30],tube:[0,40],ferrule:[0,48],grub:[14,48],whip:[0,80],range:[0,80],solder:[0,0]}};
const st={hs:true,cut:true,ex:0,labels:true,hi:null};
const renderer=new THREE.WebGLRenderer({antialias:true});renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,2));
host.insertBefore(renderer.domElement,host.firstChild);
const scene=new THREE.Scene(),camera=new THREE.PerspectiveCamera(26,1,1,8000),controls=new THREE.OrbitControls(camera,renderer.domElement);
controls.enableDamping=true;controls.dampingFactor=.09;
scene.add(new THREE.HemisphereLight(0xffffff,0x3a4450,0.8));const L1=new THREE.DirectionalLight(0xffffff,0.85);L1.position.set(400,500,600);scene.add(L1);const L2=new THREE.DirectionalLight(0xffffff,0.35);L2.position.set(-500,150,-300);scene.add(L2);
const setBg=()=>{try{renderer.setClearColor(new THREE.Color(cssv('--sheet')||'#fbfbf9'));}catch(e){renderer.setClearColor(0xfbfbf9);}};setBg();
try{matchMedia('(prefers-color-scheme: dark)').addEventListener('change',setBg);}catch(e){}
new MutationObserver(setBg).observe(document.documentElement,{attributes:true,attributeFilter:['data-theme']});
const BASE={copper:{color:0xc47a4c,metalness:.55,roughness:.33},brass:{color:0xcdac55,metalness:.55,roughness:.3},chrome:{color:0xd8dde2,metalness:.75,roughness:.16},steel:{color:0xb1bac2,metalness:.6,roughness:.35},
  fiber:{color:0xd8cd96,metalness:0,roughness:.62},pc:{color:0xcfe3ea,metalness:0,roughness:.2,transparent:true,opacity:.75},pvc:{color:0xe7ddc4,metalness:0,roughness:.55},
  epoxy:{color:0xe3a743,metalness:0,roughness:.3,transparent:true,opacity:.62},solder:{color:0xbcc1c5,metalness:.6,roughness:.4},wire:{color:0xb8642f,metalness:.55,roughness:.32},black:{color:0x24262a,metalness:.1,roughness:.42},ghost:{color:0x6fa0d0,metalness:0,roughness:.5,transparent:true,opacity:.35}};
const root=new THREE.Group();scene.add(root);let wins=[],parts=[];
function pm(pg,key){pg.userData.m=pg.userData.m||{};if(!pg.userData.m[key]){const m=new THREE.MeshStandardMaterial(Object.assign({side:THREE.DoubleSide},BASE[key]));m.userData.op=m.opacity;m.userData.tr=m.transparent;pg.userData.m[key]=m;}return pg.userData.m[key];}
function sec(pg,key){const k='s'+key;pg.userData.m=pg.userData.m||{};if(!pg.userData.m[k]){const b=BASE[key];const m=new THREE.MeshStandardMaterial({color:new THREE.Color(b.color).lerp(new THREE.Color(0xffffff),.28),roughness:.85,metalness:0,side:THREE.DoubleSide,transparent:!!b.transparent,opacity:b.opacity==null?1:b.opacity,polygonOffset:true,polygonOffsetFactor:-1});m.userData.op=m.opacity;m.userData.tr=m.transparent;pg.userData.m[k]=m;}return pg.userData.m[k];}
const V2=a=>a.map(([r,z])=>new THREE.Vector2(r,z));
const clampZ=(w,a,b)=>{const lo=Math.max(a,w.z0),hi=Math.min(b,w.z1);return hi>lo?[lo,hi]:null;};
const radial=(r,phi,z)=>new THREE.Vector3(r*Math.sin(phi),z,r*Math.cos(phi));
function lathe(pg,prof,key,a0=PH0,al=PHL){const cut=st.cut;pg.add(new THREE.Mesh(new THREE.LatheGeometry(V2(prof),64,cut?a0:0,cut?al:2*PI),pm(pg,key)));
  if(cut)[a0,a0+al].forEach(phi=>{const g=new THREE.ShapeGeometry(new THREE.Shape(V2(prof)));const a=g.attributes.position;for(let i=0;i<a.count;i++){const r=a.getX(i),z=a.getY(i);a.setXYZ(i,r*Math.sin(phi),z,r*Math.cos(phi));}g.computeVertexNormals();pg.add(new THREE.Mesh(g,sec(pg,key)));});}
function shell(pg,w,ri,ro,a,b,key){const z=clampZ(w,a,b);if(z)lathe(pg,[[ri,z[0]],[ro,z[0]],[ro,z[1]],[ri,z[1]],[ri,z[0]]],key);}
/* heat shrink: [height, radius] of the surface it lies on. In the cutaway it is peeled back further than the pipe, so the winding shows */
function shrink(pg,pts){const o=pts.map(([z,q])=>[q+1,z]),n=pts.map(([z,q])=>[q+.3,z]).reverse();lathe(pg,o.concat(n,[o[0]]),'black',2.62,2.75);}
function threadTex(len){const c=document.createElement('canvas');c.width=4;c.height=16;const x=c.getContext('2d');x.fillStyle='#d3d9de';x.fillRect(0,0,4,16);x.fillStyle='#737d86';x.fillRect(0,0,4,6);const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(1,len/1.058);return t;}
function solid(pg,w,r,a,b,key,thread){const z=clampZ(w,a,b);if(!z)return;const h=z[1]-z[0];let m;
  if(thread){m=new THREE.MeshStandardMaterial(Object.assign({side:THREE.DoubleSide},BASE[key],{map:threadTex(h)}));m.userData.op=1;m.userData.tr=false;pg.userData.m=pg.userData.m||{};pg.userData.m['t'+Math.random()]=m;}else m=pm(pg,key);
  const me=new THREE.Mesh(new THREE.CylinderGeometry(r,r,h,32),m);me.position.y=(z[0]+z[1])/2;pg.add(me);}
function hex(pg,w,rc,a,b,key){const z=clampZ(w,a,b);if(!z)return;const me=new THREE.Mesh(new THREE.CylinderGeometry(rc,rc,z[1]-z[0],6),pm(pg,key));me.position.y=(z[0]+z[1])/2;me.rotation.y=PI/6;pg.add(me);}
function blob(pg,w,r,z){if(z<w.z0||z>w.z1)return;const m=new THREE.Mesh(new THREE.SphereGeometry(1.4,14,10),pm(pg,'solder'));m.position.copy(radial(r,VIS,z));m.scale.set(1,.75,1);pg.add(m);}
function coilMesh(pg,w,rf,wd,pitch,ztop,n){const zs=[];for(let i=0;i<n;i++){const z=ztop-(i+.5)*pitch;if(z>=w.z0&&z<=w.z1)zs.push(z);}if(!zs.length)return;
  const g=new THREE.TorusGeometry(rf+wd/2,wd/2*.96,6,48,st.cut?PHL:2*PI);const im=new THREE.InstancedMesh(g,pm(pg,'wire'),zs.length);const o=new THREE.Object3D();
  zs.forEach((z,i)=>{o.position.set(0,z,0);o.rotation.set(-PI/2,0,0);o.updateMatrix();im.setMatrixAt(i,o.matrix);});pg.add(im);}
function spiral(pg,w,r,a,b,pitch,wr){const z=clampZ(w,a,b);if(!z)return;let seg=[];const flush=()=>{if(seg.length>2)pg.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(seg),seg.length*2,wr,6,false),pm(pg,'wire')));seg=[];};
  for(let zz=z[0];zz<=z[1]+1e-6;zz+=0.7){const phi=(((2*PI*zz/pitch+VIS)%(2*PI))+2*PI)%(2*PI);if(st.cut&&phi>0.03&&phi<PH0-0.03){flush();continue;}seg.push(radial(r,phi,zz));}flush();}
function win(key,x,z0,z1,title){const g=new THREE.Group();g.position.set(x,-(z0+z1)/2,0);root.add(g);const w={key,g,z0,z1,x,title,p:{}};wins.push(w);return w;}
function part(w,id,anchor){if(!w.p[id]){const pg=new THREE.Group();pg.userData.id=id;pg.userData.win=w.key;w.g.add(pg);w.p[id]=pg;parts.push(pg);}if(anchor)w.p[id].userData.anchor=anchor;return w.p[id];}
const AN=(r,z)=>radial(r,2.35,z);
function clear(){root.children.slice().forEach(g=>{root.remove(g);g.traverse(o=>{if(o.geometry)o.geometry.dispose();});});parts.forEach(pg=>Object.values(pg.userData.m||{}).forEach(m=>{if(m.map)m.map.dispose();m.dispose();}));wins=[];parts=[];}
function build(){
  clear();const H=window.hamBuild;if(!H||!H.R||H.R.noCoil){applyAll();return;}
  const P=H.P,R=H.R,ro=P.OD/2,ri=P.ID/2,wd=R.od,Lt=P.Ls,mat=P.material==='pc'?'pc':P.material==='pvc'?'pvc':'fiber';
  const sw=Math.max(.45,wd/2),lr=ro+wd/2+.05,SL=P.sleeve,cuRi=ro+.25,cuRo=ro+.95;
  let p;
  /* base */
  const A=win('A',-95,-25,SL+45,'Base');
  p=part(A,'stud',AN(4.8,-13));solid(p,A,4.76,-19,-4,'steel',true);hex(p,A,7.4,-4,0,'steel');hex(p,A,3.66,0,19,'steel');solid(p,A,2.6,19,21,'steel');hex(p,A,3.66,21,27,'steel');
  p=part(A,'lugB',AN(9.6,-4.5));lathe(p,[[5.25,-5],[9.5,-5],[9.5,-4],[5.25,-4],[5.25,-5]],'copper');
  p=part(A,'strap',AN(cuRo+1.6,0));p.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([radial(8.6,VIS,-5),radial(10.6,VIS,-4.5),radial(9.8,VIS,-1),radial(cuRo+.8,VIS,4),radial(cuRo+.4,VIS,9)]),20,.9,8,false),pm(p,'copper')));
  p=part(A,'sleeve',AN(cuRo+.1,SL*.6));shell(p,A,cuRi,cuRo,0,SL,'copper');
  p=part(A,'epoxy',AN(ri+.1,18));if(ri>3.7)shell(p,A,3.7,ri,0,29,'epoxy');
  p=part(A,'pipe',AN(ro+.1,SL+30));shell(p,A,ri,ro,0,SL+45,mat);
  p=part(A,'solder',AN(cuRo+.6,SL+1));blob(p,A,cuRo,SL+.5);
  p=part(A,'low',AN(lr+.5,SL+22));spiral(p,A,lr,SL,SL+45,P.lead,sw);
  const rp=ro+wd,HA=(z,q)=>radial(q,-.8,z);
  if(st.hs){p=part(A,'shrink',HA(SL+18,rp+1));shrink(p,[[1,cuRo+.3],[SL,cuRo+.3],[SL+5,rp],[SL+45,rp]]);}
  /* coil */
  const B=win('B',0,R.cb-30,R.ct+30,'Coil');
  p=part(B,'pipe',AN(ro+.1,R.cb-22));shell(p,B,ri,ro,B.z0,B.z1,mat);
  p=part(B,'coil',AN(ro+wd,(R.cb+R.ct)/2));coilMesh(p,B,ro,wd,R.pitch,R.ct,R.nStart);
  p=part(B,'low',AN(lr+.5,R.cb-15));spiral(p,B,lr,B.z0,R.cb,P.lead,sw);
  p=part(B,'up',AN(lr+.5,R.ct+15));spiral(p,B,lr,R.ct,B.z1,P.lead,sw);
  if(st.hs){p=part(B,'shrink',HA(R.cb-14,rp+1));shrink(p,[[B.z0,rp-.3],[R.cb-3,rp-.3],[R.cb,rp+.2],[R.ct,rp+.2],[R.ct+3,rp-.3],[B.z1,rp-.3]]);}
  /* top */
  const z0=Math.max(R.ct+40,Lt-Math.max(60,R.channel+20));
  const C=win('C',95,z0,Lt+85,'Top');
  p=part(C,'pipe',AN(ro+.1,z0+8));shell(p,C,ri,ro,z0,Lt,mat);
  p=part(C,'up',AN(lr+.5,z0+20));spiral(p,C,lr,z0,Lt-3,P.lead,sw);
  const lugR=Math.max(8,ro+1.5),zh=Lt+1,wr=P.dw/2+.15;
  p=part(C,'lugT',AN(lugR+.1,Lt+.5));lathe(p,[[2.6,Lt],[lugR,Lt],[lugR,Lt+1],[2.6,Lt+1],[2.6,Lt]],'copper');
  p=part(C,'solder',AN(lr+1.4,Lt-4));blob(p,C,lr+.6,Lt-3.5);
  p=part(C,'tube',AN(2.6,Lt-P.tubeIn+3));shell(p,C,Math.max(1.65,wr),2.5,Lt-P.tubeIn,zh+12,'brass');
  p=part(C,'epoxy',AN(ri+.1,Lt-12));if(ri>2.6)shell(p,C,2.5,ri,Lt-P.tubeIn,Lt,'epoxy');
  p=part(C,'ferrule',AN(7.1,zh+22));lathe(p,[[2.5,zh],[7,zh],[7,zh+14],[5.4,zh+14.5],[5.4,zh+16.5],[7.4,zh+17],[7.4,zh+25],[6.6,zh+29],[4,zh+P.lf-1],[wr,zh+P.lf-1],[wr,zh+13],[2.5,zh+13],[2.5,zh]],'brass');
  p=part(C,'grub',AN(7.2,zh+6));{const m=new THREE.Mesh(new THREE.CylinderGeometry(1.5,1.5,4.4,16),pm(p,'steel'));m.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),new THREE.Vector3(Math.sin(VIS),0,Math.cos(VIS)));m.position.copy(radial(4.9,VIS,zh+6));p.add(m);}
  const zIn=Lt-R.insertNom;
  p=part(C,'whip',AN(P.dw/2+.1,Lt+70));solid(p,C,P.dw/2,Math.max(z0,zIn),Lt+85,'steel');
  p=part(C,'range',AN(P.dw/2+.1,Math.max(z0+2,R.whipDeep+5)));solid(p,C,P.dw/2+.05,Math.max(z0,R.whipDeep),Math.max(z0,zIn),'ghost');
  if(st.hs){p=part(C,'shrink',HA(z0+45,rp+1));shrink(p,[[z0,rp],[Lt-6,rp],[Lt-1.5,lugR],[Lt+3,lugR],[Lt+5,7]]);}
  applyAll();if(!moved)frame(true);
}
function applyEx(){parts.forEach(pg=>{const e=(EX[pg.userData.win]||{})[pg.userData.id]||[0,0];pg.position.set(e[0]*st.ex,e[1]*st.ex,0);});}
function applyHi(){const id=st.hi;parts.forEach(pg=>{const on=!id||pg.userData.id===id;Object.values(pg.userData.m||{}).forEach(m=>{if(on){m.transparent=m.userData.tr;m.opacity=m.userData.op;m.depthWrite=!m.userData.tr;}else{m.transparent=true;m.opacity=Math.min(m.userData.op,.1);m.depthWrite=false;}m.emissive=new THREE.Color(id&&on?0x2a4a6a:0);m.needsUpdate=true;});});
  document.querySelectorAll('#m3list li').forEach(li=>li.classList.toggle('on',li.dataset.id===id));document.querySelectorAll('.m3-badge').forEach(b=>b.classList.toggle('on',b.dataset.id===id));}
const setHi=id=>{if(st.hi!==id){st.hi=id;applyHi();}};
const list=document.getElementById('m3list'),labels=document.getElementById('m3labels'),lines=document.getElementById('m3lines');let nums={},badges=[],caps=[];
function applyAll(){applyEx();
  const ids=new Set(parts.map(p=>p.userData.id));list.innerHTML='';nums={};
  ORDER.filter(i=>ids.has(i)).forEach((id,i)=>{nums[id]=i+1;const li=document.createElement('li');li.dataset.id=id;li.innerHTML=`<span class="n">${i+1}</span><span></span>`;li.lastChild.textContent=NAMES[id];li.addEventListener('mouseenter',()=>setHi(id));li.addEventListener('mouseleave',()=>setHi(null));list.appendChild(li);});
  labels.innerHTML='';lines.innerHTML='';badges=[];caps=[];
  parts.forEach(pg=>{if(!pg.userData.anchor)return;const id=pg.userData.id;const b=document.createElement('div');b.className='m3-badge';b.dataset.id=id;b.textContent=nums[id];b.addEventListener('mouseenter',()=>setHi(id));b.addEventListener('mouseleave',()=>setHi(null));labels.appendChild(b);const ln=document.createElementNS('http://www.w3.org/2000/svg','line');lines.appendChild(ln);badges.push({pg,b,ln});});
  wins.forEach(w=>{const d=document.createElement('div');d.className='m3-cap';d.textContent=w.title;labels.appendChild(d);caps.push({w,d});});
  applyHi();}
const tmp=new THREE.Vector3();
function proj(v){tmp.copy(v).project(camera);const r=renderer.domElement.getBoundingClientRect();return[(tmp.x+1)/2*r.width,(1-tmp.y)/2*r.height,tmp.z];}
function updLabels(){const show=st.labels;labels.style.display=show?'':'none';lines.style.display=show?'':'none';if(!show)return;const placed=[];
  badges.forEach(({pg,b,ln})=>{const [x,y,z]=proj(pg.localToWorld(pg.userData.anchor.clone()));if(z>1){b.style.display='none';return;}let bx=x+30,by=y;for(let k=0;k<8;k++){if(placed.some(q=>Math.abs(q[0]-bx)<24&&Math.abs(q[1]-by)<22))by+=22;else break;}placed.push([bx,by]);b.style.display='';b.style.left=bx+'px';b.style.top=by+'px';ln.setAttribute('x1',x);ln.setAttribute('y1',y);ln.setAttribute('x2',bx-10);ln.setAttribute('y2',by);});
  caps.forEach(({w,d})=>{const v=new THREE.Vector3(0,w.z0-10-(w.key==='A'?44:0)*st.ex,0);w.g.localToWorld(v);const [x,y]=proj(v);d.style.left=x+'px';d.style.top=(y+6)+'px';});}
let moved=false;controls.addEventListener('start',()=>{moved=true;});
function frame(){const box=new THREE.Box3();wins.forEach(w=>{const h=(w.z1-w.z0)/2;box.expandByPoint(new THREE.Vector3(w.x-24,-h-34,-12));box.expandByPoint(new THREE.Vector3(w.x+42,h+8,12));});if(box.isEmpty())return;
  const c=box.getCenter(new THREE.Vector3()),s=box.getSize(new THREE.Vector3()),f=Math.tan(camera.fov*PI/360);const d=Math.max(s.y/(2*f),s.x/(2*f*(camera.aspect||1.5)))*1.1+20;
  camera.position.copy(c.clone().add(new THREE.Vector3(.7,.3,.65).normalize().multiplyScalar(d)));controls.target.copy(c);controls.update();}
document.getElementById('m3ex').addEventListener('input',e=>{st.ex=+e.target.value;applyEx();});
document.getElementById('m3cut').addEventListener('change',e=>{st.cut=e.target.checked;build();});
document.getElementById('m3hs').addEventListener('change',e=>{st.hs=e.target.checked;build();});
document.getElementById('m3lab').addEventListener('change',e=>{st.labels=e.target.checked;});
let T=null;window.addEventListener('ham:update',()=>{clearTimeout(T);T=setTimeout(build,150);});
function resize(){const w=host.clientWidth,h=host.clientHeight;if(!w||!h)return;renderer.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix();if(!moved)frame();}
new ResizeObserver(resize).observe(host);
let vis=true;try{new IntersectionObserver(es=>{vis=es[0].isIntersecting;}).observe(host);}catch(e){}
(function loop(){requestAnimationFrame(loop);if(!vis)return;controls.update();renderer.render(scene,camera);updLabels();})();
build();resize();
})();
