/* =============================================================
   common.js — carregado em toda página, depois de dados.js
   ============================================================= */
const $=(s,r=document)=>r.querySelector(s), $$=(s,r=document)=>[...r.querySelectorAll(s)];
const NS="http://www.w3.org/2000/svg";
const svgEl=(t,a={})=>{const e=document.createElementNS(NS,t);for(const k in a)e.setAttribute(k,a[k]);return e};
const norm=s=>(s||"").normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase();
const nf=(n,d=0)=>n.toLocaleString('pt-BR',{minimumFractionDigits:d,maximumFractionDigits:d});
const anoFmt=a=>a<0?`${nf(-a)} a.C.`:`${a} d.C.`;
const setEra=id=>{const e=ERA_DE(id);if(e)document.documentElement.style.setProperty('--era',e.cor)};
const debounce=(fn,ms=120)=>{let t;return(...a)=>{clearTimeout(t);t=setTimeout(()=>fn(...a),ms)}};
const cssVar=name=>getComputedStyle(document.documentElement).getPropertyValue(name).trim();

/* ---------- tema claro/escuro ---------- */
function temaAtual(){
  const salvo=localStorage.getItem('tema');
  if(salvo==='dark'||salvo==='light') return salvo;
  return matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
}
function aplicarTema(t){
  document.documentElement.dataset.theme = t;
  const btn=$('#btn-tema'); if(btn) btn.textContent = t==='dark' ? '☀' : '☾';
  if(btn) btn.setAttribute('aria-label', t==='dark' ? 'Mudar para tema claro' : 'Mudar para tema escuro');
}
function alternarTema(){
  const t = document.documentElement.dataset.theme==='dark' ? 'light' : 'dark';
  localStorage.setItem('tema', t);
  aplicarTema(t);
  dispatchEvent(new CustomEvent('temamudou', {detail:{tema:t}}));
}

/* ---------- trilha sonora ambiente: botão na nav ---------- */
function montarSom(){
  const btn=$('#btn-som');
  if(!btn || typeof TrilhaSonora==='undefined' || !TrilhaSonora.suportado()){
    if(btn) btn.style.display='none';
    return;
  }
  function atualizarIcone(){
    const on=TrilhaSonora.estaLigado();
    btn.textContent = on ? '🔊' : '🔈';
    btn.setAttribute('aria-label', on ? 'Desligar trilha sonora ambiente' : 'Ligar trilha sonora ambiente por era');
  }
  TrilhaSonora.definirEra('contemp');
  if(TrilhaSonora.preferenciaSalva()){
    TrilhaSonora.ligar();
    const retomar=()=>TrilhaSonora.ligar();
    ['click','keydown','touchstart'].forEach(ev=>document.addEventListener(ev,retomar,{once:true}));
  }
  atualizarIcone();
  btn.addEventListener('click', ()=>{ TrilhaSonora.alternar(); atualizarIcone(); });
}
matchMedia('(prefers-color-scheme: dark)').addEventListener?.('change', e=>{
  if(!localStorage.getItem('tema')){ aplicarTema(e.matches?'dark':'light'); dispatchEvent(new CustomEvent('temamudou')); }
});

/* ---------- injeta a navegação ---------- */
function montarNav(ativo){
  const el = document.getElementById('nav-root');
  if(!el) return;
  const links = [
    ["index.html","Capa"],["linha.html","Linha do tempo"],["mapa.html","Mapa"],
    ["relogio.html","Relógio 24h"],["dados.html","Dados"],["futuro.html","Futuro"],
    ["quiz.html","Quiz"],["conexoes.html","Conexões"],["modelos3d.html","Modelos 3D"],["sobre.html","Sobre"]
  ];
  el.innerHTML = `
    <div class="topnav">
      <div class="topnav-in">
        <a class="brand" href="index.html">3,3<b>M</b><span class="brand-full"> — a história humana</span></a>
        <nav class="navlinks">${links.map(([h,l])=>
          `<a href="${h}" class="${h===ativo?'on':''}">${l}</a>`).join('')}</nav>
        <button class="navsearch" id="btn-busca" aria-label="Buscar ou executar comando (tecla / ou Ctrl+K)">
          🔎<span class="ns-lbl"> buscar</span> <kbd>/</kbd></button>
        <button class="themebtn" id="btn-tema" aria-label="Mudar tema" title="Tema claro/escuro"></button>
        <button class="themebtn" id="btn-som" aria-label="Trilha sonora ambiente" title="Trilha sonora ambiente por era"></button>
        <button class="navburger" id="btn-burger" aria-label="Abrir menu" aria-expanded="false">☰</button>
      </div>
    </div>
    <div class="prog" id="prog"></div>
    <div class="sbackdrop" id="sback">
      <div class="spanel">
        <input class="sinput" id="sinput" type="text" placeholder="Buscar evento, página ou comando…" autocomplete="off">
        <div class="sresults" id="sresults"></div>
      </div>
    </div>
    <div class="navdrawer-scrim" id="dscrim"></div>
    <aside class="navdrawer" id="navdrawer">
      ${links.map(([h,l])=>`<a href="${h}" class="${h===ativo?'on':''}">${l}</a>`).join('')}
    </aside>`;
  aplicarTema(temaAtual());
  $('#btn-tema').addEventListener('click', alternarTema);
  montarSom();
  montarBusca();
  montarNavScroll();
  montarNavBurger();
  const navh = $('.topnav').offsetHeight;
  document.documentElement.style.setProperty('--navh', navh+'px');
}

/* ---------- menu mobile (hambúrguer) ---------- */
function montarNavBurger(){
  const btn=$('#btn-burger'), drawer=$('#navdrawer'), scrim=$('#dscrim');
  if(!btn||!drawer) return;
  const abrir=()=>{ drawer.classList.add('open'); scrim.classList.add('open'); btn.setAttribute('aria-expanded','true'); btn.textContent='✕'; };
  const fechar=()=>{ drawer.classList.remove('open'); scrim.classList.remove('open'); btn.setAttribute('aria-expanded','false'); btn.textContent='☰'; };
  btn.addEventListener('click', ()=> drawer.classList.contains('open') ? fechar() : abrir());
  scrim.addEventListener('click', fechar);
  $$('a', drawer).forEach(a=>a.addEventListener('click', fechar));
  document.addEventListener('keydown', e=>{ if(e.key==='Escape') fechar(); });
}

/* ---------- nav fixa: transparente sobre o hero escuro, sólida ao rolar ---------- */
function montarNavScroll(){
  const nav=$('.topnav'); if(!nav) return;
  const hero=$('.dark-hero');
  if(!hero){ nav.classList.add('scrolled'); return; }
  const onScroll=()=>{
    const r=hero.getBoundingClientRect();
    nav.classList.toggle('scrolled', r.bottom<=76);
  };
  addEventListener('scroll', onScroll, {passive:true});
  onScroll();
}

/* ---------- busca global / paleta de comandos (eventos + páginas + ações) ---------- */
function montarBusca(){
  const back=$('#sback'), inp=$('#sinput'), res=$('#sresults'), btn=$('#btn-busca');
  const COMANDOS = [
    {t:'Alternar tema claro/escuro', run:()=>alternarTema()},
    {t:'Ir para um evento aleatório na linha do tempo', run:()=>{
      const ev=EVENTOS[Math.floor(Math.random()*EVENTOS.length)];
      location.href='linha.html?ir='+encodeURIComponent(ev.t);
    }},
    {t:'Copiar link desta página', run:()=>{ navigator.clipboard?.writeText(location.href); }}
  ];
  const abrir=()=>{back.classList.add('open');inp.value='';inp.focus();render('')};
  const fechar=()=>back.classList.remove('open');
  btn.addEventListener('click',abrir);
  back.addEventListener('click',e=>{if(e.target===back)fechar()});
  res.addEventListener('click', e=>{
    const cmdEl = e.target.closest('[data-cmd]');
    if(!cmdEl) return;
    e.preventDefault();
    COMANDOS[+cmdEl.dataset.cmd].run();
    fechar();
  });
  document.addEventListener('keydown',e=>{
    if(e.key==='/' && document.activeElement.tagName!=='INPUT'){e.preventDefault();abrir()}
    if((e.metaKey||e.ctrlKey) && e.key.toLowerCase()==='k'){e.preventDefault();abrir()}
    if(e.key==='Escape')fechar();
  });
  function render(q){
    const nq=norm(q); let items=[];
    if(!nq){
      items = [
        ...COMANDOS.map((c,i)=>({cmd:i, t:c.t, k:'comando'})),
        ...PAGINAS.map(([h,t,d])=>({h,t:`${t}`,d,k:'página'}))
      ];
    } else {
      EVENTOS.forEach(ev=>{
        const hay = norm(ev.t+' '+ev.x+' '+ev.r+' '+ERA_DE(ev.e).nome);
        if(hay.includes(nq)) items.push({h:`linha.html?ir=${encodeURIComponent(ev.t)}`,
          t:ev.t, d:`${ev.r} · ${ERA_DE(ev.e).nome}`, k:'evento'});
      });
      PAGINAS.forEach(([h,t,d])=>{
        if(norm(t+' '+d).includes(nq)) items.push({h,t,d,k:'página'});
      });
      COMANDOS.forEach((c,i)=>{ if(norm(c.t).includes(nq)) items.push({cmd:i, t:c.t, k:'comando'}); });
      items = items.slice(0,18);
    }
    res.innerHTML = items.length ? items.map(it=>
      it.cmd!==undefined
        ? `<button type="button" class="sresult" data-cmd="${it.cmd}"><div class="sm">${it.k}</div>
            <div class="st">${it.t}</div></button>`
        : `<a class="sresult" href="${it.h}"><div class="sm">${it.k}</div>
            <div class="st">${it.t}</div></a>`).join('')
      : `<div class="sempty">Nada encontrado para "${q}".</div>`;
  }
  inp.addEventListener('input', debounce(e=>render(e.target.value),90));
}

/* ---------- barra de progresso de leitura ---------- */
function montarProgresso(){
  const bar=$('#prog'); if(!bar) return;
  addEventListener('scroll',()=>{
    const h=document.documentElement;
    const p=h.scrollHeight>h.clientHeight ? h.scrollTop/(h.scrollHeight-h.clientHeight) : 0;
    bar.style.width=(p*100)+'%';
  },{passive:true});
}

/* ---------- reveal on scroll ---------- */
function montarReveal(){
  const io=new IntersectionObserver(es=>es.forEach(e=>e.isIntersecting&&e.target.classList.add('in')),
    {threshold:.1});
  $$('.rv, .rv-big').forEach(e=>io.observe(e));
}

/* ---------- tooltip genérico para SVGs ---------- */
function montarTip(){
  if($('#tip')) return;
  const t=document.createElement('div'); t.id='tip'; t.className='tip';
  document.body.appendChild(t);
}
function showTip(x,y,h,b){
  const t=$('#tip'); if(!t) return;
  t.innerHTML=`<b>${h}</b>${b}`; t.style.opacity=1;
  t.style.left=Math.min(x+14,innerWidth-250)+'px'; t.style.top=(y-10)+'px';
}
function hideTip(){const t=$('#tip'); if(t) t.style.opacity=0}

/* ---------- micro-interação: hover magnético em botões ---------- */
function montarMagnetico(sel='button, .pf-cta, .mshare-btn', strength=14){
  if(matchMedia('(pointer:coarse)').matches || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  $$(sel).forEach(el=>{
    if(el.dataset.mag) return;
    el.dataset.mag='1';
    el.addEventListener('mousemove', e=>{
      const r=el.getBoundingClientRect();
      const mx=(e.clientX-r.left-r.width/2)/r.width, my=(e.clientY-r.top-r.height/2)/r.height;
      el.style.transform=`translate(${(mx*strength).toFixed(1)}px, ${(my*strength).toFixed(1)}px)`;
    });
    el.addEventListener('mouseleave', ()=>{ el.style.transform=''; });
  });
}

/* ---------- micro-interação: tilt 3D em cards ---------- */
function montarTilt(sel='.portal, .rota-card', maxDeg=7){
  if(matchMedia('(pointer:coarse)').matches || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  $$(sel).forEach(el=>{
    if(el.dataset.tilt) return;
    el.dataset.tilt='1';
    el.addEventListener('mousemove', e=>{
      const r=el.getBoundingClientRect();
      const px=(e.clientX-r.left)/r.width, py=(e.clientY-r.top)/r.height;
      const rx=((py-0.5)*-2*maxDeg).toFixed(2), ry=((px-0.5)*2*maxDeg).toFixed(2);
      el.style.transform=`perspective(700px) rotateX(${rx}deg) rotateY(${ry}deg)`;
    });
    el.addEventListener('mouseleave', ()=>{ el.style.transform=''; });
  });
}

/* ---------- micro-interação: spotlight de cursor no hero escuro ---------- */
function montarSpotlight(){
  if(matchMedia('(pointer:coarse)').matches) return;
  $$('.dark-hero').forEach(hero=>{
    hero.addEventListener('mousemove', e=>{
      const r=hero.getBoundingClientRect();
      hero.style.setProperty('--mx', ((e.clientX-r.left)/r.width*100).toFixed(1)+'%');
      hero.style.setProperty('--my', ((e.clientY-r.top)/r.height*100).toFixed(1)+'%');
    });
  });
}

/* ---------- service worker: uso offline (não registra em file://) ---------- */
function montarSW(){
  if('serviceWorker' in navigator && location.protocol.startsWith('http')){
    navigator.serviceWorker.register('sw.js').catch(()=>{});
  }
}

/* ---------- motor de scroll pinado (sequências cinematográficas) ---------- */
function montarPinScroll(wrapEl, frames, dots, onIndex){
  const N = frames.length;
  function update(){
    const rect=wrapEl.getBoundingClientRect();
    const total=rect.height - innerHeight;
    const prog = total>0 ? Math.min(1, Math.max(0, -rect.top/total)) : 0;
    const pos = prog*(N-1);
    let idx=0, best=1e9;
    frames.forEach((f,i)=>{
      const d=Math.abs(pos-i);
      const op=Math.max(0, Math.min(1, 1-d*1.2));
      f.style.opacity=op;
      if(d<best){best=d; idx=i}
    });
    frames.forEach((f,i)=>f.classList.toggle('on', i===idx));
    if(dots) dots.forEach((d,i)=>d.classList.toggle('on', i===idx));
    if(onIndex) onIndex(idx);
  }
  let ticking=false;
  addEventListener('scroll', ()=>{
    if(!ticking){ requestAnimationFrame(()=>{update(); ticking=false}); ticking=true; }
  }, {passive:true});
  addEventListener('resize', debounce(update,80));
  update();
  return update;
}

/* ---------- diorama 3D: tilt + parallax em camadas + partículas nas imagens de era ---------- */
function montarDiorama(stageEl, frames){
  if(matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const coarse = matchMedia('(pointer:coarse)').matches;

  frames.forEach(f=>{
    const img=f.querySelector('img');
    if(!img) return;
    const particles=document.createElement('div');
    particles.className='pf-particles';
    const n = 10 + Math.floor(Math.random()*6);
    let motes='';
    for(let i=0;i<n;i++){
      const size=(2+Math.random()*3).toFixed(1);
      const left=(Math.random()*100).toFixed(1), top=(Math.random()*100).toFixed(1);
      const dur=(5+Math.random()*7).toFixed(1), delay=(Math.random()*6).toFixed(1);
      motes+=`<i style="width:${size}px;height:${size}px;left:${left}%;top:${top}%;
        animation-duration:${dur}s;animation-delay:-${delay}s;opacity:${(.25+Math.random()*.4).toFixed(2)}"></i>`;
    }
    particles.innerHTML=motes;
    const grad=f.querySelector('.pf-grad');
    if(grad) grad.after(particles); else f.appendChild(particles);
  });

  if(coarse) return; // em telas de toque: só as partículas flutuam via CSS, sem tilt de cursor

  let mx=0,my=0, raf=null;
  function aplicar(){
    raf=null;
    const ativo=frames.find(f=>f.classList.contains('on'));
    if(!ativo) return;
    const img=ativo.querySelector('img'), part=ativo.querySelector('.pf-particles'), txt=ativo.querySelector('.pf-txt');
    if(img) img.style.transform=`scale(1.06) rotateX(${(my*-4).toFixed(2)}deg) rotateY(${(mx*4).toFixed(2)}deg) translate3d(${(mx*-12).toFixed(1)}px,${(my*-10).toFixed(1)}px,0)`;
    if(part) part.style.transform=`translate3d(${(mx*30).toFixed(1)}px,${(my*24).toFixed(1)}px,0)`;
    if(txt) txt.style.transform=`translate3d(${(mx*7).toFixed(1)}px,${(my*5).toFixed(1)}px,0)`;
  }
  stageEl.addEventListener('mousemove', e=>{
    const r=stageEl.getBoundingClientRect();
    mx=((e.clientX-r.left)/r.width-0.5)*2;
    my=((e.clientY-r.top)/r.height-0.5)*2;
    if(!raf) raf=requestAnimationFrame(aplicar);
  });
  stageEl.addEventListener('mouseleave', ()=>{
    mx=0; my=0;
    if(!raf) raf=requestAnimationFrame(aplicar);
  });
}

/* ---------- rodapé padrão (sem fetch — funciona em file:// e localhost) ---------- */
function montarFooter(){
  const el = document.getElementById('footer-root');
  if(!el) return;
  el.innerHTML = `
  <footer>
    <div class="wrap narrow">
      <div class="footnav">${PAGINAS.map(([h,t])=>`<a href="${h}">${t}</a>`).join('')}</div>
      <p class="foot-note">Fontes dos dados, método e limitações completos na página <a href="sobre.html">Sobre</a>. Roda inteiramente no navegador — sem servidor, sem tracking.</p>
    </div>
  </footer>`;
}

/* ---------- inicialização comum ---------- */
document.addEventListener('DOMContentLoaded',()=>{
  montarProgresso(); montarReveal(); montarTip(); montarFooter();
  montarMagnetico(); montarTilt(); montarSpotlight(); montarSW();
});
