# Handoff — saispresse-news-bot

Akhir update: 2026-12-12 · `main` = `2009ae5` + fix token Instagram (branch `claude/youthful-carson-3vyngk`)

Bot Telegram + Gemini kayraqeb sources d akhbar (l Maghrib + Fès-Meknès + dawliya + kora), kaysifet card l kol khabar mohim, w mn card kaynchr f saispress.com, Instagram w kayjahhez Facebook. Tafasil kamlin f `README.md`.

## Kifach khddam

- **Runtime:** GitHub Actions (`.github/workflows/news-bot.yml`), run ~55 d9i9a, kol run kaylanci run jay (24/24). Cron `*/30` ghir backup.
- **Tchghil / t7bis:** variable `NEWS_BOT_ENABLED` = `true` / `false`.
- **State:** `state/` f cache d Actions (`seen.json`, `cards.json` 3 iyam, `gemini_cd`...). Ma kaytcommitach.
- **Fichiers:** `bot.py` (kolchi: sources, judge Gemini, cards, nchr), `cover.py` (covers 4:5, site 16:9, story 9:16), `sources.json`, `idarat.json` (logos d mo2assasat), `relay/worker.js` (Cloudflare Worker), `models/` (upscale ONNX), `assets/` (fonts, logo).
- **Deploy:** ay push l `main` kaydkhol f run jay (~1-2 d9aye9). Ma kayn ta build.

## Secrets / Variables (GitHub → Settings → Secrets and variables → Actions)

- Secrets: `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`, `GEMINI_API_KEY`, `PEXELS_API_KEY`, `PIXABAY_API_KEY`, `SERPER_API_KEY`, `RELAY_URL`, `RELAY_KEY`, `BOT_PUBLISH_SECRET` (nefs li f hPanel d site), `IG_ACCESS_TOKEN`.
- Variables: `NEWS_BOT_ENABLED`, `SITE_PUBLISH_URL` (`https://saispress.com/api/bot/publish`), `SITE_CARDS_URL` (SaisPress Studio, `/api/bot/cards`), `IG_USER_ID`, `GEMINI_MODELS`, `MIN_SCORE` (8), `INTL_MIN_SCORE` (10), `HIGH_SCORE` (8), `RUN_MINUTES`, `POLL_SECONDS`, `EDITOR_IDS`, `SERPER_CREDITS`.

## Chno tbddel mn 2026-12-02

- **Story + lien f message wa7d** (`4212e08`): mn b3d kol nchr f site (7tta ila Story ma fihach ✅), kaywsel f reply d card message wa7d: `saispress-story-9x16.jpg` + caption fiha lien 9sir `https://saispress.com/news/<id>`. Ila site ma tnchrch: story bla lien + tnbih. Code: `card_pack()` w `card_story_msg()` f `bot.py`.
- **Cadre d sticker f story:** jrrbna 460×128, 380×164, 380×150; daba **344×140** (radius 44) b qiyas sticker «التفاصيل» d Instagram (`d695630`, `SLOT_W/SLOT_H/SLOT_R` f `cover.py`). `SLOT_Y_MAX` = 1560 bach ma ydkhelch ta7t interface d Instagram.
- **Facebook b darija** (`2009ae5`): prompt d Gemini (`facebook`) daba kaykteb jomla li 9bel «👈 التفاصيل» b darija lmghribiya (7rouf 3arabiya, 20-45 kelma, asmae/ar9am kif homa). Satr «👈 التفاصيل: <lien 9sir>» bot kayzido wa7do (`card_facebook()`).
- **Article f fiqrat** (`0c875bc`, `b4a424c`, `0ca25ec`): النسخة 1 kattktb f 2-3 fiqrat d 3-4 jmal; ila Gemini rja3ha fiqra wa7da, bot kay9ssmha 3la jmal (7tta f `site_publish`).
- **Sources mahaliyin Fès-Meknès** (`115b2c5`, `08f79b4`): fesnews, fes24, sefroupress, akhbarmeknes24. Google News kaydouz 3la relay ila rja3 429; Sefrou Press 3la relay.
- **SaisPress Studio** (`a868e15`): kol card katmchi l site (`SITE_CARDS_URL`).

## Khass ytchaf / ba9i

- [ ] **Facebook b darija:** ma tjrrbch m3a Gemini l7a9i9i. Chouf awel post Facebook f Telegram (l3arbiya, tol, wach ma zadch ma3loumat).
- [ ] **Story + lien:** ma tjrrbch f Telegram l7a9i9i (ghir b mock). Chouf wach message wa7d kaywsel mor nchr f site.
- [x] **Relay:** Worker deployé b version jdida (logs 2026-12-12: news.google.com w sefroupress kaydouzo, ma kaynch «domain not allowed»). Google News kayrje3 chi merrat 503/429 l Cloudflare: normal.
- [x] **Token Instagram** (2026-12-12): b9a lih <10 iyam w Instagram kan kayrje3 token jdid li bot kan kayrmih («Instagram 3ta token jdid» f kol run). Daba bot kaykhzen token jdid mchiffer f state (`ig_tok_enc`, Fernet, mfta7 mn `BOT_PUBLISH_SECRET`) w kaykhddem bih. Ila 7titi token jdid f GitHub Secrets, kaywli howa l asas. Dependency jdida: `cryptography`.
- [ ] **GitHub** kaytfi workflows `schedule` mor 60 youm bla commit (chain b `gh workflow run` kayb9a khddam, walakin backup cron kaytfa).

## Test local

```bash
pip install -r requirements.txt
DRY_RUN=1 NO_AI=1 python bot.py
```

Story d exemple:

```bash
python3 -c "import cover; open('story.jpg','wb').write(cover.make_text_story('عنوان تجريبي', 'طقس', False))"
```

## Mloumat okhra

- Site saispress.com (repo `ZIANI-ALI/saispresse`) kaytdeploya f Hostinger b archive zip, machi b Git. Lien `/news/<id>` site kayredirectih l article kaml.
