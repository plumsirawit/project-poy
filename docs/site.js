'use strict';
const el = id => document.getElementById(id);
const labels = [...document.querySelectorAll('[data-en]')].map(node => [node, node.textContent]);
let english = new URLSearchParams(location.search).get('lang') === 'en';
let mode = 0, choice = 0;
const t = (th, en) => english ? en : th;
const rect = (x,y,w,h,fill,r=6) =>
  `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${fill}"/>`;
const textAt = (x,y,s) =>
  `<text x="${x}" y="${y}" text-anchor="middle" font-family="sans-serif" font-size="17" fill="#174843">${s}</text>`;
const teal='#248776', orange='#d77d38', dark='#23464d', red='#ba4526';

function clearance() {
  // The external fixture from E00, in mm. The walls are 240 mm apart.
  const [x,a,s,g]=[[0,0,0,0],[10,0,0,0],[10,3,2,2]][choice];
  const angle=a*Math.PI/180;
  const gap=120-s-x-(100+g)*Math.cos(angle)-150*Math.sin(angle);
  const u=0.58;
  const shape=rect(200-(120-s)*u-22,12,22,188,dark)+rect(200+(120-s)*u,12,22,188,dark)+
    `<g transform="translate(${200+x*u} 106) rotate(${a})">`+
    rect(-(100+g)*u,-150*u,2*(100+g)*u,300*u,gap<0?orange:teal,0)+'</g>'+
    (gap<0?'<circle cx="269" cy="22" r="16" stroke="#ac3f29" fill="none" stroke-width="4"/>':'')+
    textAt(200,224,t('มองจากด้านบน','View from above'));
  return {
    q:t('ถ้าชิ้นส่วนเอียง จะยังใส่ได้ไหม','Will the part still fit if it tilts?'),
    intro:t('ชิ้นตรงกลางต้องผ่านระหว่างขอบสีเข้ม ลองขยับชิ้นส่วน แล้วเพิ่มความเอียงและความคลาดเคลื่อนของขนาด','The middle piece must fit between the two dark edges. Try shifting it, then add tilt and size errors.'),
    options:[t('ตรงกลาง','Centered'),t('ขยับ','Shift'),t('หลายปัจจัย','Combined')],
    value:gap<0?t('ซ้อนทับกัน 1.71 มม.','1.71 mm overlap'):t('เหลือช่องว่าง '+gap+' มม.',gap+' mm clear'),
    meaning:gap<0?t('เมื่อเกิดพร้อมกัน ชิ้นส่วนจะชนขอบ แม้ทดสอบแต่ละอย่างแยกกันแล้วผ่าน','The piece hits the edge when errors combine, even though each error passed on its own.'):t('ตัวเลขแสดงช่องว่างด้านที่แคบที่สุด ลองเลือก “หลายปัจจัย” เพื่อดูว่าชิ้นส่วนชนกันได้อย่างไร','This is the narrowest gap. Choose Combined to see where contact occurs.'),
    warn:gap<0,shape};
}
function sensor() {
  const slipped=choice>0, active=choice===2;
  const shape=rect(32,60,130,68,dark)+rect(144,78,63,32,dark)+
    rect(slipped?229:178,46,103,96,teal)+
    rect(180,78,slipped?0:27,32,dark,0)+
    `<circle cx="60" cy="94" r="12" fill="#b0ecc9"/>`+
    (active?'<path d="M235 164H310L298 152M310 164L298 176" fill="none" stroke="#ba4526" stroke-width="6"/>':'')+
    textAt(200,212,t('ค่าที่บันทึกไว้ · เชื่อมอยู่','Stored reading · engaged'));
  return {q:t('เซนเซอร์วัดถูกแล้ว พลาดได้ไหม','Can an accurate reading go stale?'),
    intro:t('ลองตามเหตุการณ์ทีละขั้น ไฟเขียวแสดงค่าที่บันทึกไว้ตอนแรก','Follow the sequence. The green light shows what the sensor recorded at the start.'),
    options:[t('วัดค่า','Read'),t('เลื่อนหลุด','Slip'),t('สั่งทำงาน','Start')],
    value:active?t('ระบบยอมให้ทำงานทั้งที่หลุดแล้ว','Motion allowed after a slip'):slipped?t('ชิ้นส่วนหลุด แต่ไฟยังเขียว','Separated, light still green'):t('ชิ้นส่วนเชื่อมกันอยู่','The pieces are engaged'),
    meaning:active?t('แบบจำลองพบข้อผิดพลาดเมื่อระบบใช้ค่าเก่า เราต้องศึกษาว่าจะตรวจการเลื่อนและหยุดการเคลื่อนไหวได้ทันอย่างไร','The model found an error when the controller trusted an old reading. Detection and stopping delay still need study.'):t('เมื่อชิ้นส่วนขยับหลังจากวัดค่า สิ่งที่ระบบจำไว้กับตำแหน่งจริงอาจต่างกัน','If the parts move after the reading, the stored state can differ from the actual position.'),
    warn:slipped,shape};
}
function beam(){
  const k=[Infinity,40,4][choice], tip=1/8+1/(2*k);
  // Unit uniformly loaded beam with root rotation. Display amplified deflection.
  const points=Array.from({length:61},(_,i)=>{
    const x=i/60;
    return [60+290*x,103+296*(x*x*(6-4*x+x*x)/24+x/(2*k))].join(',');
  });
  const shape=rect(32,64,28,126,dark)+
    '<path d="M60 103H360" stroke="#94a9a3" stroke-width="3" stroke-dasharray="6 5"/>'+
    [92,151,210,269,328].map(x=>`<path d="M${x} 33v44l-8-9m8 9l8-9" stroke="${orange}" stroke-width="4" fill="none"/>`).join('')+
    `<polyline points="${points.join(' ')}" fill="none" stroke="${teal}" stroke-width="11" stroke-linecap="round"/>`+
    textAt(200,218,t('ภาพขยายการโก่งตัว','Deflection exaggerated'));
  return {q:t('ถ้าจุดยึดขยับได้ คานจะโก่งแค่ไหน','What if the joint flexes?'),
    intro:t('คานรับน้ำหนักเท่าเดิมทุกครั้ง ลองเปลี่ยนความแน่นของจุดยึดทางซ้าย','The same load acts on the beam each time. Change the stiffness of the joint on the left.'),
    options:[t('ยึดแน่น','Fixed'),t('ยืดหยุ่นน้อย','Stiff'),t('ยืดหยุ่นมาก','Flexible')],
    value:t('ปลายคานโก่ง '+(tip*8)+' เท่าของกรณียึดแน่น',(tip*8)+'× the fixed-joint deflection'),
    meaning:t('ในตัวอย่างนี้ จุดยึดที่ยืดหยุ่นมากทำให้ปลายคานโก่งเป็นสองเท่า เราจึงต้องวัดจุดยึดจริงในอนาคต','In this example, the flexible joint doubles the bend. We would need to measure the stiffness of an actual joint.'),
    shape};
}
function show() {
  const view=[clearance,sensor,beam][mode]();
  [...el('modes').children].forEach((b,i)=>b.setAttribute('aria-pressed',String(i===mode)));
  el('figure').innerHTML=view.shape;
  el('question').textContent=view.q;
  el('explain').textContent=view.intro;
  view.options.forEach((label,i)=>{
    const b=el('cases').children[i]||document.createElement('button');
    b.textContent=label;
    b.setAttribute('aria-pressed',String(i===choice));
    b.onclick=()=>{choice=i;show()};
    if(!b.parentNode)el('cases').append(b);
  });
  el('value').className=view.warn?'warn':'';
  el('value').textContent=view.value;
  el('meaning').textContent=view.meaning;
}
function language(){
  document.documentElement.lang=t('th','en');
  document.title=t('Project POY · เข้าห้องน้ำโดยไม่ต้องอุ้ม','Project POY · Toileting without lifting');
  labels.forEach(([node,th])=>node.textContent=t(th,node.dataset.en));
  el('lang').textContent=t('English','ไทย');
  el('lang').lang=t('en','th');
  show();
}
el('lang').onclick=()=>{
  english=!english;
  language();
  const url=new URL(location.href);
  if(english)url.searchParams.set('lang','en');else url.searchParams.delete('lang');
  history.replaceState(null,'',url);
};
[...el('modes').children].forEach((b,i)=>b.onclick=()=>{mode=i;choice=0;show()});
language();
