#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build vocab-expansion outputs and run quality checks. Does not touch live app source."""

from __future__ import annotations

import json
import re
import sys
from collections import defaultdict
from pathlib import Path

from words_data import TOPICS, add_ids, slug
from cards_60_66 import CARDS as CARDS_A
from cards_67_74 import CARDS as CARDS_B

ROOT = Path(__file__).resolve().parent
EXISTING_PATH = ROOT / "_existing_lemmas.json"
CARDS = {**{k.lower(): v for k, v in CARDS_A.items()}, **{k.lower(): v for k, v in CARDS_B.items()}}

IRREGULAR = {
    # verbs
    "was": "be", "were": "be", "am": "be", "is": "be", "are": "be",
    "been": "be", "being": "be",
    "has": "have", "had": "have", "having": "have",
    "does": "do", "did": "do", "doing": "do", "done": "do",
    "goes": "go", "went": "go", "gone": "go", "going": "go",
    "comes": "come", "came": "come", "coming": "come",
    "gets": "get", "got": "get", "gotten": "get", "getting": "get",
    "makes": "make", "made": "make", "making": "make",
    "takes": "take", "took": "take", "taken": "take", "taking": "take",
    "gives": "give", "gave": "give", "given": "give", "giving": "give",
    "sees": "see", "saw": "see", "seen": "see", "seeing": "see",
    "knows": "know", "knew": "know", "known": "know", "knowing": "know",
    "thinks": "think", "thought": "think", "thinking": "think",
    "feels": "feel", "felt": "feel", "feeling": "feel",
    "says": "say", "said": "say", "saying": "say",
    "tells": "tell", "told": "tell", "telling": "tell",
    "becomes": "become", "became": "become", "becoming": "become",
    "begins": "begin", "began": "begin", "begun": "begin", "beginning": "begin",
    "buys": "buy", "bought": "buy", "buying": "buy",
    "brings": "bring", "brought": "bring", "bringing": "bring",
    "pays": "pay", "paid": "pay", "paying": "pay",
    "spends": "spend", "spent": "spend", "spending": "spend",
    "sends": "send", "sent": "send", "sending": "send",
    "leaves": "leave", "left": "leave", "leaving": "leave",
    "keeps": "keep", "kept": "keep", "keeping": "keep",
    "sleeps": "sleep", "slept": "sleep", "sleeping": "sleep",
    "writes": "write", "wrote": "write", "written": "write", "writing": "write",
    "reads": "read", "reading": "read",
    "meets": "meet", "met": "meet", "meeting": "meet",
    "wins": "win", "won": "win", "winning": "win",
    "loses": "lose", "lost": "lose", "losing": "lose",
    "builds": "build", "built": "build", "building": "build",
    "chooses": "choose", "chose": "choose", "chosen": "choose", "choosing": "choose",
    "grows": "grow", "grew": "grow", "grown": "grow", "growing": "grow",
    "holds": "hold", "held": "hold", "holding": "hold",
    "sits": "sit", "sat": "sit", "sitting": "sit",
    "stands": "stand", "stood": "stand", "standing": "stand",
    "hears": "hear", "heard": "hear", "hearing": "hear",
    "speaks": "speak", "spoke": "speak", "spoken": "speak", "speaking": "speak",
    "sings": "sing", "sang": "sing", "sung": "sing", "singing": "sing",
    "swims": "swim", "swam": "swim", "swum": "swim", "swimming": "swim",
    "runs": "run", "ran": "run", "running": "run",
    "breaks": "break", "broke": "break", "broken": "break", "breaking": "break",
    "catches": "catch", "caught": "catch", "catching": "catch",
    "teaches": "teach", "taught": "teach", "teaching": "teach",
    "learns": "learn", "learnt": "learn", "learned": "learn", "learning": "learn",
    "sells": "sell", "sold": "sell", "selling": "sell",
    "costs": "cost", "costing": "cost",
    "puts": "put", "putting": "put",
    "lets": "let", "letting": "let",
    "hurts": "hurt", "hurting": "hurt",
    "cuts": "cut", "cutting": "cut",
    "hits": "hit", "hitting": "hit",
    "sets": "set", "setting": "set",
    "shuts": "shut", "shutting": "shut",
    "understands": "understand", "understood": "understand", "understanding": "understand",
    "means": "mean", "meant": "mean", "meaning": "mean",
    "shows": "show", "showed": "show", "shown": "show", "showing": "show",
    "finds": "find", "found": "find", "finding": "find",
    "eats": "eat", "ate": "eat", "eaten": "eat", "eating": "eat",
    "drinks": "drink", "drank": "drink", "drunk": "drink", "drinking": "drink",
    "drives": "drive", "drove": "drive", "driven": "drive", "driving": "drive",
    "rides": "ride", "rode": "ride", "ridden": "ride", "riding": "ride",
    "flies": "fly", "flew": "fly", "flown": "fly", "flying": "fly",
    "falls": "fall", "fell": "fall", "fallen": "fall", "falling": "fall",
    "rises": "rise", "rose": "rise", "risen": "rise", "rising": "rise",
    "draws": "draw", "drew": "draw", "drawn": "draw", "drawing": "draw",
    "wears": "wear", "wore": "wear", "worn": "wear", "wearing": "wear",
    "sells": "sell",
    "lends": "lend", "lent": "lend", "lending": "lend",
    "borrows": "borrow", "borrowed": "borrow", "borrowing": "borrow",
    "feels": "feel",
    "smells": "smell", "smelt": "smell", "smelled": "smell",
    "wakes": "wake", "woke": "wake", "woken": "wake",
    "hides": "hide", "hid": "hide", "hidden": "hide",
    "leads": "lead", "led": "lead", "leading": "lead",
    "feeds": "feed", "fed": "feed",
    "fights": "fight", "fought": "fight",
    "lays": "lay", "laid": "lay",
    "lies": "lie", "lay": "lie", "lain": "lie", "lying": "lie",
    "saves": "save", "saved": "save", "saving": "save",
    "lives": "live", "lived": "live", "living": "live",
    "works": "work", "worked": "work", "working": "work",
    "uses": "use", "used": "use", "using": "use",
    "tries": "try", "tried": "try", "trying": "try",
    "studies": "study", "studied": "study", "studying": "study",
    "plays": "play", "played": "play", "playing": "play",
    "stays": "stay", "stayed": "stay", "staying": "stay",
    "helps": "help", "helped": "help", "helping": "help",
    "needs": "need", "needed": "need", "needing": "need",
    "wants": "want", "wanted": "want", "wanting": "want",
    "likes": "like", "liked": "like", "liking": "like",
    "loves": "love", "loved": "love", "loving": "love",
    "hates": "hate", "hated": "hate",
    "looks": "look", "looked": "look", "looking": "look",
    "seems": "seem", "seemed": "seem",
    "happens": "happen", "happened": "happen",
    "opens": "open", "opened": "open", "opening": "open",
    "closes": "close", "closed": "close", "closing": "close",
    "starts": "start", "started": "start", "starting": "start",
    "stops": "stop", "stopped": "stop", "stopping": "stop",
    "washes": "wash", "washed": "wash", "washing": "wash",
    "cleans": "clean", "cleaned": "clean", "cleaning": "clean",
    "cooks": "cook", "cooked": "cook", "cooking": "cook",
    "calls": "call", "called": "call", "calling": "call",
    "asks": "ask", "asked": "ask", "asking": "ask",
    "answers": "answer", "answered": "answer",
    "waits": "wait", "waited": "wait", "waiting": "wait",
    "visits": "visit", "visited": "visit", "visiting": "visit",
    "travels": "travel", "travelled": "travel", "traveled": "travel", "travelling": "travel",
    "walks": "walk", "walked": "walk", "walking": "walk",
    "talks": "talk", "talked": "talk", "talking": "talk",
    "changes": "change", "changed": "change", "changing": "change",
    "arrives": "arrive", "arrived": "arrive", "arriving": "arrive",
    "returns": "return", "returned": "return", "returning": "return",
    "follows": "follow", "followed": "follow", "following": "follow",
    "protects": "protect", "protected": "protect", "protecting": "protect",
    "prevents": "prevent", "prevented": "prevent", "preventing": "prevent",
    "recovers": "recover", "recovered": "recover", "recovering": "recover",
    "provides": "provide", "provided": "provide", "providing": "provide",
    "requires": "require", "required": "require", "requiring": "require",
    "includes": "include", "included": "include", "including": "include",
    "supports": "support", "supported": "support", "supporting": "support",
    "agrees": "agree", "agreed": "agree", "agreeing": "agree",
    "explains": "explain", "explained": "explain", "explaining": "explain",
    "describes": "describe", "described": "describe", "describing": "describe",
    "reduces": "reduce", "reduced": "reduce", "reducing": "reduce",
    "increases": "increase", "increased": "increase", "increasing": "increase",
    "decreases": "decrease", "decreased": "decrease",
    "develops": "develop", "developed": "develop", "developing": "develop",
    "causes": "cause", "caused": "cause", "causing": "cause",
    "allows": "allow", "allowed": "allow", "allowing": "allow",
    "offers": "offer", "offered": "offer", "offering": "offer",
    "accepts": "accept", "accepted": "accept", "accepting": "accept",
    "receives": "receive", "received": "receive", "receiving": "receive",
    "introduces": "introduce", "introduced": "introduce",
    "prefers": "prefer", "preferred": "prefer", "preferring": "prefer",
    "enjoys": "enjoy", "enjoyed": "enjoy", "enjoying": "enjoy",
    "suggests": "suggest", "suggested": "suggest",
    "recommends": "recommend", "recommended": "recommend",
    "remembers": "remember", "remembered": "remember",
    "forgets": "forget", "forgot": "forget", "forgotten": "forget",
    "decides": "decide", "decided": "decide", "deciding": "decide",
    "believes": "believe", "believed": "believe", "believing": "believe",
    "appears": "appear", "appeared": "appear", "appearing": "appear",
    "continues": "continue", "continued": "continue",
    "creates": "create", "created": "create", "creating": "create",
    "improves": "improve", "improved": "improve",
    "organises": "organise", "organised": "organise",
    "recycles": "recycle", "recycled": "recycle", "recycling": "recycle",
    "repairs": "repair", "repaired": "repair",
    "damages": "damage", "damaged": "damage", "damaging": "damage",
    "shares": "share", "shared": "share", "sharing": "share",
    "joins": "join", "joined": "join", "joining": "join",
    "fails": "fail", "failed": "fail",
    "passes": "pass", "passed": "pass", "passing": "pass",
    "reaches": "reach", "reached": "reach",
    "remains": "remain", "remained": "remain",
    "compares": "compare", "compared": "compare",
    "discusses": "discuss", "discussed": "discuss", "discussing": "discuss",
    "influences": "influence", "influenced": "influence",
    "controls": "control", "controlled": "control", "controlling": "control",
    "limits": "limit", "limited": "limit", "limiting": "limit",
    "votes": "vote", "voted": "vote", "voting": "vote",
    "protests": "protest", "protested": "protest", "protesting": "protest",
    "sponsors": "sponsor", "sponsored": "sponsor", "sponsoring": "sponsor",
    "persuades": "persuade", "persuaded": "persuade",
    "purchases": "purchase", "purchased": "purchase",
    "targets": "target", "targeted": "target",
    "observes": "observe", "observed": "observe", "observing": "observe",
    "invents": "invent", "invented": "invent",
    "analyses": "analyse", "analysed": "analyse", "analysing": "analyse",
    "contaminates": "contaminate", "contaminated": "contaminate", "contaminating": "contaminate",
    "affords": "afford", "afforded": "afford", "affording": "afford",
    "repays": "repay", "repaid": "repay", "repaying": "repay",
    "exchanges": "exchange", "exchanged": "exchange",
    "locks": "lock", "locked": "lock", "locking": "lock",
    "thanks": "thank", "thanked": "thank",
    # nouns / adjectives irregular
    "children": "child", "men": "man", "women": "woman",
    "teeth": "tooth", "feet": "foot", "mice": "mouse",
    "geese": "goose", "leaves": "leaf", "lives": "life",  # lives often verb; handled if live in lex
    "better": "good", "best": "good", "worse": "bad", "worst": "bad",
    "further": "far", "farther": "far", "furthest": "far",
    "less": "little", "least": "little",
    "more": "much", "most": "much",
    "these": "this", "those": "that",
    "us": "we", "them": "they", "him": "he", "her": "she", "me": "i",
    "my": "i", "your": "you", "his": "he", "its": "it", "our": "we", "their": "they",
    "mine": "i", "yours": "you", "hers": "she", "ours": "we", "theirs": "they",
    "myself": "i", "yourself": "you", "himself": "he", "herself": "she",
    "itself": "it", "ourselves": "we", "themselves": "they",
}

# Function / grammar words allowed even if not in the 1386.
GRAMMAR = {
    "a", "an", "the", "of", "in", "on", "at", "to", "for", "from", "with", "without",
    "into", "by", "as", "and", "but", "or", "so", "if", "because", "although", "though",
    "while", "whereas", "since", "unless", "until", "whether", "that", "when", "where",
    "why", "how", "who", "which", "what", "whom",
    "about", "over", "under", "before", "after", "up", "down", "out", "off", "through",
    "during", "among", "between", "within", "against", "across", "along", "around",
    "behind", "beside", "besides", "beyond", "despite", "except", "inside", "outside",
    "near", "like", "than", "via", "per", "toward", "towards", "onto", "upon", "above",
    "below", "among", "amid", "versus", "vs",
    "i", "you", "he", "she", "it", "we", "they", "me", "him", "her", "us", "them",
    "my", "your", "his", "its", "our", "their", "mine", "yours", "hers", "ours", "theirs",
    "myself", "yourself", "himself", "herself", "itself", "ourselves", "themselves",
    "this", "that", "these", "those", "there", "here",
    "am", "is", "are", "was", "were", "be", "been", "being",
    "have", "has", "had", "having", "do", "does", "did", "doing", "done",
    "can", "could", "would", "should", "will", "may", "might", "must", "shall", "cannot",
    "not", "no", "yes", "ok", "oh", "well", "please", "thanks", "thank", "sorry", "hello",
    "already", "still", "yet", "just", "also", "only", "even", "quite", "rather", "almost",
    "enough", "too", "very", "really", "ever", "again", "once", "twice", "then", "now",
    "always", "never", "often", "usually", "sometimes", "else", "own", "same", "such",
    "all", "some", "any", "many", "much", "more", "most", "less", "little", "few",
    "several", "both", "each", "every", "another", "other", "others", "either", "neither",
    "one", "ones", "two", "first", "next", "last", "lot", "lots",
    "let", "lets", "let's", "shall",
    "mr", "mrs", "ms", "dr", "ok",
}

CONTRACTIONS = {
    "i'm": ["i", "am"], "you're": ["you", "are"], "he's": ["he", "is"], "she's": ["she", "is"],
    "it's": ["it", "is"], "we're": ["we", "are"], "they're": ["they", "are"],
    "i've": ["i", "have"], "you've": ["you", "have"], "we've": ["we", "have"], "they've": ["they", "have"],
    "i'll": ["i", "will"], "you'll": ["you", "will"], "he'll": ["he", "will"], "she'll": ["she", "will"],
    "we'll": ["we", "will"], "they'll": ["they", "will"], "it'll": ["it", "will"],
    "i'd": ["i", "would"], "you'd": ["you", "would"], "he'd": ["he", "would"], "she'd": ["she", "would"],
    "we'd": ["we", "would"], "they'd": ["they", "would"],
    "don't": ["do", "not"], "doesn't": ["does", "not"], "didn't": ["did", "not"],
    "isn't": ["is", "not"], "aren't": ["are", "not"], "wasn't": ["was", "not"], "weren't": ["were", "not"],
    "haven't": ["have", "not"], "hasn't": ["has", "not"], "hadn't": ["had", "not"],
    "can't": ["can", "not"], "cannot": ["can", "not"], "couldn't": ["could", "not"],
    "wouldn't": ["would", "not"], "shouldn't": ["should", "not"], "won't": ["will", "not"],
    "mustn't": ["must", "not"], "let's": ["let", "us"],
    "there's": ["there", "is"], "here's": ["here", "is"], "that's": ["that", "is"],
    "what's": ["what", "is"], "who's": ["who", "is"], "where's": ["where", "is"],
    "they're": ["they", "are"],
}

# Proper-name / calendar tokens allowed even before taught if they appear as the month name itself, etc.
PROPER = {
    "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday",
    "january", "february", "march", "april", "may", "june", "july", "august",
    "september", "october", "november", "december",
}


def tokenize(text: str) -> list[str]:
    text = text.lower()
    # split off possessives: grandmother's -> grandmother
    text = re.sub(r"([a-z]+)'s\b", r"\1", text)
    raw = re.findall(r"[a-z]+(?:-[a-z]+)+|[a-z]+(?:'[a-z]+)?", text)
    tokens = []
    for tok in raw:
        if tok in CONTRACTIONS:
            tokens.extend(CONTRACTIONS[tok])
        elif tok.endswith("n't") and tok[:-3] in {"do", "does", "did", "is", "are", "was", "were", "have", "has", "had", "can", "could", "would", "should", "must", "wo"}:
            base = "will" if tok == "won't" else tok[:-3]
            if base == "wo":
                base = "will"
            tokens.extend([base, "not"])
        else:
            tokens.append(tok)
    return tokens


def stem_candidates(tok: str) -> list[str]:
    cands = [tok]
    if tok in IRREGULAR:
        cands.append(IRREGULAR[tok])
    # hyphenated: mother-in-law stays; also try last segment
    if "-" in tok:
        cands.append(tok.replace("-", "_"))
        cands.extend(tok.split("-"))
    # plural / verb / adjective endings
    for suf, cut in (("ies", "y"), ("es", ""), ("s", ""), ("ing", ""), ("ed", ""),
                     ("er", ""), ("est", ""), ("ly", "")):
        if tok.endswith(suf) and len(tok) > len(suf) + 2:
            base = tok[: -len(suf)] + cut
            cands.append(base)
            cands.append(base + "e")  # involved -> involv + e; safer -> saf + e
            if len(base) > 3:
                cands.append(base[:-1])  # stopping -> stopp -> stop
            if suf == "es" and tok.endswith(("ches", "shes", "sses", "xes", "zes")):
                cands.append(tok[:-2])
    if tok.endswith("ies") and len(tok) > 4:
        cands.append(tok[:-3] + "y")
    return cands


def resolve(tok: str, lexicon: set[str]) -> str | None:
    if tok in lexicon:
        return tok
    if tok in GRAMMAR:
        return tok
    for c in stem_candidates(tok):
        if c in lexicon or c in GRAMMAR:
            return c
    return None


def audio_ids(topic_no: int, en: str):
    s = slug(en)
    return {
        "word": f"w{topic_no}_{s}",
        "sentence": f"ws{topic_no}_{s}",
        "d1": f"cwd{topic_no}_{s}_1",
        "d2": f"cwd{topic_no}_{s}_2",
    }


def load_existing() -> dict:
    return json.loads(EXISTING_PATH.read_text())


def build():
    existing = load_existing()
    existing_lemmas = {k.lower() for k in existing}
    topics = add_ids(TOPICS)

    # uniqueness
    new_lemmas = []
    lemma_to_topic = {}
    errors = []
    for t in topics:
        seen_in_topic = set()
        for en, ipa, zh, wid in t["words"]:
            key = en.lower()
            if key in existing_lemmas:
                errors.append(f"DUPLICATE vs 1–59: {en} (already in topic {existing[key]['no']} {existing[key]['name']})")
            if key in lemma_to_topic:
                errors.append(f"DUPLICATE inside pack: {en}")
            if key in seen_in_topic:
                errors.append(f"DUPLICATE in topic {t['no']}: {en}")
            if not ipa or not zh:
                errors.append(f"MISSING ipa/zh: {en}")
            if not re.fullmatch(r"w\d+_[a-z0-9_]+", wid):
                errors.append(f"BAD word id: {wid}")
            new_lemmas.append(key)
            lemma_to_topic[key] = t["no"]
            seen_in_topic.add(key)

    # cards completeness
    all_words = [(t["no"], t["name"], w) for t in topics for w in t["words"]]
    sentences = {}
    dialogues = {}
    missing_cards = []
    for no, name, (en, ipa, zh, wid) in all_words:
        key = en.lower()
        if key not in CARDS:
            missing_cards.append(en)
            continue
        card = CARDS[key]
        ids = audio_ids(no, en)
        if card["sentence"] if False else None:
            pass
        sen_en, sen_zh = card["en"], card["zh"]
        a_en, a_zh = card["a"]
        b_en, b_zh = card["b"]
        if not sen_en or not sen_zh or not a_en or not a_zh or not b_en or not b_zh:
            errors.append(f"INCOMPLETE card: {en}")
        # target word should appear in the example (allow regular inflections)
        sen_toks = tokenize(sen_en)
        target_ok = False
        for tok in sen_toks:
            if tok == en.lower():
                target_ok = True
                break
            for c in stem_candidates(tok):
                if c == en.lower():
                    target_ok = True
                    break
            if target_ok:
                break
        if not target_ok and en.lower() not in sen_en.lower():
            errors.append(f"TARGET not in example: {en} | {sen_en}")
        sentences[key] = [sen_en, sen_zh, ids["sentence"]]
        dialogues[key] = [
            [a_en, a_zh, ids["d1"]],
            [b_en, b_zh, ids["d2"]],
        ]
        if ids["word"] != wid:
            errors.append(f"ID mismatch {wid} vs {ids['word']}")

    if missing_cards:
        errors.append("MISSING CARDS: " + ", ".join(missing_cards))

    # lexicon of 1–74
    lexicon = set(existing_lemmas) | set(lemma_to_topic)
    # also allow plural lemmas that are themselves entries
    topic_words = {t["no"]: [w[0].lower() for w in t["words"]] for t in topics}
    topic_name = {t["no"]: t["name"] for t in topics}
    # earlier topics 1-59 plus new up to n
    def taught_before(topic_no: int) -> set[str]:
        s = set(existing_lemmas)
        for n in range(60, topic_no):
            s.update(topic_words[n])
        # earlier words in the same topic also count as taught once listed in the pack
        # (review within topic). We include the whole current topic as available
        # for review except we still require preview from next topics separately.
        s.update(topic_words[topic_no])
        return s

    def preview_set(topic_no: int) -> set[str]:
        s = set()
        for n in (topic_no + 1, topic_no + 2):
            if n in topic_words:
                s.update(topic_words[n])
        return s

    unknown_hits = []  # (word, token, sentence)
    preview_map_lines = ["# Preview / review map", "",
                         "For each new word, known (already-taught) content words and preview words (next one or two topics) found in the example + dialogue.",
                         ""]
    preview_missing = []
    preview_has = 0
    preview_total = 0
    topic_preview_stats = defaultdict(lambda: [0, 0])  # has, total

    for no, name, (en, ipa, zh, wid) in all_words:
        key = en.lower()
        card = CARDS[key]
        blob = " ".join([card["en"], card["a"][0], card["b"][0]])
        tokens = tokenize(blob)
        taught = taught_before(no)
        previews = preview_set(no)
        earlier_new = set()
        for n in range(60, no):
            earlier_new.update(topic_words[n])
        # topic 74 reviews earlier new topics
        known_found = []
        preview_found = []
        earlier_new_found = []
        unknown = []
        seen_known = set()
        seen_prev = set()
        seen_earlier = set()
        for tok in tokens:
            if tok == key or tok == en.lower():
                continue
            # skip if token is the target in a declined form
            resolved = resolve(tok, lexicon | GRAMMAR)
            if resolved == key:
                continue
            if resolved is None:
                # maybe proper month/day already in pack / names
                if tok in PROPER and tok in lexicon:
                    resolved = tok
                else:
                    unknown.append(tok)
                    continue
            # grammar?
            if resolved in GRAMMAR and resolved not in lexicon:
                continue
            if resolved in previews:
                if resolved not in seen_prev:
                    preview_found.append(resolved)
                    seen_prev.add(resolved)
            elif resolved in earlier_new:
                if resolved not in seen_earlier:
                    earlier_new_found.append(resolved)
                    seen_earlier.add(resolved)
            elif resolved in taught and resolved not in GRAMMAR:
                if resolved not in seen_known and resolved != key:
                    known_found.append(resolved)
                    seen_known.add(resolved)
            elif resolved in taught:
                pass
            elif resolved in lexicon:
                # later than n+2 — untaught future word, treat as unknown/leak
                src_topic = lemma_to_topic.get(resolved, existing.get(resolved, {}).get("no"))
                if isinstance(src_topic, int) and src_topic > no + 2:
                    unknown.append(f"{tok}->{resolved}[topic {src_topic}]")
                elif resolved not in GRAMMAR and resolved not in seen_known:
                    known_found.append(resolved)
                    seen_known.add(resolved)

        if unknown:
            unknown_hits.append((en, no, unknown, blob))

        preview_total += 1
        topic_preview_stats[no][1] += 1
        if no < 74:
            if preview_found:
                preview_has += 1
                topic_preview_stats[no][0] += 1
            else:
                preview_missing.append((no, en, blob))
        else:
            # last topic should recycle earlier new-topic words
            if earlier_new_found:
                preview_has += 1
                topic_preview_stats[no][0] += 1
            else:
                preview_missing.append((no, en, "NO earlier-new review | " + blob))

        preview_map_lines.append(f"## {no} {name} · {en}")
        preview_map_lines.append(f"- Example: {card['en']}")
        preview_map_lines.append(f"- Dialogue A: {card['a'][0]}")
        preview_map_lines.append(f"- Dialogue B: {card['b'][0]}")
        preview_map_lines.append("- Known / review: " + (", ".join(known_found[:24]) if known_found else "— (mostly grammar + target)"))
        if no < 74:
            preview_map_lines.append("- Preview (topic n+1 / n+2): " + (", ".join(preview_found) if preview_found else "**none**"))
        else:
            preview_map_lines.append("- Review of earlier new topics (60–73): " + (", ".join(earlier_new_found) if earlier_new_found else "**none**"))
        if earlier_new_found and no < 74:
            preview_map_lines.append("- Earlier new-topic review: " + ", ".join(earlier_new_found[:16]))
        preview_map_lines.append("")

    # write outputs
    topics_json = ROOT / "topics_60_74.json"
    topics_json.write_text(json.dumps(topics, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (ROOT / "sentences.json").write_text(json.dumps(sentences, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (ROOT / "dialogues.json").write_text(json.dumps(dialogues, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (ROOT / "preview_map.md").write_text("\n".join(preview_map_lines) + "\n", encoding="utf-8")

    # TSV
    tsv_lines = ["topic_no\ttopic_name\tword\tipa\tzh\tid"]
    for t in topics:
        for en, ipa, zh, wid in t["words"]:
            tsv_lines.append(f"{t['no']}\t{t['name']}\t{en}\t{ipa}\t{zh}\t{wid}")
    (ROOT / "words.tsv").write_text("\n".join(tsv_lines) + "\n", encoding="utf-8")

    # coverage report
    n_topics = len(topics)
    n_words = sum(len(t["words"]) for t in topics)
    counts = "\n".join(f"- {t['no']} {t['name']} — {len(t['words'])} words" for t in topics)
    preview_share = []
    for no in range(60, 75):
        has, total = topic_preview_stats[no]
        label = "preview n+1/n+2" if no < 74 else "review of topics 60–73"
        preview_share.append(f"- Topic {no} {topic_name[no]}: {has}/{total} cards have {label} ({(has/total*100 if total else 0):.0f}%)")

    dropped = """
## Words planned but dropped as duplicates (already in topics 1–59)
- **Colour / appearance:** green (topic 31), fair (topic 52, already “公平的”)
- **Calendar:** season (28), month (36), weekday (55), week (16), weekend (55)
- **Family:** relative, family, mother, father, sister, brother, son, daughter, husband, wife, baby, child, sibling, parent (so *parents* was not added as a separate card)
- **Food:** fruit, vegetable, egg, milk, rice, tea, chicken, beef, pork, potato, tomato, banana, orange, cheese, juice, snack, meal, sugar, salt, oil, coffee, breakfast, lunch, dinner, flavour, spicy, sweet, organic
- **Household already taught:** kitchen, bathroom, bedroom, door, window, floor, furniture, sofa, fridge, oven, lamp, ceiling, stairs, balcony, cupboard, shelf, wall, garden, deposit, rent, landlord, tenant
- **Emotions already taught:** nervous, lonely, proud, calm, busy, tired, hungry, happy, angry, worried, afraid, upset, confident, anxious, stressful, stress
- **Crime / law already taught:** crime, prison, punishment, police, law, criminal; *fine* exists as “好的（身体）” so it was not reused for a money penalty
- **Government already taught:** tax, policy, equality, poverty, immigration, rural, urban, citizen, public, authority, government, welfare, benefit, regulation, freedom, social, resident, funding
- **Media / consumption already taught:** advertisement, promote, influence, product, market, media, discount, famous
- **Science already taught:** experiment, theory, evidence, invention, method, data, technology, research, conclude, conclusion, innovation, engineer
- **Arts already taught:** novel, exhibition, gallery, performance, audience, culture, tradition, festival, creative, art, poem, painting, museum, concert, theatre, music, cultural
- **Environment already taught:** sustainable, renewable, conservation, habitat, ecosystem, carbon, organic, environment, climate, pollution, recycle, emission, deforestation, drought, species, wildlife, plastic, waste, flood, global, warming, reuse
- **Health already taught:** mental, nutrition, calorie, symptom, treatment, prescription, health, clinic, obesity, blood, hospital, medicine, patient, pharmacy, illness, disease, pain, recover, prevent, stress, obesity
- **Money already taught:** budget, interest, rent, investment, bank, deposit, salary, wage, income, expense, profit, wealth, landlord, tenant, fee, refund, cash, pay, cost, price
- **Not added as near-duplicates:** *emissions* (emission already exists); *reuse* already exists
"""

    gaps = """
## Remaining notable everyday / exam gaps (not filled in this pack)
These were left out to keep each topic focused, or they sit outside 60–74 themes:

- **Home objects still missing:** chair, cup, plate, bowl, bottle, box, clock, watch (the timepiece), pen, pair
- **Very common general nouns / verbs still missing:** person (singular of people), thing / something / anything / nothing / everything, place, area, part, end, back, front, top, side, find, tell, show, hear, become, begin, hold, hope, happen, seem, mean, watch (the verb), wish, finish
- **High-frequency modifiers still missing as cards:** beautiful, favourite, maybe, already, still, yet, soon, later, ago, even (used as grammar in sentences), most, same, other, another, such
- **Function / grammar holes in the original 1–59 list** (used as unavoidable grammar in this pack, not added as new topic cards): be / am / was / were / been, has / had, does / did, could / would / should / must / may / might, that / these / those / which, an, by, as, its, without, against
- **Money units and place names:** pound, euro, dollar; London / Britain / British (treated as proper names if needed later)
- **Other useful items:** birthday, ice, wet, empty, full, air, life, system, material, farmer, chemical, soil
- **Word-family follow-ons not added to avoid clutter:** treat (verb; treatment exists), diagnose (diagnosis was added), invent was added beside invention, analyse beside analysis
"""

    integration = """
## Integration note (do not edit live source in this pack)
This folder is a **content pack only**. It does not patch `src/index.html`, `ielts45.js`, or any audio.

To integrate later (separate task, with audio generation):

1. Append `topics_60_74.json` to the canonical topic list (`mac-export/制作材料/topics.json` and the in-app topic data).
2. Merge `sentences.json` into `WORD_SENTENCES` (or a later-topic examples map) using ids `ws60_red`, etc.
3. Merge `dialogues.json` into `WORD_DIALOGUES` using ids `cwd60_red_1` / `cwd60_red_2`.
4. Record audio for every new word, sentence and two-line dialogue before shipping.
5. Memory-palace images, if used for topics 1–59, will need a new batch for 60–74; do not reuse palaces that already depend on the old word lists.
6. Keep British spelling and IPA consistent with this pack (`colour`, `grey`, `trousers`, `autumn`, `yoghurt`, `fertiliser`, `analyse`).
"""

    report = f"""# Coverage report — 英语沟通过雅思 vocabulary expansion (topics 60–74)

## Counts
- New topics: **{n_topics}** (topics 60–74)
- New words: **{n_words}**
- Previous unique words (topics 1–59): **{len(existing_lemmas)}**
- New unique total if merged: **{len(existing_lemmas) + n_words}**

## Topic titles and word counts
{counts}

## Pedagogical check
- Duplicate lemmas vs topics 1–59 or inside the pack: **{'FAIL' if any('DUPLICATE' in e for e in errors) else 'PASS'}**
- Every word has IPA, Chinese, example, 2-line dialogue, matching audio ids: **{'FAIL' if missing_cards or any(x.startswith('MISSING') or x.startswith('INCOMPLETE') or x.startswith('BAD') or x.startswith('ID') or x.startswith('TARGET') for x in errors) else 'PASS'}**
- Preview / last-topic review coverage:
{chr(10).join(preview_share)}
- Overall cards with required preview (or topic-74 review): **{preview_has}/{preview_total} ({(preview_has/preview_total*100 if preview_total else 0):.0f}%)**
- Unknown content-word flags: **{len(unknown_hits)}** cards (see below if any)

{dropped}

{gaps}

{integration}

## Checker output
"""
    if errors:
        report += "\n### Errors\n" + "\n".join(f"- {e}" for e in errors) + "\n"
    else:
        report += "\nNo structural errors.\n"
    if unknown_hits:
        report += "\n### Unknown or too-early content words\n"
        for en, no, unk, blob in unknown_hits:
            report += f"- **{en}** (topic {no}): {', '.join(unk)}\n  - `{blob}`\n"
    else:
        report += "\nNo leftover unknown content words.\n"
    if preview_missing:
        report += "\n### Cards without a preview hook (or topic 74 without earlier-new review)\n"
        for no, en, blob in preview_missing:
            report += f"- Topic {no} **{en}**: `{blob}`\n"
    (ROOT / "coverage_report.md").write_text(report, encoding="utf-8")

    readme = f"""# Vocabulary expansion pack (topics 60–74)

Content pack for the English point-reading app **英语沟通过雅思**.

This pack **adds** 15 topics after the existing 59. It does **not** change topics 1–59 (memory palaces and audio already depend on those lists). It does **not** patch the live app and does **not** include audio.

## What is in the pack
- **{n_topics} topics**, **{n_words} new words** (everyday A1–A2 holes, then high-frequency IELTS theme words)
- Every word has British IPA, a short Chinese gloss, one example sentence, and a two-line A/B dialogue
- Examples and dialogues **review** already-taught words (topics 1–59 and earlier new topics) and **preview** 1–2 words from the next one or two new topics
- Topic 74 recycles earlier new-topic words instead of previewing untaught items

## Files
| File | Purpose |
|------|---------|
| `topics_60_74.json` | Same shape as canonical `topics.json` |
| `words.tsv` | Spreadsheet-friendly list: topic_no, topic_name, word, ipa, zh, id |
| `sentences.json` | Example sentence keyed by lowercase English, with audio id `ws60_red` |
| `dialogues.json` | Two-line dialogues with ids `cwd60_red_1` / `cwd60_red_2` |
| `preview_map.md` | Review / preview words found in each card |
| `coverage_report.md` | Counts, dropped duplicates, remaining gaps, integration note |
| `build_pack.py` | Rebuilds the JSON/TSV/Markdown and runs the checker |
| `words_data.py`, `cards_60_66.py`, `cards_67_74.py` | Source data |

## Word ids
- Word card: `w60_red`
- Example audio: `ws60_red`
- Dialogue audio: `cwd60_red_1`, `cwd60_red_2`
- Hyphenated lemmas use underscores in ids, e.g. `w63_mother_in_law`

## How to rebuild
```bash
cd /workspace/ep/work/vocab-expansion
python3 build_pack.py
```

Spelling is British throughout (`colour`, `grey`, `trousers`, `autumn`, `yoghurt`, `fertiliser`, `analyse`).
"""
    (ROOT / "README.md").write_text(readme, encoding="utf-8")

    # print summary for the terminal
    print(f"topics={n_topics} words={n_words}")
    print(f"errors={len(errors)} unknown_cards={len(unknown_hits)} preview_hooks={preview_has}/{preview_total}")
    if errors:
        print("ERRORS:")
        for e in errors:
            print(" -", e)
    if unknown_hits:
        print("UNKNOWN:")
        for en, no, unk, blob in unknown_hits:
            print(f" - t{no} {en}: {unk}")
            print("   ", blob)
    if preview_missing:
        print("NO PREVIEW:")
        for no, en, blob in preview_missing:
            print(f" - t{no} {en}: {blob}")
    return 1 if errors or unknown_hits else 0


if __name__ == "__main__":
    sys.exit(build())
