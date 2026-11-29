import { PAL, clamp, seg, eo, eio, lerp, ellipse, rect, rrect, spline, shape, ink, plane, star, sparkle, rays, paperFinish, setClock, twos, TAU } from './engine/toon.js';
import { drawHand } from './engine/chars.js';

const wideMode = new URLSearchParams(location.search).get('wide') === '1';
const W = wideMode ? 1920 : 1080, H = wideMode ? 1080 : 1920;
const canvas = document.querySelector('#c'), ctx = canvas.getContext('2d');
canvas.width = W; canvas.height = H;
const timeline = await fetch('./timeline.json').then(r => r.json());
const pack = new Image(), logo = new Image();
pack.src = './assets/triva-thai-tea.png'; logo.src = './assets/triva-logo.png';
await Promise.all([pack.decode(), logo.decode(), document.fonts.load('600 48px "Noto Thai"')]);
window.DUR = timeline.duration;
window.EV = timeline.hits.map(t => ({ t, type: 'hit' }));
window.READY = true;

const inkCol = '#2B2420', cream = '#F4EAD5', brown = '#62412E', coral = '#E4613F', teal = '#00AFA3', gold = '#E8B43A';
const captions = timeline.voice;
const sections = timeline.sections;
const modelMode = new URLSearchParams(location.search).get('mode') === 'model';
const font = (weight, size) => `${weight} ${size}px "Noto Thai", Thonburi, sans-serif`;
const txt = (s, x, y, size, color = inkCol, weight = 700, align = 'center', maxWidth = 900) => {
  ctx.save(); ctx.font = font(weight, size); ctx.textAlign = align; ctx.textBaseline = 'middle';
  const lines = wrapThai(s, maxWidth, size, weight); const step = size * 1.22; const y0 = y - (lines.length - 1) * step / 2;
  for (let i=0;i<lines.length;i++) {
    const yy = y0 + i * step;
    ctx.lineJoin = 'round'; ctx.lineWidth = Math.max(2, size * .055); ctx.strokeStyle = cream; ctx.strokeText(lines[i], x, yy, maxWidth);
    ctx.fillStyle = color; ctx.fillText(lines[i], x, yy, maxWidth);
  }
  ctx.restore();
};
function wrapThai(s, maxWidth, size, weight) {
  ctx.save(); ctx.font = font(weight, size); const words = s.split(/\s+/); const lines=[]; let line='';
  for (const word of words) { const test = line ? `${line} ${word}` : word; if (line && ctx.measureText(test).width > maxWidth) { lines.push(line); line=word; } else line=test; }
  if (line) lines.push(line); ctx.restore(); return lines;
}
function local(t,a,b){ return clamp((t-a)/(b-a)); }
function ease(t,a,b){ return eo(local(t,a,b)); }
function currentSection(t){ return sections.find(s => t >= s.start && t < s.end) || sections[sections.length-1]; }

function drawBG(t, scene) {
  ctx.fillStyle = scene.ground; ctx.fillRect(0,0,W,H);
  const floor = scene.id === 'hero' ? '#E6D8BC' : '#D4C29F';
  // One quiet floor band and a broken horizon, as a printed colour plane.
  plane(ctx, rect(0,1435,W,485), floor, { grain: .2 });
  ink(ctx, [[0,1438],[138,1436],[262,1440],[384,1436],[516,1439],[640,1437],[760,1440],[900,1435],[1080,1438]], 4, { seed: 5, breaks: .17, taper:false });
  star(ctx, 108, 285, 28, { fill: '#F3D37F', line: 0, grain: .15, seed: 11 });
  sparkle(ctx, 930, 368, 23, { fill: cream, seed: 12 });
  if (scene.id === 'hero') {
    rays(ctx, 540, 930, 32, 680, '#E8B43A', { inner: 260, alpha: .12, rot: -Math.PI/2 });
  }
}
function drawCaption(t) {
  const c = captions.find(v => t >= v.start && t < v.start + v.duration);
  if (!c) return;
  const alpha = Math.min(1, local(t,c.start,c.start+.12), local(c.start+c.duration-t,0,.12));
  ctx.save(); ctx.globalAlpha = clamp(alpha); const y=1655, h=156;
  shape(ctx, rrect(52,y-h/2,976,h,28,8), { fill: cream, line: 5, seed: 77, breaks: .12, grain: .16, shade:[{pts:rect(64,y-h/2+10,976,h),color:'#7B4B2E',alpha:.16}] });
  txt(c.caption || c.text,540,y,43,inkCol,700,'center',900);
  ctx.restore();
}
function drawHeader(title, kicker='') {
  ctx.save();
  if (kicker) txt(kicker,540,174,30,coral,700,'center',900);
  shape(ctx,rrect(95,222,890,118,24,8),{fill:cream,line:4,seed:13,grain:.12,breaks:.15});
  txt(title,540,281,56,inkCol,750,'center',820);
  ctx.restore();
}
function drawPack(x,y,w,alpha=1) {
  const h=w*468/431;
  ctx.save(); ctx.globalAlpha=alpha;
  ctx.globalAlpha*=.18; shape(ctx,ellipse(x+w*.52,y+h*.98,w*.5,24,48),{fill:inkCol,line:0,grain:0,off:[0,0]}); ctx.globalAlpha=alpha;
  ctx.drawImage(pack,x-w/2,y-h/2,w,h); ctx.restore();
}
function drawLogo(x,y,w) {
  const h=w*logo.height/logo.width; ctx.drawImage(logo,x-w/2,y-h/2,w,h);
}
function drawCup(x,y,s=1, level=.72, steam=true) {
  ctx.save(); ctx.translate(x,y); ctx.scale(s,s);
  // woven coaster
  shape(ctx,ellipse(0,110,150,32,40),{fill:'#C9955D',line:4,seed:31,grain:.2,breaks:.15});
  for(let i=-2;i<=2;i++) ink(ctx,[[-115,110+i*9],[115,110+i*9]],3,{seed:33+i,color:'#A2713F',taper:false,breaks:.1});
  // clear glass represented with a warm paper silhouette and tea fill
  const topY=-145, bottomY=94, cupW=205;
  shape(ctx,spline([[-cupW/2,topY],[cupW/2,topY],[cupW*.42,bottomY],[-cupW*.42,bottomY]],true,8),{fill:'#FBF6EA',line:6,seed:34,grain:.05,breaks:.16});
  const teaTop=bottomY-(bottomY-topY)*level;
  shape(ctx,spline([[-cupW*.39,teaTop],[cupW*.39,teaTop],[cupW*.36,bottomY-5],[-cupW*.36,bottomY-5]],true,8),{fill:'#D87632',line:0,seed:35,grain:.12});
  shape(ctx,ellipse(0,teaTop+3,cupW*.38,19,32),{fill:'#E99947',line:3,seed:36,grain:.08,breaks:.16});
  ink(ctx,[[cupW*.39,-124],[cupW*.33,69]],4,{seed:37,color:cream,alpha:.8});
  // ice cubes
  for (const [ix,iy,r] of [[-45,teaTop+35,20],[34,teaTop+71,16],[48,teaTop+23,13]]) {
    shape(ctx,rrect(ix-r,iy-r,r*2,r*1.55,6,4),{fill:'#F3D37F',line:2.5,seed:40+ix,grain:.05,breaks:.18,alpha:.8});
  }
  shape(ctx,ellipse(0,topY, cupW/2,21,40),{fill:'#EFC78E',line:5,seed:41,grain:.08,breaks:.18});
  if (steam) for (let i=0;i<2;i++) {
    const x0=-36+i*60, wave=Math.sin(twos(window.__t||0)*3+i)*8;
    ink(ctx,spline([[x0,topY-15],[x0+wave,topY-55],[x0-10+wave,topY-91],[x0+5,topY-126]],false,8),4,{seed:42+i,color:'#FBF6EA',breaks:.22});
  }
  ctx.restore();
}
function drawPot(x,y,s=1) {
  ctx.save(); ctx.translate(x,y); ctx.scale(s,s);
  shape(ctx,ellipse(0,36,132,40,40),{fill:'#A2713F',line:6,seed:52,grain:.2,breaks:.15});
  shape(ctx,rrect(-120,-80,240,135,24,8),{fill:'#C9955D',line:6,seed:53,grain:.2,breaks:.14});
  shape(ctx,ellipse(0,-80,122,24,40),{fill:'#DDB47F',line:5,seed:54,grain:.12,breaks:.15});
  shape(ctx,rrect(-26,-128,52,24,10,6),{fill:'#7B4B2E',line:4,seed:55,grain:.12});
  ink(ctx,[[100,-44],[155,-62],[170,-42],[152,-8],[120,-2]],7,{seed:56,color:'#62412E'});
  for(let i=0;i<3;i++) ink(ctx,spline([[i*18-18,-144],[i*18-34,-178],[i*18-8,-205],[i*18-22,-233]],false,8),5,{seed:57+i,color:cream,breaks:.2});
  ctx.restore();
}
function drawSpoon(x,y,angle=0) {
  ctx.save(); ctx.translate(x,y); ctx.rotate(angle);
  shape(ctx,rrect(-110,-12,165,24,12,5),{fill:'#DDB47F',line:4,seed:61,grain:.12,breaks:.15});
  shape(ctx,ellipse(72,0,44,28,24),{fill:'#E8B43A',line:4,seed:62,grain:.1,breaks:.15});
  shape(ctx,ellipse(76,-6,27,14,20),{fill:'#7B4B2E',line:0,seed:63,grain:.08});
  ctx.restore();
}
function drawHost(t, mood='neutral', gesture='open', x=520, y=1445, scale=.78) {
  ctx.save(); ctx.translate(x,y); ctx.scale(scale,scale);
  const bob = twos(t)*5;
  // Held geometric body; only hands, eyes and mouth change pose.
  shape(ctx,spline([[-104,-722],[-132,-680],[-120,-394],[-94,-352],[96,-352],[120,-396],[134,-680],[104,-722]],true,7),{fill:coral,line:5,seed:71,grain:.2,breaks:.16,shade:[{pts:[[26,-712],[122,-680],[110,-388],[30,-378]],color:'#B8452B',alpha:.28}]});
  shape(ctx,rrect(-45,-766,90,84,20,7),{fill:PAL.skin,line:4,seed:72,grain:.1,breaks:.12});
  // legs and shoes
  shape(ctx,spline([[-94,-378],[-8,-378],[-18,-30],[-78,-30]],true,7),{fill:'#3B4766',line:5,seed:73,grain:.18,breaks:.16});
  shape(ctx,spline([[6,-378],[96,-378],[82,-30],[22,-30]],true,7),{fill:'#3B4766',line:5,seed:74,grain:.18,breaks:.16});
  shape(ctx,rrect(-102,-38,120,40,18,6),{fill:inkCol,line:2,seed:75,grain:.04});
  shape(ctx,rrect(12,-38,120,40,18,6),{fill:inkCol,line:2,seed:76,grain:.04});
  // head, integrated nose silhouette
  const facePts=spline([[-112,-954],[-132,-900],[-122,-834],[-92,-786],[-35,-760],[40,-762],[91,-792],[120,-828],[150,-844],[120,-866],[114,-916],[80,-962],[18,-986],[-53,-980]],true,8);
  shape(ctx,facePts,{fill:PAL.skin,line:5,seed:77,grain:.15,breaks:.14});
  shape(ctx,spline([[-126,-927],[-118,-978],[-74,-1011],[-6,-1019],[61,-1001],[112,-958],[66,-966],[10,-950],[-42,-956],[-84,-930]],true,7),{fill:PAL.hair,line:0,seed:78,grain:.2});
  for(const ex of [-42,28]) {
    if(mood==='happy') ink(ctx,[[ex-11,-881],[ex,-892],[ex+12,-880]],5,{seed:80+ex,taper:false});
    else { shape(ctx,ellipse(ex,-882,8,mood==='wow'?13:10,18),{fill:inkCol,line:0,seed:81+ex,grain:0,off:[0,0]}); shape(ctx,ellipse(ex+2,-886,2.5,3,8),{fill:cream,line:0,seed:82+ex,grain:0,off:[0,0]}); }
  }
  ink(ctx,[[12,-855],[8,-834],[25,-830]],3.4,{seed:83});
  if(mood==='happy') shape(ctx,spline([[-2,-805],[18,-810],[44,-804],[38,-789],[20,-784],[4,-791]],true,6),{fill:'#B8452B',line:3,seed:84,grain:0,breaks:0});
  else if(mood==='wow') shape(ctx,ellipse(14,-802,10,15,16),{fill:'#B8452B',line:3,seed:85,grain:0,breaks:0});
  else ink(ctx,[[-4,-799],[20,-797],[38,-801]],4,{seed:86,taper:false});
  // sleeve arms: anticipation and follow-through shift on twos.
  const ph=Math.sin(twos(t)*Math.PI*1.3)*18;
  let hands = gesture==='point' ? [[-144,-534,2.7,'point'],[250+ph,-450,-.25,'open']] : gesture==='sip' ? [[-200,-465,.1,'open'],[205+ph,-645,-1.0,'grip']] : gesture==='present' ? [[-260,-535,2.9,'open'],[248+ph,-525,.15,'open']] : [[-220,-498,2.8,'open'],[220+ph,-492,.25,'open']];
  const shoulders=[[-107,-684],[107,-684]];
  hands.forEach((h,i)=>{
    const [wx,wy,ang,kind]=h, sh=shoulders[i], elbow=[(sh[0]+wx)*.53+(i?12:-12), (sh[1]+wy)*.5-16];
    const p=spline([sh,elbow,[wx,wy]],false,7);
    ink(ctx,p,58,{seed:90+i,taper:false,wob:.12,breaks:.1});
    ink(ctx,p.map(([a,b])=>[a+(i?3:-3),b-2]),42,{seed:92+i,taper:false,wob:.06,color:coral});
    drawHand(ctx,wx,wy,ang,kind,i?1:-1,1.45,PAL.skin);
  });
  // small color pin, not a logo
  star(ctx,0,-665,18,{fill:gold,line:0,seed:96});
  ctx.restore();
}
function drawLeaf(cx,cy,s,rot=0,color='#7E8538') {
  ctx.save(); ctx.translate(cx,cy);ctx.rotate(rot);ctx.scale(s,s);
  shape(ctx,spline([[-84,0],[-40,-34],[18,-38],[88,0],[25,36],[-42,32]],true,8),{fill:color,line:4,seed:110,grain:.2,breaks:.14});
  ink(ctx,[[-74,0],[78,0]],3,{seed:111,color:'#F4EAD5',taper:false});
  ctx.restore();
}
function drawScent(cx,cy) {
  for(let i=0;i<3;i++) ink(ctx,spline([[cx+i*34,cy+90],[cx-20+i*34,cy+42],[cx+26+i*34,cy-8],[cx+5+i*34,cy-62]],false,8),5,{seed:113+i,color:'#D87632',breaks:.18});
  sparkle(ctx,cx+100,cy-54,24,{fill:cream,seed:118});
}
function drawHero(t) {
  drawHeader('TRIVA ชาไทยสำเร็จรูป','พักสักแก้ว');
  rays(ctx,700,1010,32,410,'#E8B43A',{inner:170,alpha:.22,rot:-Math.PI/2});
  drawCup(280,1235,.82,.72,false);
  const p=seg(t,25.4,26.2); drawPack(710,965,560*lerp(.9,1,p));
  drawLogo(540,1390,270);
  shape(ctx,rrect(175,1482,730,84,22,7),{fill:'#00AFA3',line:4,seed:130,grain:.12,breaks:.12});
  txt('100 กรัม · พร้อมชงแล้ววันนี้',540,1524,39,cream,700,'center',680);
}
function drawModelSheet() {
  ctx.fillStyle=cream; ctx.fillRect(0,0,W,H); setClock(0);
  txt('TRIVA HOST · MODEL SHEET',540,220,54,inkCol,700,'center',960);
  ink(ctx,[[100,300],[980,300]],4,{seed:171,breaks:.16,taper:false});
  const xs=[155,410,670,925], moods=['neutral','happy','wow','happy'], gestures=['open','present','point','sip'], labels=['NEUTRAL','HAPPY','SURPRISED','PRESENTING'];
  for(let i=0;i<xs.length;i++) {
    drawHost(3+i*.6,moods[i],gestures[i],xs[i],1180,.34);
    txt(labels[i],xs[i],1245,26,inkCol,700,'center',220);
  }
  txt('PALETTE',540,1420,32,inkCol,700,'center',400);
  const colors=[['PAPER',cream],['INK',inkCol],['PRESENTER',coral],['TRIVA',teal],['TEA', '#D87632'],['ACCENT',gold]];
  colors.forEach(([label,col],i)=>{
    const x=110+i*172;
    shape(ctx,rrect(x,1480,130,105,16,6),{fill:col,line:4,seed:180+i,grain:.12,breaks:.12});
    txt(label,x+65,1615,20,inkCol,700,'center',150);
  });
  txt('Held body · animated hands and expressions · four-color print logic',540,1760,26,inkCol,600,'center',970);
}
function drawBGWide(scene) {
  ctx.fillStyle=scene.ground; ctx.fillRect(0,0,W,H);
  plane(ctx,rect(0,780,W,300),scene.id==='hero'?'#E6D8BC':'#D4C29F',{grain:.2});
  ink(ctx,[[0,781],[260,778],[510,782],[760,779],[1010,782],[1280,778],[1530,782],[1760,779],[1920,781]],4,{seed:205,breaks:.17,taper:false});
  star(ctx,180,290,30,{fill:'#F3D37F',line:0,grain:.15,seed:206});
  sparkle(ctx,1740,300,24,{fill:cream,seed:207});
}
function drawHeaderWide(title,kicker='') {
  if(kicker) txt(kicker,960,35,28,coral,700,'center',1600);
  shape(ctx,rrect(190,66,1540,112,24,8),{fill:cream,line:4,seed:208,grain:.12,breaks:.15});
  txt(title,960,121,54,inkCol,750,'center',1460);
}
function drawCaptionWide(t) {
  const c=captions.find(v=>t>=v.start&&t<v.start+v.duration); if(!c)return;
  const alpha=Math.min(1,local(t,c.start,c.start+.12),local(c.start+c.duration-t,0,.12));
  ctx.save();ctx.globalAlpha=clamp(alpha);
  shape(ctx,rrect(150,934,1620,100,24,7),{fill:cream,line:4,seed:209,grain:.14,breaks:.12,shade:[{pts:rect(160,944,1620,100),color:'#7B4B2E',alpha:.14}]});
  txt(c.caption||c.text,960,984,37,inkCol,700,'center',1500);ctx.restore();
}
function drawHeroWide(t) {
  drawHeaderWide('TRIVA ชาไทยสำเร็จรูป','พักสักแก้ว');
  rays(ctx,1320,520,32,360,'#E8B43A',{inner:150,alpha:.21,rot:-Math.PI/2});
  drawCup(530,670,.83,.72,false);
  const p=seg(t,25.4,26.2);drawPack(1320,520,460*lerp(.9,1,p));
  drawLogo(960,715,245);
  shape(ctx,rrect(680,844,560,70,18,6),{fill:teal,line:4,seed:210,grain:.12,breaks:.12});
  txt('100 กรัม · พร้อมชงแล้ววันนี้',960,879,34,cream,700,'center',520);
}
function drawWideFrame(t) {
  window.__t=t;setClock(t);ctx.clearRect(0,0,W,H);
  const sc=currentSection(t);drawBGWide(sc);
  const push=1.006+.012*Math.sin(Math.PI*clamp((t-sc.start)/(sc.end-sc.start)));
  ctx.save();ctx.translate(W/2,H/2);ctx.scale(push,push);ctx.translate(-W/2,-H/2);
  if(sc.id==='fussy-morning') {
    drawHeaderWide('ชาไทย...แต่ขอชงง่ายหน่อย','ช่วงพักของเรา');drawPot(545,620,.66);drawHost(t,'focus','present',1190,800,.56);
    if(t>1.5){star(ctx,1490,350,48,{fill:'#F3D37F',line:4,seed:211});txt('อืม...',1490,350,32,inkCol,700);}
  } else if(sc.id==='reveal') {
    drawHeaderWide('เจอแล้ว! TRIVA','ชาไทยสำเร็จรูป');drawHost(t,'wow','point',565,806,.53);drawPack(1320,500,345);
    shape(ctx,rrect(1140,700,250,88,20,6),{fill:cream,line:4,seed:212,grain:.12});txt('2 กรัม',1265,744,48,coral,700);
  } else if(sc.id==='scoop') {
    drawHeaderWide('ชงง่าย ไม่ต้องต้มใบชา','เริ่มต้นแค่สองกรัม');drawHost(t,'neutral','point',500,806,.51);drawPack(1450,510,320);drawSpoon(900,700,-.16);drawLeaf(310,500,.53,-.24);
    for(let i=0;i<5;i++)sparkle(ctx,1060+i*25,685-i*8,9,{fill:'#F3D37F',seed:213+i});
  } else if(sc.id==='stir') {
    drawHeaderWide('คนเบาๆ ให้เข้ากัน','หอมวนิลลาอ่อนๆ');drawCup(960,665,1.55,.75,false);
    const a=local(t,11.2,14.1)*TAU*2;ink(ctx,spline([[580,650],[700,475],[960+260*Math.cos(a),570+135*Math.sin(a)],[1220,560],[1340,690]],false,10),10,{seed:220,color:'#D87632',upto:local(t,11.15,13.7),breaks:.13});
    rays(ctx,960,600,26,280,'#E8B43A',{inner:145,alpha:.16,rot:-a});
  } else if(sc.id==='sip') {
    drawHeaderWide('พักจิบชาไทยสักแก้ว','เข้มข้น หอม ละมุน');drawHost(t,'happy','sip',650,806,.55);drawCup(1320,650,1.0,.72,false);
    sparkle(ctx,1400,390,32,{fill:cream,seed:221});star(ctx,440,520,25,{fill:'#E8B43A',seed:222,line:0});
  } else if(sc.id==='origin-aroma') {
    drawHeaderWide('ชงง่าย ไม่ต้องต้มใบชา','พักจิบสบายๆ');drawHost(t,'happy','present',690,806,.55);drawCup(1350,660,.97,.72,false);
  } else if(sc.id==='ease') {
    drawHeaderWide('เข้มข้น หอม ละมุน','สไตล์ชาไทยแท้ๆ');drawLeaf(700,530,.76,-.24);drawScent(1050,470);drawCup(820,670,.96,.78,false);drawPack(1410,535,335);
  } else drawHeroWide(t);
  const turn=sections.slice(1).map(s=>s.start).find(v=>t>v-.16&&t<v+.16);
  if(turn!==undefined){const p=local(t,turn-.16,turn+.16);ctx.save();ctx.globalAlpha=.65*(1-p);shape(ctx,ellipse(960,540,160+430*p,160+430*p,72),{fill:cream,line:10,seed:223,grain:.1,breaks:.1});ctx.restore();}
  ctx.restore();drawCaptionWide(t);paperFinish(ctx,W,H,.11);
}
function drawFrame(t) {
  if(modelMode) { drawModelSheet(); return; }
  window.__t=t; setClock(t); ctx.clearRect(0,0,W,H);
  const sc=currentSection(t); drawBG(t,sc);
  const push=1.012 + 0.012*Math.sin(Math.PI*clamp((t-sc.start)/(sc.end-sc.start)));
  ctx.save(); ctx.translate(W/2,H/2); ctx.scale(push,push); ctx.translate(-W/2,-H/2);
  if (sc.id==='fussy-morning') {
    drawHeader('ชาไทย...แต่ขอชงง่ายหน่อย','ช่วงพักของเรา'); drawPot(290,1240,.82); drawHost(t,'focus','present',720,1470,.70);
    if(t>1.5) { star(ctx,842,588,56,{fill:'#F3D37F',line:4,seed:140}); txt('อืม...',842,589,36,inkCol,700); }
  } else if(sc.id==='reveal') {
    drawHeader('เจอแล้ว! TRIVA','ชาไทยสำเร็จรูป'); drawHost(t,'wow','point',302,1450,.62); drawPack(718,950,390); 
    shape(ctx,rrect(600,1240,238,102,24,6),{fill:cream,line:4,seed:141,grain:.14}); txt('2 กรัม',720,1290,52,coral,700);
  } else if(sc.id==='scoop') {
    drawHeader('ชงง่าย ไม่ต้องต้มใบชา','เริ่มต้นแค่สองกรัม'); drawPack(785,930,400); drawHost(t,'neutral','point',320,1480,.60); drawSpoon(520,1370,-.16); drawLeaf(230,890,.52,-.24);
    for(let i=0;i<5;i++) sparkle(ctx,605+i*26,1280-i*9,10,{fill:'#F3D37F',seed:145+i});
  } else if(sc.id==='stir') {
    drawHeader('คนเบาๆ ให้เข้ากัน','หอมวนิลลาอ่อนๆ'); drawCup(540,1140,1.38,.75,false);
    const a=local(t,11.2,14.1)*TAU*2; ink(ctx,spline([[250,1110],[340,980],[540+180*Math.cos(a),1050+95*Math.sin(a)],[750,1050],[850,1170]],false,10),10,{seed:151,color:'#D87632',upto:local(t,11.15,13.7),breaks:.13});
    rays(ctx,540,1090,26,300,'#E8B43A',{inner:170,alpha:.18,rot:-a});
  } else if(sc.id==='sip') {
    drawHeader('พักจิบชาไทยสักแก้ว','เข้มข้น หอม ละมุน'); drawHost(t,'happy','sip',405,1480,.70); drawCup(760,1190,.94,.72,false);
    sparkle(ctx,826,876,35,{fill:cream,seed:157}); star(ctx,264,1020,26,{fill:'#E8B43A',seed:158,line:0});
  } else if(sc.id==='origin-aroma') {
    drawHeader('ชงง่าย ไม่ต้องต้มใบชา','พักจิบสบายๆ'); drawHost(t,'happy','present',380,1480,.66); drawCup(760,1255,.86,.72,false);
  } else if(sc.id==='ease') {
    drawHeader('เข้มข้น หอม ละมุน','สไตล์ชาไทยแท้ๆ'); drawLeaf(340,1075,.84,-.24); drawScent(700,990); drawCup(440,1280,.88,.78,false); drawPack(760,1055,410);
  } else {
    drawHero(t);
  }
  // Circle stamp on section turns; one native circular transition, then a clean hold.
  const turns=[3.56,7.22,10.88,14.54,18.20,21.86,25.52];
  const turn=turns.find(v=>t>v-.18&&t<v+.18);
  if(turn!==undefined) {
    const p=local(t,turn-.18,turn+.18);
    ctx.save(); ctx.globalAlpha=.72*(1-p); shape(ctx,ellipse(540,980,190+500*p,190+500*p,72),{fill:cream,line:12,seed:160,grain:.1,breaks:.1}); ctx.restore();
  }
  ctx.restore();
  if(t<29.3) drawCaption(t);
  paperFinish(ctx,W,H,.11);
}

window.render = wideMode ? drawWideFrame : drawFrame;
window.TEXTS = t => {
  if(wideMode) {
    const s=currentSection(t),c=captions.find(v=>t>=v.start&&t<v.start+v.duration),out=[];
    const titles={
      'fussy-morning':'ชาไทย...แต่ขอชงง่ายหน่อย','reveal':'เจอแล้ว! TRIVA','scoop':'ชงง่าย ไม่ต้องต้มใบชา',
      'stir':'คนเบาๆ ให้เข้ากัน','sip':'พักจิบชาไทยสักแก้ว','origin-aroma':'ชงง่าย ไม่ต้องต้มใบชา',
      'ease':'เข้มข้น หอม ละมุน','hero':'TRIVA ชาไทยสำเร็จรูป'
    };
    out.push({id:'wide-title',text:titles[s.id],x0:190,y0:66,x1:1730,y1:178});
    if(s.id==='hero')out.push({id:'wide-cta',text:'100 กรัม · พร้อมชงแล้ววันนี้',x0:680,y0:844,x1:1240,y1:914});
    if(c)out.push({id:'wide-caption-'+c.file,text:c.caption||c.text,x0:150,y0:934,x1:1770,y1:1034});
    return out;
  }
  const out=[]; const s=currentSection(t);
  const c=captions.find(v=>t>=v.start&&t<v.start+v.duration);
  if(s.id==='hero') { out.push({id:'hero-title',text:'TRIVA ชาไทยสำเร็จรูป',x0:70,y0:220,x1:1010,y1:345}); if(t>=25.52) out.push({id:'hero-cta',text:'100 กรัม · พร้อมชงแล้ววันนี้',x0:175,y0:1482,x1:905,y1:1566}); }
  else if(s.id==='fussy-morning') out.push({id:'opening-title',text:'ชาไทย...แต่ขอชงง่ายหน่อย',x0:95,y0:222,x1:985,y1:340});
  else if(s.id==='reveal') out.push({id:'reveal-title',text:'เจอแล้ว! TRIVA',x0:95,y0:222,x1:985,y1:340});
  else if(s.id==='scoop') out.push({id:'scoop-title',text:'ชงง่าย ไม่ต้องต้มใบชา',x0:95,y0:222,x1:985,y1:340});
  else if(s.id==='stir') out.push({id:'stir-title',text:'คนเบาๆ ให้เข้ากัน',x0:95,y0:222,x1:985,y1:340});
  else if(s.id==='sip') out.push({id:'sip-title',text:'พักจิบชาไทยสักแก้ว',x0:95,y0:222,x1:985,y1:340});
  else if(s.id==='origin-aroma') out.push({id:'origin-title',text:'ชงง่าย ไม่ต้องต้มใบชา',x0:95,y0:222,x1:985,y1:340});
  else if(s.id==='ease') out.push({id:'ease-title',text:'เข้มข้น หอม ละมุน',x0:95,y0:222,x1:985,y1:340});
  if(c) out.push({id:'caption-'+c.file,text:c.caption||c.text,x0:52,y0:1577,x1:1028,y1:1733});
  return out;
};
drawFrame(0);
