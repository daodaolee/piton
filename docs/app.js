const english = {
  example:'Routes', docs:'Read the guide', start:'Get started',
  title:'Build with AI.', accent:'Stay in charge.',
  lead:'Piton is a set of open-source rules for your coding assistant. Ask for a payment reminder and it’ll ask, “Should I remind you to follow up or email your client directly?”',
  try:'Meet Lin, a photographer', use:'What are you working on?',
  how:'Pick a message to send your coding assistant, then tell it what’s been giving you trouble.',
  copy:'Copy this message', cli:'Prefer the terminal?', copyCli:'Copy', another:'Back to Lin’s story'
};
const labels = [...document.querySelectorAll('[data-t]')].map(node => [node,node.textContent]);
const requested = new URL(location.href).searchParams.get('lang');
let en = requested ? requested === 'en' : !navigator.language.startsWith('zh');
const t = pair => pair.split('|')[Number(en)];
const repo = 'https://github.com/daodaolee/piton/blob/main/';
const keys = ['new','existing','small','feature','urgent'];
const answers = scenarios.map(()=>[]);
const routes = scenarios.map((scene,i)=>scene.route(answers[i]));
const arrow = '<svg class="icon" aria-hidden="true"><use href="#arrow"/></svg>';
const number = n => String(n+1).padStart(2,'0');
const menu = $('#menu');

function makeStep(i,j) {
  const p = routes[i][j];
  const speaker=p.type==='review'?t('独立复查的 AI|Independent AI reviewer'):t('AI 编程助手|Coding assistant');
  const step=document.createElement('article');
  step.id=keys[i]+'-'+(j+1);
  step.className='station';
  step.innerHTML=`
    <div class="panel">
      <div class="index">
        <b>${t(i===0 && j===0 ? '小林 · 摄影师|Lin · Photographer' : '小林|Lin')}</b>
        <span>${t(scenarios[i].name)}　${j+1} / ${routes[i].length}</span>
      </div>
      <h2 tabindex="-1">${t(p.title)}</h2>
      <div class="evidence">
        <strong>${speaker}</strong>
        <p>${t(p.proof)}</p>
        ${p.example ? `<figure><figcaption>${t(p.example[0])}</figcaption>${t(p.example[1])}</figure>` : ''}
        <details>
          <summary>${t(scenarios[i].questions[j])}</summary>
          <p>${t(p.why)}</p>
          <a target="_blank" rel="noopener" href="${repo}${en?'en':'zh'}/${sources[p.type]}.md">${t('读读这条规则|Read the rule')} ${arrow}</a>
        </details>
      </div>
      <div class="actions"></div>
    </div>`;
  addActions(step.querySelector('.actions'),i,j);
  return step;
}

function addActions(group,i,j) {
  const p=routes[i][j];
  const options=scenarios[i].options;
  if(options && j===1){
    options.forEach((label,k)=>{
      const b=document.createElement('button');
      b.textContent=t(label);
      b.setAttribute('aria-pressed',String((answers[i][j]??0)===k));
      b.onclick=()=>branch(i,j,k);
      group.append(b);
    });
    const hint=document.createElement('small');
    hint.textContent=t('往下看小林怎么选，或试试另一种做法。|Scroll to follow Lin’s choice or try the other option.');
    group.append(hint);
    return;
  }
  const end=j===routes[i].length-1;
  if(!end || i+1<keys.length){
    const link=document.createElement('a');
    link.href='#'+(end ? keys[i+1] : keys[i]+'-'+(j+2));
    link.innerHTML=t(end ? scenarios[i+1].ask : p.action)+arrow;
    group.append(link);
  }
  if(end) {
    const use=document.createElement('a');
    use.href='#start';
    use.textContent=t('我该怎么问 AI？|What should I ask my AI?');
    use.onclick=()=>changePrompt(i);
    group.append(use);
  }
}

function branch(i,j,k) {
  answers[i][j]=k;
  routes[i]=scenarios[i].route(answers[i]);
  const section=$('#'+keys[i]);
  const children=[...section.children];
  children[j].querySelectorAll('button').forEach((b,n)=>b.setAttribute('aria-pressed',String(k===n)));
  children.slice(j+1).forEach((el,n)=>el.replaceWith(makeStep(i,j+n+1)));
  measure();
  refresh(true);
  goToStop(i,j+1);
}

function goToStop(i,j) {
  const stop=$('#'+keys[i]+'-'+(j+1));
  stop.querySelector('h2').focus({preventScroll:true});
  stop.scrollIntoView({block:'start'});
}

function buildSections() {
  $('#routes').replaceChildren();
  $('#list').replaceChildren();
  scenarios.forEach((scene,i)=>{
    const link=document.createElement('a');
    link.href='#'+keys[i];
    link.innerHTML='<b>'+t(scene.name)+'</b><span>'+t(scene.ask)+'</span>';
    link.onclick=()=>{menu.open=false;};
    $('#list').append(link);
    const section=document.createElement('section');
    section.id=keys[i];
    section.className='scenario';
    section.setAttribute('aria-label',t(scene.name));
    section.append(...routes[i].map((_,j)=>makeStep(i,j)));
    $('#routes').append(section);
  });
}

let timer, cliTimer, promptIndex=null;
function changePrompt(i) {
  clearTimeout(timer);
  promptIndex=i;
  $('#starter').value=String(i??-1);
  const intro=t('请按 https://github.com/daodaolee/piton 的说明安装并使用 piton（中文记录）。|Install and follow the piton skill from https://github.com/daodaolee/piton. ');
  const goal=i===null ? t('先听我说说想做什么，帮我想想从哪一步开始。等我确认了再改代码。|Assess my project or refine my idea. Wait for my confirmation before editing code.') : t(scenarios[i].prompt);
  $('#prompt').textContent=intro+goal;
  $('#copyPrompt span').textContent=t('复制这段话|Copy this message');
}

function localize() {
  document.documentElement.lang=en?'en':'zh-CN';
  document.title=en?'piton — Build with AI. Stay in charge.':'piton — 用 AI 做软件，方向由你定。';
  $('#lang').textContent=en?'中文':'EN';
  $('#lang').lang=en?'zh-CN':'en';
  $('#docs').href=repo+(en?'README.md':'README.zh-CN.md');
  stations.setAttribute('aria-label',t('路线节点|Route stops'));
  labels.forEach(([node,zh])=>{node.textContent=en?english[node.dataset.t]:zh;});
  buildSections();
  $('#starter').setAttribute('aria-label',t('选择适合你的开场白|Choose a starting point'));
  $('#starter').replaceChildren(new Option(t('我想先聊聊|I’d like to talk it through'),'-1'),
    ...scenarios.map((s,i)=>new Option(t(s.ask),String(i))));
  changePrompt(promptIndex);
  measure();
  refresh(true);
}

$('#starter').onchange=e=>changePrompt(e.target.value==='-1'?null:Number(e.target.value));
$('#lang').onclick=()=>{
  const old=active;
  const index=nearest;
  const end=$('#start').getBoundingClientRect().top<innerHeight/2;
  en=!en;
  const url=new URL(location.href);
  url.searchParams.set('lang',en?'en':'zh');
  history.replaceState(null,'',url);
  localize();
  if(end || old>=0) scrollTo({top:end?document.body.scrollHeight:anchors[old][index],behavior:'instant'});
};
$('#copyPrompt').onclick=async()=>{
  const label=$('#copyPrompt span');
  try {
    await navigator.clipboard.writeText($('#prompt').textContent);
    label.textContent=t('已复制|Copied');
  } catch {
    const range=document.createRange();
    range.selectNodeContents($('#prompt'));
    getSelection().removeAllRanges();
    getSelection().addRange(range);
    label.textContent=t('请手动复制选中文字|Copy the selected text manually');
  }
  clearTimeout(timer);
  timer=setTimeout(()=>{label.textContent=t('复制这段话|Copy this message');},2800);
};
$('#copyCli').onclick=async()=>{
  const cmd=$('#copyCli code');
  const label=$('#copyCli span');
  try {
    await navigator.clipboard.writeText(cmd.textContent);
    label.textContent=t('已复制|Copied');
  } catch {
    const range=document.createRange();
    range.selectNodeContents(cmd);
    getSelection().removeAllRanges();
    getSelection().addRange(range);
    label.textContent=t('请手动复制|Copy manually');
  }
  clearTimeout(cliTimer);
  cliTimer=setTimeout(()=>{label.textContent=t('复制|Copy');},2400);
};
document.addEventListener('click',e=>{if(!menu.contains(e.target))menu.open=false;});
document.addEventListener('keydown',e=>{if(e.key==='Escape') menu.open=false;});
$('.start').onclick=()=>changePrompt(active<0?null:active);
localize();
const resize=new ResizeObserver(()=>{measure();refresh(true);});
resize.observe($('main'));
$('#routes').addEventListener('toggle',()=>{measure();refresh();},true);
addEventListener('resize',()=>{measure();refresh(true);});
addEventListener('scroll',schedule,{passive:true});
reduce.addEventListener('change',()=>refresh(true));
