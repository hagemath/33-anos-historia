/* ---------- trilha sonora ambiente por era ----------
   Sintetizada ao vivo com a Web Audio API — sem nenhum arquivo de áudio,
   funciona offline como o resto do site. Uma "receita" por era (camadas de
   ruído filtrado + drones + sons pontuais aleatórios) que troca com crossfade
   conforme a era em foco muda em cada página. */
const TrilhaSonora = (function(){
  const KEY='trilha-som';
  let ctx=null, master=null, atual=null, ativo=false, pararAtual=null;

  function contexto(){
    if(!ctx){
      const AC = window.AudioContext||window.webkitAudioContext;
      if(!AC) return null;
      ctx = new AC();
      master = ctx.createGain(); master.gain.value=0; master.connect(ctx.destination);
    }
    if(ctx.state==='suspended') ctx.resume().catch(()=>{});
    return ctx;
  }

  function ruido(seg){
    const buf=ctx.createBuffer(1, Math.floor(ctx.sampleRate*seg), ctx.sampleRate);
    const d=buf.getChannelData(0);
    for(let i=0;i<d.length;i++) d[i]=Math.random()*2-1;
    return buf;
  }
  function camadaFiltrada(freqBase,q,vol,tipoFiltro){
    const src=ctx.createBufferSource(); src.buffer=ruido(4); src.loop=true;
    const filtro=ctx.createBiquadFilter(); filtro.type=tipoFiltro||'bandpass';
    filtro.frequency.value=freqBase; filtro.Q.value=q;
    const g=ctx.createGain(); g.gain.value=vol;
    const lfo=ctx.createOscillator(); lfo.frequency.value=0.05+Math.random()*0.06;
    const lfoGain=ctx.createGain(); lfoGain.gain.value=freqBase*0.35;
    lfo.connect(lfoGain); lfoGain.connect(filtro.frequency);
    src.connect(filtro); filtro.connect(g); g.connect(master);
    src.start(); lfo.start();
    return ()=>{ try{src.stop(); lfo.stop();}catch(e){} };
  }
  function drone(freq,vol,tipo){
    const osc=ctx.createOscillator(); osc.type=tipo||'sine'; osc.frequency.value=freq;
    const g=ctx.createGain(); g.gain.value=0;
    osc.connect(g); g.connect(master);
    g.gain.linearRampToValueAtTime(vol, ctx.currentTime+2);
    osc.start();
    return ()=>{ try{ g.gain.linearRampToValueAtTime(0,ctx.currentTime+0.3); osc.stop(ctx.currentTime+0.4); }catch(e){} };
  }
  function pontual(freqMin,freqMax,dur,vol,tipo,minMs,maxMs){
    let parado=false, tId=null;
    function disparar(){
      if(parado||!ctx) return;
      const osc=ctx.createOscillator(); osc.type=tipo||'sine';
      osc.frequency.value=freqMin+Math.random()*(freqMax-freqMin);
      const g=ctx.createGain(); g.gain.value=0;
      osc.connect(g); g.connect(master);
      const t0=ctx.currentTime;
      g.gain.linearRampToValueAtTime(vol,t0+dur*0.25);
      g.gain.exponentialRampToValueAtTime(0.0001,t0+dur);
      osc.start(t0); osc.stop(t0+dur+0.05);
      tId=setTimeout(disparar, minMs+Math.random()*(maxMs-minMs));
    }
    tId=setTimeout(disparar, minMs+Math.random()*(maxMs-minMs));
    return ()=>{ parado=true; clearTimeout(tId); };
  }

  const RECEITAS = {
    paleo(){
      const p=[ camadaFiltrada(260,0.5,0.15,'bandpass'), drone(65,0.028,'sine'),
        pontual(1200,2200,0.18,0.025,'sine',2200,6000) ];
      return ()=>p.forEach(f=>f());
    },
    neo(){
      const p=[ camadaFiltrada(320,0.6,0.1,'bandpass'), drone(90,0.02,'sine'),
        pontual(700,1100,0.22,0.03,'triangle',1800,4500) ];
      return ()=>p.forEach(f=>f());
    },
    antiga(){
      const p=[ camadaFiltrada(500,1.1,0.09,'bandpass'), camadaFiltrada(180,0.8,0.07,'lowpass'),
        pontual(300,420,0.35,0.022,'sine',3000,7000) ];
      return ()=>p.forEach(f=>f());
    },
    media(){
      const p=[ camadaFiltrada(220,0.5,0.11,'bandpass'), drone(98,0.018,'sine'),
        pontual(196,196,1.6,0.035,'sine',6000,14000) ];
      return ()=>p.forEach(f=>f());
    },
    moderna(){
      const p=[ camadaFiltrada(340,0.4,0.2,'lowpass'), drone(55,0.03,'sine'),
        pontual(2200,3400,0.1,0.016,'sine',4000,9000) ];
      return ()=>p.forEach(f=>f());
    },
    contemp(){
      const p=[ drone(110,0.03,'sine'), drone(165,0.016,'sine'),
        pontual(1800,2600,0.08,0.013,'sine',1200,3200) ];
      return ()=>p.forEach(f=>f());
    }
  };

  function tocarReceita(id){
    if(pararAtual){ pararAtual(); pararAtual=null; }
    if(RECEITAS[id]) pararAtual = RECEITAS[id]();
  }
  function definirEra(id){
    if(id===atual || !RECEITAS[id]) return;
    atual=id;
    if(ativo && contexto()) tocarReceita(id);
  }
  function ligar(){
    if(!contexto()) return;
    ativo=true;
    master.gain.cancelScheduledValues(ctx.currentTime);
    master.gain.linearRampToValueAtTime(0.55, ctx.currentTime+0.8);
    try{ localStorage.setItem(KEY,'1'); }catch(e){}
    if(atual) tocarReceita(atual);
  }
  function desligar(){
    ativo=false;
    if(master&&ctx){
      master.gain.cancelScheduledValues(ctx.currentTime);
      master.gain.linearRampToValueAtTime(0, ctx.currentTime+0.5);
    }
    try{ localStorage.setItem(KEY,'0'); }catch(e){}
    setTimeout(()=>{ if(!ativo && pararAtual){ pararAtual(); pararAtual=null; } }, 600);
  }
  function alternar(){ ativo?desligar():ligar(); return ativo; }
  function estaLigado(){ return ativo; }
  function preferenciaSalva(){ try{ return localStorage.getItem(KEY)==='1'; }catch(e){ return false; } }
  function suportado(){ return !!(window.AudioContext||window.webkitAudioContext); }

  return { ligar, desligar, alternar, estaLigado, preferenciaSalva, definirEra, suportado };
})();
