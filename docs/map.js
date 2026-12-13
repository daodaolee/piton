const $ = s => document.querySelector(s);
const reduce = matchMedia('(prefers-reduced-motion: reduce)');
const mobile = matchMedia('(max-width:900px)');
const landscape = $('.landscape');
const path = $('#trail');
const rope = $('#rope');
const stations = $('#stops');
const original = 'M603 960 Q775 889 814 837 T993 759 Q1044 720 1004 691 Q951 656 1051 619 T1168 533 Q1174 503 1141 487 Q1116 468 1185 427 T1254 347 Q1240 307 1294 259 T1314 181 L1347 89';
const clamp = value => Math.min(1,Math.max(0,value));
const mist=$('.mist');
const crossing=$('#crossing');
const tip=$('#tip');
let active=-1, nearest=-1, frame=0, reached=-2;
let anchors=[], lengths=[], total=0, starts=[];
let chapter=-1, lastFog=0;

function measure() {
  const offset=parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop);
  anchors=[...document.querySelectorAll('.scenario')].map(section=>
    [...section.children].map(el=>Math.round(el.getBoundingClientRect().top+scrollY-offset)));
  // Give a tall final station (including an open audit) room to finish before the mist.
  const reader=innerHeight-offset;
  starts=anchors.map((row,i)=>{
    const end=i?anchors[i-1].at(-1):0;
    return row[0]-Math.min(reader,row[0]-end)/2;
  });
}

// Prefixes of the same cubic path give the exact arc length at each station.
function plot(points) {
  let x=points[0].x-165, y=941;
  let d='M'+x+' '+y;
  lengths=points.map((p,i)=>{
    const dy=p.y-y;
    const bend=(i%2 ? -1 : 1)*Math.min(110,-dy*.38);
    d+=' C '+(x+bend)+' '+(y+dy*.47)+' '+(p.x-bend)+' '+(p.y-dy*.28)+' '+p.x+' '+p.y;
    path.setAttribute('d',d);
    x=p.x;
    y=p.y;
    return path.getTotalLength();
  });
}

function stationButton(p,j) {
  const button=document.createElement('button');
  button.style.left=p.x/16.72+'%';
  button.style.top=p.y/9.41+'%';
  button.classList.toggle('left',p.x>1240 || (j===0 && mobile.matches && p.x>1100));
  button.innerHTML='<i>'+(j+1)+'</i><b>'+t(p.label)+'</b>';
  button.onclick=()=>goToStop(active,j);
  return button;
}

function enter(i) {
  active=i;
  nearest=-1;
  reached=-2;
  landscape.classList.toggle('explore',i>=0);
  $('#pins').replaceChildren();
  stations.replaceChildren();
  if(i<0) {
    path.setAttribute('d',original);
    total=path.getTotalLength();
    for(const ratio of [.21,.46,.73,1]) {
      const pt=path.getPointAtLength(total*ratio);
      const pin=document.createElementNS('http://www.w3.org/2000/svg','circle');
      pin.setAttribute('cx',pt.x);
      pin.setAttribute('cy',pt.y);
      pin.setAttribute('r',12);
      $('#pins').append(pin);
    }
  } else {
    plot(routes[i]);
    total=lengths.at(-1);
    stations.replaceChildren(...routes[i].map(stationButton));
  }
  rope.style.strokeDasharray=total+' '+total;
  [...$('#list').children].forEach((a,n)=>a.classList.toggle('here',i===n));
}

// The rope and the dotted guide reference #trail in one viewBox. No timer or easing.
function ink(length) {
  const point=path.getPointAtLength(length);
  rope.style.strokeDashoffset=total-length;
  tip.setAttribute('cx',point.x);
  tip.setAttribute('cy',point.y);
}

function climb(y) {
  if(active<0){
    const height=.58+.42*clamp(y/starts[0]);
    ink(height*total);
    const ratios=[.21,.46,.73,1];
    [...$('#pins').children].forEach((pin,i)=>pin.classList.toggle('passed',ratios[i]<=height));
    return;
  }
  const row=anchors[active];
  let j=row.findIndex(top=>top>=y);
  if(j<0)j=row.length-1;
  const start=j===0?starts[active]:row[j-1];
  const from=j===0?0:lengths[j-1];
  const part=clamp((y-start)/(row[j]-start));
  ink(from+part*(lengths[j]-from));
  nearest=j>0 && part<.5 ? j-1 : j;
  const arrived=y>=row[j]-.55?j:j-1;
  if(arrived!==reached){
    reached=arrived;
    [...stations.children].forEach((btn,k)=>{
      btn.classList.toggle('done',k<reached);
      if(k===reached)btn.setAttribute('aria-current','step');
      else btn.removeAttribute('aria-current');
    });
  }
}

function fog(y) {
  const next=starts.findIndex((start,i)=>Math.abs(y-start)<(anchors[i][0]-start)*.86);
  if(next<0 || reduce.matches){
    if(lastFog!==0) {
      mist.style.setProperty('--veil',0);
      document.body.style.removeProperty('--paper-ink');
      crossing.style.opacity=0;
      lastFog=0;
    }
    return;
  }
  if(next!==chapter){
    chapter=next;
    crossing.firstElementChild.textContent=number(next)+' / 05';
    crossing.querySelector('strong').textContent=t(scenarios[next].name);
    crossing.lastElementChild.textContent=t(scenarios[next].bridge);
  }
  const width=(anchors[next][0]-starts[next])*.86;
  const distance=(y-starts[next])/width;
  const strength=Math.cos(distance*Math.PI/2)**2;
  mist.style.setProperty('--veil',strength.toFixed(4));
  document.body.style.setProperty('--paper-ink',1-clamp((strength-.15)*1.65));
  crossing.style.opacity=clamp((strength-.28)*1.65);
  crossing.style.translate='-50% '+(-50-42*distance)+'%';
  lastFog=strength;
}

function refresh(force=false) {
  const y=Math.max(0,scrollY);
  const i=starts.findLastIndex(start=>y>=start);
  if(force)chapter=-1;
  if(i!==active || force)enter(i);
  climb(y);
  fog(y);
}

function schedule() {
  if(frame)return;
  frame=requestAnimationFrame(()=>{
    frame=0;
    refresh();
  });
}
