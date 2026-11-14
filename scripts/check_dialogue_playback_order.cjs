const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const html = fs.readFileSync(path.resolve(__dirname, '..', 'index.html'), 'utf8');

test('情景拓展（4）在小对话（3）之前朗读，并与页面显示顺序一致', () => {
  const begin = html.indexOf('var miniCount=card._dlgEl && card._dlgEl._ids');
  const final = 'card._fullEls.splice.apply(card._fullEls,[beforeMini,0].concat(scene._els));';
  const end = html.indexOf(final, begin);
  assert.ok(begin > 0 && end > begin, 'production playback insertion must exist');
  const card = {
    _dlgEl: { _ids: ['mini-A', 'mini-B'] },
    _fullIds: ['word', 'sentence', 'mini-A', 'mini-B'],
    _fullEls: ['wordRow', 'sentenceRow', 'miniRowA', 'miniRowB']
  };
  const scene = { _ids: ['scene-A', 'scene-B'], _els: ['sceneRowA', 'sceneRowB'] };
  vm.runInNewContext(html.slice(begin, end + final.length), { card, scene });
  assert.deepEqual(card._fullIds, ['word', 'sentence', 'scene-A', 'scene-B', 'mini-A', 'mini-B']);
  assert.deepEqual(card._fullEls, ['wordRow', 'sentenceRow', 'sceneRowA', 'sceneRowB', 'miniRowA', 'miniRowB']);
});

test('对话 A/B 停一秒，两段之间停一点五秒', () => {
  assert.match(html, /first === second \? 1000 : 1500/);
  assert.match(html, /wordCardGapAt\(els,i,240\)/);
  assert.match(html, /wordCardGapAt\(card\._fullEls,i,280\)/);
  assert.match(html, /return dialogueGapAt\(els, index, normalGap\);/);
});

test('词卡整卡读：单词后停 1.5 秒读例句，例句后停 2 秒进入对话', () => {
  assert.match(html, /var WORD_TO_EXAMPLE_GAP = 1500;/);
  assert.match(html, /var EXAMPLE_TO_DIALOGUE_GAP = 2000;/);
});
