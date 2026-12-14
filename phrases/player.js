'use strict';
(() => {
  const $ = selector => document.querySelector(selector);
  const {cards,categories} = window.phraseDeck;
  const icon = '<svg aria-hidden="true"><use href="#speaker"></use></svg>';
  const steps = Array.from(document.querySelectorAll('.steps span'));
  const gaps = Array.from($('#gaps').children);
  const label = n => String(n).padStart(2,'0');
  let deck = cards, index = 0, gap = 2;
  let context, session;
  function element(tag, text, name) {
    const el = document.createElement(tag);
    if (name) el.className = name;
    el.textContent = text;
    return el;
  }
  function setGap(seconds) {
    if (!gaps.some(b => parseFloat(b.textContent) === seconds)) return;
    gap = seconds;
    gaps.forEach(b => b.setAttribute('aria-pressed',parseFloat(b.textContent) === gap));
    try { localStorage.setItem('phrases.gap',String(gap)); } catch {}
    if (session?.reschedule) session.reschedule();
  }
  gaps.forEach(b => b.onclick = () => setGap(parseFloat(b.textContent)));
  try { gap = Number(localStorage.getItem('phrases.gap')) || 2; } catch {}
  setGap([1.5,2,3,4].includes(gap) ? gap : 2);

  function clearHighlight() {
    document.querySelectorAll('.playing').forEach(el => el.classList.remove('playing'));
    steps.forEach(el => el.classList.remove('active'));
  }
  function stop() {
    const old = session;
    session = null;
    if (old) {
      old.controller.abort();
      old.cancelWait?.();
      old.source?.stop();
    }
    clearHighlight();
    $('#message').textContent = deck[index]?.audio ? '' : '文字预览 · 可点读复习词';
    $('#play').textContent = '▶ 开始跟读';
  }
  async function load(file, signal) {
    const r = await fetch(file,{signal});
    if (!r.ok) throw Error('Audio '+r.status);
    const buffer = await context.decodeAudioData(await r.arrayBuffer());
    // Exclude encoder silence when measuring the silence between passes.
    const data = buffer.getChannelData(0);
    let start = 0, end = data.length;
    while (start<end && Math.abs(data[start])<0.001) start++;
    while (end>start && Math.abs(data[end-1])<0.001) end--;
    if (end === start) throw Error('Empty audio');
    return {buffer,offset:Math.max(0,start/buffer.sampleRate-.025),
      duration:(end-start)/buffer.sampleRate+.06};
  }
  function speak(run, clip) {
    return new Promise(resolve => {
      const source = context.createBufferSource();
      run.source = source;
      source.buffer = clip.buffer;
      source.connect(context.destination);
      source.onended = () => { source.disconnect(); run.source = null; resolve(); };
      source.start(0,clip.offset,clip.duration);
    });
  }
  function wait(run, fixed) {
    return new Promise(resolve => {
      const since = performance.now();
      let timer;
      run.cancelWait = () => {
        clearTimeout(timer);
        run.cancelWait = run.reschedule = null;
        resolve();
      };
      run.reschedule = () => {
        clearTimeout(timer);
        timer = setTimeout(run.cancelWait,(fixed ?? gap*1000)-(performance.now()-since));
      };
      run.reschedule();
    });
  }
  async function start(word,button) {
    const cancel = session && session.button === button;
    stop();
    if (cancel) return;
    const run = session = {button,controller:new AbortController()};
    try {
      context ||= new (window.AudioContext || window.webkitAudioContext)();
      await context.resume();
      if (run !== session) return;
      if (!word) $('#play').textContent = '■ 停止跟读';
      $('#message').textContent = '正在加载…';
      const files = word ? ['../assets/audio/'+word.file] : deck[index].audio;
      const clips = await Promise.all(files.map(file=>load(file,run.controller.signal)));
      if (run !== session) return;
      $('#message').textContent = '';
      const full = clips.length===3 ? [1,2] : [1];
      const plan = word ? [[0]] : [[0],[0],full,full,[0]];
      for (const [pass,parts] of plan.entries()) {
        clearHighlight();
        if (!word) steps[pass].classList.add('active');
        for (const part of parts) {
          const node = word ? button : (part ? $('#example').children[part-1].querySelector('.en') : $('#phrase'));
          node.classList.add('playing');
          await speak(run,clips[part]);
          if (run !== session) return;
          node.classList.remove('playing');
          if (part!==parts[parts.length-1]) await wait(run,320);
          if (run !== session) return;
        }
        if (pass<plan.length-1) await wait(run);
        if (run !== session) return;
      }
      stop();
    } catch {
      if (run !== session) return;
      stop();
      $('#message').textContent = '播放失败，请检查网络后重试。';
    }
  }

  function toggleList(open) {
    $('aside').classList.toggle('open',open);
    $('#browse').setAttribute('aria-expanded',open);
    $('#browse').textContent = open ? '收起' : '目录';
    if (open) reveal();
  }
  function reveal() {
    const box = $('#list'), row = box.children[index];
    const y = row.getBoundingClientRect().top - box.getBoundingClientRect().top;
    if (y<0 || y+row.offsetHeight>box.clientHeight) box.scrollTop += y-box.clientHeight/2;
  }
  function show(i) {
    stop();
    index = i;
    toggleList(false);
    const card = deck[i];
    const {phrase,zh,synonym,lines,audio} = card;
    const list = $('#list');
    list.querySelector('[aria-current]')?.removeAttribute('aria-current');
    list.children[i].setAttribute('aria-current','true');
    reveal();
    for (const btn of $('#samples').querySelectorAll('button')) {
      btn.classList.toggle('selected',Number(btn.dataset.card)===card.id);
    }
    $('#position').textContent = label(i+1)+' / '+deck.length;
    $('#progress').style.width = (i+1)/deck.length*100+'%';
    $('#category').textContent = card.category;
    $('#phrase').textContent = phrase;
    $('#meaning').textContent = zh+(synonym ? ' · '+synonym : '');
    $('#example').replaceChildren();
    for(let n=0;n<lines.length;n+=2) {
      const row = element('div','','line');
      if (lines.length===4) row.append(element('span',n?'B':'A','role'));
      const text = element('div','');
      const en = element('div','','en');
      en.lang='en';
      const line = lines[n];
      const pos = line.toLowerCase().indexOf(phrase.toLowerCase());
      if (pos<0) en.textContent = line;
      else en.append(line.slice(0,pos),element('strong',line.slice(pos,pos+phrase.length)),line.slice(pos+phrase.length));
      text.append(en,element('div',lines[n+1],'zh'));
      row.append(text);
      $('#example').append(row);
    }
    $('#review').replaceChildren(element('span','复习词'));
    card.review.forEach(word=>{
      const b = element('button','');
      b.title = '高频词 '+label(word.topic)+' · /'+word.ipa+'/';
      b.innerHTML = icon;
      b.append(word.term,element('span',word.meaning,'zh'));
      b.onclick = () => start(word,b);
      $('#review').append(b);
    });
    $('#prev').disabled = !i;
    $('#next').disabled = i===deck.length-1;
    $('#controls').hidden = $('#play').hidden = !audio;
    if (!audio) $('#message').textContent = '文字预览 · 可点读复习词';
  }
  function filter(id) {
    const value = $('#filter').value;
    deck = cards.filter(c=>!value || c.category===value);
    const list = $('#list');
    list.replaceChildren();
    deck.forEach((card,i)=>{
      const b = element('button','');
      b.append(element('small',label(card.id)),element('span',card.phrase));
      if (card.audio) b.insertAdjacentHTML('beforeend',icon);
      b.onclick = () => show(i);
      list.append(b);
    });
    show(Math.max(0,deck.findIndex(c=>c.id===id)));
  }
  categories.forEach(name=>$('#filter').add(new Option(name,name)));
  $('#filter').onchange = () => filter();
  $('#browse').onclick = () => toggleList(!$('aside').classList.contains('open'));
  $('#samples').querySelectorAll('button').forEach(btn => btn.onclick = () => {
    $('#filter').value = '';
    filter(Number(btn.dataset.card));
  });
  $('#translate').onclick = () => {
    const hidden = $('#lesson').classList.toggle('no-zh');
    $('#translate').textContent = hidden?'显示中文':'隐藏中文';
    $('#translate').setAttribute('aria-pressed',!hidden);
  };
  $('#prev').onclick = () => show(index-1);
  $('#next').onclick = () => show(index+1);
  $('#play').onclick = () => start(null,$('#play'));
  window.addEventListener('pagehide',stop);
  filter();
})();
