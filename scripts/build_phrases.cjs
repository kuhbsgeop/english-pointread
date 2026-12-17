// Build the standalone web preview. Usage: node scripts/build_phrases.cjs /tmp/site/phrases
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const {createHash} = require('node:crypto');
process.chdir(path.join(__dirname, '..'));
const out = process.argv[2];
assert(out && path.isAbsolute(out) && !fs.existsSync(out), 'Use a new absolute output directory');
const read = name => fs.readFileSync(name, 'utf8');
const groups = [];
const window = {};
for (const m of read('index.html').matchAll(/var WORD_GROUPS(?:_\d+)? = (\[[\s\S]*?\]);/g)) {
  groups.push(...vm.runInNewContext(m[1], {}, {timeout:1000}));
}
for (const key of ['ielts45','vocab60']) {
  vm.runInNewContext(read('assets/'+key+'.js'), {window}, {timeout:1000});
}
groups.push(...window.IELTS45.groups, ...window.VOCAB60.groups);
assert.equal(groups.length,74);

const categories = ['动词短语','固定搭配','口语语块','介词短语','形容词搭配','地道习语','逻辑衔接','程度与频率','同义替换','场景表达'];
const synonyms = {
  'give me a hand':'help me', 'get better at':'improve at', 'look after':'take care of',
  'cut down on':'reduce', 'go for':'choose', 'hand in':'submit',
  'take into account':'consider', 'put up with':'tolerate', 'stick with':'continue using',
  'play a role in':'influence'
};
const samples = [1,34,99];
const phrases = new Set(), sentences = new Set(), words = new Set(), topics = new Set(), files = [];
const cards = read('data/phrases.txt').trim().split(/\r?\n/).map((row,index) => {
  const [cat,keys,phrase,zh,...lines] = row.split('|');
  const id = index+1;
  const category = categories[+cat-1];
  assert(category && phrase && zh && [2,4].includes(lines.length) && lines.every(Boolean),row);
  assert(!phrases.has(phrase.toLowerCase()),phrase);
  phrases.add(phrase.toLowerCase());
  const en = lines.filter((_,i)=>i%2===0);
  for (const text of en) {
    assert(!sentences.has(text.toLowerCase()),text);
    sentences.add(text.toLowerCase());
  }
  const contains = word => en.some(s=>new RegExp('\\b'+word+'\\b','i').test(s));
  assert(contains(phrase),row);
  const review = keys.split(',').map(key=>{
    const [topic,term] = key.split(':');
    assert(contains(term) && !words.has(term),key);
    words.add(term);
    topics.add(+topic);
    const [,ipa,meaning,audio] = groups[topic-1].words.find(w=>w[0]===term);
    const file = topic<=40 ? audio+'.mp3' : (topic<=59?'ielts45/':'vocab60/')+audio+'.m4a';
    assert(fs.statSync('assets/audio/'+file).size>1000,file);
    return {topic,term,ipa,meaning,file};
  });
  const synonym = synonyms[phrase];
  assert.equal(!!synonym,cat==='9',phrase);
  let audio;
  if(samples.includes(id)){
    audio = [phrase,...en].map((text,i)=>{
      const voice = i===2 ? 'en-US-GuyNeural' : 'en-US-AriaNeural';
      const file = 'audio/'+createHash('sha256').update(text+voice).digest('hex').slice(0,16)+'.mp3';
      assert(fs.statSync('phrases/'+file).size>2000,file);
      files.push(file);
      return file;
    });
  }
  return {id,category,phrase,zh,review,lines,synonym,audio};
});
assert.equal(topics.size,74);
assert.equal(cards.length,100);
for (let i=0;i<cards.length;i+=10) assert.equal(new Set(cards.slice(i,i+10).map(x=>x.category)).size,10);
const lengths = cards.map(c=>c.lines.filter((_,i)=>i%2===0).join(' ').split(' ').length);
const means = [0,25,50,75].map(i=>lengths.slice(i,i+25).reduce((a,b)=>a+b)/25);
assert(means.every((x,i)=>!i||x>means[i-1]));
assert.equal(files.length,7);
fs.mkdirSync(path.join(out,'audio'),{recursive:true});
for (const file of [...files,'index.html','style.css','player.js']) fs.copyFileSync('phrases/'+file,path.join(out,file));
fs.writeFileSync(path.join(out,'deck.js'),'window.phraseDeck = '+JSON.stringify({cards,categories,samples})+';\n');
console.log({cards:cards.length,dialogues:cards.filter(c=>c.lines.length===4).length,review:words.size,topics:topics.size,means,samples});
