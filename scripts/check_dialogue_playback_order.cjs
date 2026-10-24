const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const html = fs.readFileSync(path.resolve(__dirname, '..', 'index.html'), 'utf8');

test('情景拓展（4）在小对话（3）之前朗读，并与页面显示顺序一致', () => {
  const begin = html.indexOf('var miniCount = card._dlgEl && card._dlgEl._ids');
  const final = 'card._fullEls.splice.apply(card._fullEls, [beforeMini, 0].concat(review._els));';
  const end = html.indexOf(final, begin);
  assert.ok(begin > 0 && end > begin, 'production playback insertion must exist');
  const card = {
    _dlgEl: { _ids: ['mini-A', 'mini-B'] },
    _fullIds: ['word', 'sentence', 'mini-A', 'mini-B'],
    _fullEls: ['wordRow', 'sentenceRow', 'miniRowA', 'miniRowB']
  };
  const review = { _ids: ['scene-A', 'scene-B'], _els: ['sceneRowA', 'sceneRowB'] };
  vm.runInNewContext(html.slice(begin, end + final.length), { card, review });
  assert.deepEqual(card._fullIds, ['word', 'sentence', 'scene-A', 'scene-B', 'mini-A', 'mini-B']);
  assert.deepEqual(card._fullEls, ['wordRow', 'sentenceRow', 'sceneRowA', 'sceneRowB', 'miniRowA', 'miniRowB']);
});

test('情景拓展与小对话之间的间隔仍然是两秒', () => {
  assert.match(html, /if \(i > 0\) breaks\.push\(offset - 1\)/);
  assert.match(html, /breaks\.indexOf\(i\) >= 0 \? 2000 : 240/);
  assert.match(html, /dialogueBreaks\.indexOf\(i\) >= 0 \? 2000 : 280/);
});
