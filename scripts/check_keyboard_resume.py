#!/usr/bin/env python3
"""Browser smoke checks for Space-to-play and local-only resume history.

Requires Playwright for Python and a locally installed Google Chrome.
Does not contact the production server or send real audio to speakers.
"""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import threading

from playwright.sync_api import sync_playwright
from chrome_path import CHROME_PATH


ROOT = Path(__file__).resolve().parents[1]
CHROME = CHROME_PATH


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def run():
    server = ThreadingHTTPServer(
        ("127.0.0.1", 0), partial(Handler, directory=str(ROOT))
    )
    worker = threading.Thread(target=server.serve_forever, daemon=True)
    worker.start()
    errors = []
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=CHROME, headless=True)
            context = browser.new_context()
            page = context.new_page()
            page.on("pageerror", lambda e: errors.append(str(e)))
            address = "http://127.0.0.1:%d/" % server.server_port
            page.goto(address, wait_until="domcontentloaded")
            assert page.evaluate("ALL_WORDS.length") == 1675
            assert page.evaluate("""() => ALL_WORDS.every(w =>
              WORD_DIALOGUES[w[0].toLowerCase()] &&
              WORD_DIALOGUES[w[0].toLowerCase()].length >= 2
            )"""), "Every baseline and IELTS word must have at least two spoken dialogue turns"
            assert page.evaluate("""() => {
              var words = window.IELTS45.groups.reduce(function(a,g){return a.concat(g.words);}, []);
              return words.length === 767 && words.every(function(w){
                return WORD_DIALOGUES[w[0]].length >= 2 &&
                  WORD_CARD_BY_ID[w[3]]._dlgEl &&
                  WORD_CARD_BY_ID[w[3]]._fullIds.length >= 4;
              });
            }"""), "Supplemental word cards must all include two-voice dialogues"

            # Topic playback is scoped to the specific group and includes all
            # the card dialogue clips, not the entire batch or global word list.
            page.locator("#entry-words").click()
            page.locator(".word-thumb").nth(619).click()
            assert "家庭人物与个人信息" in page.locator("#pager-topic-count").text_content()
            scope = page.evaluate("""() => {
              var card = pagerState.cards[pagerState.idx];
              return [card._topicCards.length, pagerState.cards.length,
                card._topicCards.every(c => c._fullIds.length >= 4)];
            }""")
            assert scope[0] > 1 and scope[0] < scope[1] and scope[2], scope
            token = page.evaluate("playToken")
            page.locator("#pager-topic-once").click()
            assert page.evaluate("playToken") > token
            assert page.locator("#pager-topic-once").evaluate("(el) => el.classList.contains('on')")
            page.keyboard.press("ArrowRight")
            assert not page.locator("#pager-topic-once").evaluate("(el) => el.classList.contains('on')")
            page.locator("#pager-topic-loop").click()
            assert page.locator("#pager-topic-loop").evaluate("(el) => el.classList.contains('on')")
            page.locator("#pager-topic-loop").click()
            assert not page.locator("#pager-topic-loop").evaluate("(el) => el.classList.contains('on')")
            page.locator("#pager-close").click()

            # Switching sections moves focus from the tab to the content;
            # a plain Space must trigger audio immediately.
            page.locator("#tab-words").click()
            before = page.evaluate("playToken")
            page.keyboard.press("Space")
            assert page.evaluate("playToken") > before
            page.locator("#pager-close").click()
            page.locator("#view-words [data-back]").click()

            # Words: a key press acts like full-card playback and the second page is saved.
            page.locator("#entry-words").click()
            page.locator(".word-thumb").first.click()
            assert page.locator("#pager").is_visible()
            first = page.evaluate("playToken")
            page.keyboard.press("Space")
            assert page.evaluate("playToken") > first
            page.keyboard.press("ArrowRight")
            assert page.locator("#pager-count").inner_text().startswith("2 / ")
            chosen_key = page.evaluate("JSON.parse(localStorage.getItem(HISTORY_KEY)).key")
            page.reload(wait_until="domcontentloaded")
            assert not page.locator("#pager").is_visible(), "Startup should remain on the home page"
            assert page.evaluate("JSON.parse(localStorage.getItem(HISTORY_KEY)).key") == chosen_key
            # History stays available on demand once a learning card is opened.
            page.locator("#entry-words").click()
            page.locator(".word-thumb").first.click()
            page.locator("#pager-history").click()
            assert page.locator("#pager-history-panel").is_visible()
            assert page.locator("#pager-history-items button").count() > 0
            page.locator("#pager-history").click()
            before = page.evaluate("playToken")
            page.keyboard.press("Space")
            assert page.evaluate("playToken") > before

            # Typing a space remains normal input, without starting playback.
            page.evaluate("""() => {
                const input = document.createElement('input');
                input.id = 'check-input'; document.body.appendChild(input);
                input.focus();
            }""")
            before = page.evaluate("playToken")
            page.keyboard.press("Space")
            assert page.locator("#check-input").input_value() == " "
            assert page.evaluate("playToken") == before

            # Native button Space behavior still works.
            page.locator("#pager-close").focus()
            page.keyboard.press("Space")
            assert not page.locator("#pager").is_visible()

            # Mini-dialogue is inside the word card, not a separate page.
            page.locator("#tab-words").click()
            page.locator(".word-thumb").nth(620).click()
            card_idx = page.evaluate("pagerState.idx")
            audio_bubble = page.locator("#pager .pager-slide").nth(card_idx).locator(".word-card .card-dlg .bubble").nth(1)
            audio_bubble.click()
            assert page.evaluate("lastPlace.kind") == "pager"
            page.reload(wait_until="domcontentloaded")
            assert not page.locator("#pager").is_visible()
            assert page.evaluate("lastPlace.kind") == "pager"
            page.locator("#tab-words").click()
            page.locator(".word-thumb").nth(620).click()
            assert page.locator("#pager .pager-slide").nth(card_idx).locator(".word-card .card-dlg").count() == 1
            before = page.evaluate("playToken")
            page.locator("#pager").focus()
            page.keyboard.press("Space")
            assert page.evaluate("playToken") > before

            # Drill: restore the selected variation.
            if page.locator("#pager").is_visible():
                page.locator("#pager-close").click()
            page.locator("#tab-words").click()
            page.locator(".topic-section .drill").nth(1).locator(".chip").nth(3).click()
            page.reload(wait_until="domcontentloaded")
            assert not page.locator("#pager").is_visible()
            assert page.evaluate("lastPlace.kind") == "drill"
            page.locator("#tab-words").click()
            page.locator(".topic-section .drill").nth(1).locator(".chip").nth(3).click()
            assert page.locator(".topic-section .drill").nth(1).locator(".chip").nth(3).evaluate(
                "(el) => el.classList.contains('on')"
            )

            # Review queue and last card survive reload.
            page.locator("#tab-flashcards").click()
            page.locator("#fc-card").click()
            page.locator("#fc-know").click()
            word_id = page.evaluate("current[3]")
            mastered = page.evaluate("mastered")
            page.reload(wait_until="domcontentloaded")
            assert page.evaluate("current[3]") == word_id
            assert page.evaluate("mastered") == mastered == 1
            before = page.evaluate("playToken")
            page.keyboard.press("Space")
            assert page.evaluate("playToken") > before
            assert not errors, errors[:4]

            # All topics have a navigable directory, a relevant dialogue,
            # and an automatic replacement / question-and-answer panel.
            page.locator("#tab-words").click()
            assert page.locator(".topic-section").count() == 74
            assert page.locator(".topic-link").count() == 74
            assert page.locator(".topic-directory-batch").count() == 22
            assert page.locator("#topic-directory details").count() == 0
            assert page.locator(".topic-link:visible").count() == 74
            assert page.locator(".topic-directory-number").all_inner_texts() == [
                "%02d" % n for n in range(1, 23)
            ]
            assert page.evaluate("""() => Object.values(WORD_DIALOGUES).every(
              lines => ANSWER_AUDIO_IDS[lines[1][2]] &&
                audioUrl(lines[1][2]).includes('audio/answers/')
            )""")
            assert page.locator(".topic-section .practice-panel").count() == 0
            assert page.evaluate("""() => {
              var original = TOPIC_RECORDS.slice(0, 59);
              var added = TOPIC_RECORDS.slice(59);
              return original.length === 59 && added.length === 15 &&
                original.every(function (t) {
                  return !t.noSubstitution && t.sceneHolder.children.length > 0 &&
                    (!t.practice || t.practice.deck.length >= 3);
                }) &&
                added.every(function (t) {
                  return t.noSubstitution && !t.practice &&
                    t.group.words.every(function (w) {
                      var key = w[0].toLowerCase();
                      var sentence = WORD_SENTENCES[key];
                      var dialogue = WORD_DIALOGUES[key];
                      return sentence && sentence[2] && dialogue && dialogue.length >= 2;
                    });
                });
            }"""), "Original topics keep their scenes; topics 60–74 keep pack cards and have no substitution drill"
            assert not page.locator("#tab-dialogues").count()
            assert not page.locator("#tab-drills").count()
            page.locator("#topic-search").fill("环境")
            assert 0 < page.locator(".topic-link:visible").count() < 74
            page.locator("#topic-search").fill("")
            first_practice = page.locator(".topic-section .practice-panel").first
            first_practice.locator(".practice-auto-words").click()
            assert first_practice.locator(".practice-auto-words").evaluate(
                "(el) => el.classList.contains('on')"
            )
            first_practice.locator(".practice-stop").click()
            first_practice.locator(".practice-auto-qa").click()
            assert first_practice.locator(".practice-auto-qa").evaluate(
                "(el) => el.classList.contains('on')"
            )
            first_practice.locator(".practice-stop").click()
            first_practice.locator(".practice-option").nth(2).click()
            assert page.evaluate("lastPlace.kind") == "topicPractice"
            page.reload(wait_until="domcontentloaded")
            assert not page.locator("#pager").is_visible()
            assert page.evaluate("lastPlace.kind") == "topicPractice"
            page.locator("#tab-words").click()
            page.locator(".topic-section .practice-panel").first.locator(".practice-option").nth(2).click()
            assert page.locator(".topic-section .practice-panel").first.locator(".practice-turn.answer").is_visible()

            # The controls remain usable on narrow mobile viewports.
            page.set_viewport_size({"width": 390, "height": 844})
            page.locator("#tab-words").click()
            page.locator(".word-thumb").nth(620).click()
            assert page.locator("#pager-topic-once").is_visible()
            assert page.locator("#pager-topic-loop").is_visible()
            page.locator("#pager-topic-loop").click()
            assert page.locator("#pager-topic-loop").evaluate(
                "(el) => el.classList.contains('on')"
            )
            page.locator("#pager-close").click()
            context.close()
            browser.close()
        print("PASS: words, Space playback, pager resume, inputs, native buttons,"
              " dialogue line, drill option, review queue, and no JS page errors")
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    run()
