// Run from any directory with Node. No network access or installed modules needed.
const {readFileSync,statSync,readdirSync} = require('node:fs');
const {join} = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const root = join(__dirname,'..');
const read = file => readFileSync(join(root,file),'utf8');
const html = read('index.html');
const cards = JSON.parse(html.split('// Each sentence is an independent tap target.')[1]
  .split('var cards = ')[1].split(';\n        var root =')[0]);
const groups = [];
const window = {};
for(const m of html.matchAll(/var WORD_GROUPS(?:_\d+)? = (\[[\s\S]*?\]);/g)) {
  groups.push(...vm.runInNewContext(m[1],{}, {timeout:1000}));
}
for (const file of ['assets/ielts45.js','assets/vocab60.js']) {
  vm.runInNewContext(read(file),{window},{timeout:1000});
}
groups.push(...window.IELTS45.groups,...window.VOCAB60.groups);
const words = new Set(groups.flatMap(g => g.words.map(w=>w[0].toLowerCase())));
const split = s=>s.toLowerCase().match(/[a-z]+(?:[-'][a-z]+)*/g)||[];
// Exclude high-frequency function words and conversational fillers for the additional-word check.
const stop = new Set(`a about after all also am an and another any are as at back be been before being both but by can could did do does during each for from had has have he her here hers him his how i if in into is it its just many may me might more most much must my myself no nor not now of off oh okay on only or other our out please really she should so some sure than that the their them then there these they this those through to too unless until up us very was we well were what when where whether which while who why will with would yeah yes you your yours`.split(/\s+/));
const seen = new Set(), phrases = new Set(), found = new Set(), content = new Set();
const extraCounts=[], independentCounts=[];
const counts = {}, frequency = {}, other = [], lengths = [0,0,0,0];
let total=0, hits=0, files=0, pairs=0;
function contains(card,phrase) {
  return card.lines.some(([,s])=>(' '+split(s).join(' ')+' ').includes(' '+phrase.toLowerCase()+' '));
}
assert.equal(cards.length,360);
assert.equal(groups.length,74);
cards.forEach((card,i)=>{
  const id=(i<4?'':'extended/')+'pc'+(i+1);
  assert.equal(card.id,id);
  assert(!phrases.has(card.phrase),card.phrase);
  phrases.add(card.phrase);
  assert(card.zh && card.category && contains(card,card.phrase),card.phrase);
  counts[card.category]=(counts[card.category]||0)+1;
  const extras=new Set(), target=split(card.phrase);
  assert(['AB','ABB'].includes(card.lines.map(l=>l[0]).join('')));
  for(const [,text,zh] of card.lines){
    const tokens=split(text);
    assert(zh && tokens.length<=10 && tokens.length>0 && !seen.has(text.toLowerCase()),text);
    seen.add(text.toLowerCase());
    lengths[Math.floor(i/90)]+=tokens.length;
    for(const w of tokens){
      total++;
      if(!words.has(w))continue;
      hits++;
      found.add(w);
      if(stop.has(w))continue;
      content.add(w);
      if(!target.includes(w))extras.add(w);
    }
  }
  assert(extras.size,card.phrase);
  extraCounts.push(extras.size);
  const partner=split(cards[i^1].phrase);
  independentCounts.push([...extras].filter(w=>!partner.includes(w)).length);
  for (const w of extras) frequency[w]=(frequency[w]||0)+1;
  for(let j=0;j<=card.lines.length;j++){
    const path=join(root,'assets/audio/phrase_cards/aria25',id+'_'+j+'.mp3');
    assert(statSync(path).size>1800,path);
    files++;
  }
  if(!contains(card,cards[i^1].phrase)) other.push(i+1);
  if(i%2===1){
    assert(contains(card,cards[i-1].phrase)||contains(cards[i-1],card.phrase),card.phrase);
    pairs++;
  }
});
const topics=groups.filter(g=>g.words.some(w=>found.has(w[0].toLowerCase()))).length;
assert.equal(topics,74);
assert.equal(Object.keys(counts).length,10);
assert.equal(files,15+readdirSync(join(root,'assets/audio/phrase_cards/aria25/extended')).length);
function distribution(ns){
  return {mean:+(ns.reduce((a,b)=>a+b,0)/ns.length).toFixed(2),
    median:ns.slice().sort((a,b)=>a-b)[Math.floor(ns.length/2)],
    atLeastOne:ns.filter(n=>n>=1).length,atLeastThree:ns.filter(n=>n>=3).length};
}
console.log({entries:groups.reduce((n,g)=>n+g.words.length,0),uniqueEntries:words.size,
  outsideTarget:distribution(extraCounts),outsideBoth:distribution(independentCounts)});
console.log({cards:cards.length, pairs, adjacentExact:cards.length-other.length,
  sentences:seen.size, files, topics, total, hits, types:found.size, filtered:content.size,
  counts, meanWordsByQuarter:lengths.map(n=>+(n/90).toFixed(2)),
  topExtraWords:Object.entries(frequency).sort((a,b)=>b[1]-a[1]).slice(0,10)});
