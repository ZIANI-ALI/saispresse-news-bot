# Handoff — saispresse-news-bot

Akhir update: 2026-12-22 · `main` = `2009ae5` + fix token Instagram (branch `claude/youthful-carson-3vyngk`)

Bot Telegram + Gemini kayraqeb sources d akhbar (l Maghrib + Fès-Meknès + dawliya + kora), kaysifet card l kol khabar mohim, w mn card kaynchr f saispress.com, Instagram w kayjahhez Facebook. Tafasil kamlin f `README.md`.

## Kifach khddam

- **Runtime:** GitHub Actions (`.github/workflows/news-bot.yml`), run ~55 d9i9a, kol run kaylanci run jay (24/24). Cron `*/30` ghir backup.
- **Tchghil / t7bis:** variable `NEWS_BOT_ENABLED` = `true` / `false`.
- **State:** `state/` f cache d Actions (`seen.json`, `cards.json` 3 iyam, `gemini_cd`...). Ma kaytcommitach.
- **Fichiers:** `bot.py` (kolchi: sources, judge Gemini, cards, nchr), `cover.py` (covers 4:5, site 16:9, story 9:16), `sources.json`, `idarat.json` (logos d mo2assasat), `relay/worker.js` (Cloudflare Worker), `models/` (upscale ONNX), `assets/` (fonts, logo).
- **Deploy:** ay push l `main` kaydkhol f run jay (~1-2 d9aye9). Ma kayn ta build.

## Secrets / Variables (GitHub → Settings → Secrets and variables → Actions)

- Secrets: `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`, `GEMINI_API_KEY`, `PEXELS_API_KEY`, `PIXABAY_API_KEY`, `SERPER_API_KEY`, `OPENVERSE_CLIENT_ID` + `OPENVERSE_CLIENT_SECRET` (ikhtiyari), `RELAY_URL`, `RELAY_KEY`, `BOT_PUBLISH_SECRET` (nefs li f hPanel d site), `IG_ACCESS_TOKEN`.
- Variables: `NEWS_BOT_ENABLED`, `SITE_PUBLISH_URL` (`https://saispress.com/api/bot/publish`), `SITE_CARDS_URL` (SaisPress Studio, `/api/bot/cards`), `IG_USER_ID`, `GEMINI_MODELS`, `MIN_SCORE` (8), `INTL_MIN_SCORE` (10), `HIGH_SCORE` (8), `RUN_MINUTES`, `POLL_SECONDS`, `EDITOR_IDS`, `SERPER_CREDITS`.

## Chno tbddel mn 2026-12-02

- **Story + lien f message wa7d** (`4212e08`): mn b3d kol nchr f site (7tta ila Story ma fihach ✅), kaywsel f reply d card message wa7d: `saispress-story-9x16.jpg` + caption fiha lien 9sir `https://saispress.com/news/<id>`. Ila site ma tnchrch: story bla lien + tnbih. Code: `card_pack()` w `card_story_msg()` f `bot.py`.
- **Cadre d sticker f story:** jrrbna 460×128, 380×164, 380×150; daba **344×140** (radius 44) b qiyas sticker «التفاصيل» d Instagram (`d695630`, `SLOT_W/SLOT_H/SLOT_R` f `cover.py`). `SLOT_Y_MAX` = 1560 bach ma ydkhelch ta7t interface d Instagram.
- **Facebook b darija** (`2009ae5`): prompt d Gemini (`facebook`) daba kaykteb jomla li 9bel «👈 التفاصيل» b darija lmghribiya (7rouf 3arabiya, 20-45 kelma, asmae/ar9am kif homa). Satr «👈 التفاصيل: <lien 9sir>» bot kayzido wa7do (`card_facebook()`).
- **Article f fiqrat** (`0c875bc`, `b4a424c`, `0ca25ec`): النسخة 1 kattktb f 2-3 fiqrat d 3-4 jmal; ila Gemini rja3ha fiqra wa7da, bot kay9ssmha 3la jmal (7tta f `site_publish`).
- **Sources mahaliyin Fès-Meknès** (`115b2c5`, `08f79b4`): fesnews, fes24, sefroupress, akhbarmeknes24. Google News kaydouz 3la relay ila rja3 429; Sefrou Press 3la relay.
- **SaisPress Studio** (`a868e15`): kol card katmchi l site (`SITE_CARDS_URL`).

## Chno tbddel f 2026-12-22

- **Akhbar Fès-Meknès bla chwar:** ila Gemini 3tat `regional` **w** smiyat mdina/fer9a d l jiha kayna f l 3onwan wla f lowwel 1200 7erf, w score ≥ `REGION_MIN_SCORE` (7): l article kaytnchr f site bo7do, w card kaywsel b text d Facebook. Instagram w Story kayb9aw b click.
- **Ma kaytnchrch bo7do** (card kayb9a 3adi w fih sabab): text `risky` (ittiham l chakhs/mo2assasa b smiytha bla masdar rasmi, 9asir wla da7iya), ma kaynach tswira b licence, `AUTO_MAX_DAY` wslat, wla site ma jawebch.
- **Variables ikhtiyariyin:** `AUTO_REGION` (0 mn 2026-12-23; 1 = nchr bo7do), `REGION_MIN_SCORE` (7), `AUTO_MAX_DAY` (10), `AUTO_RISKY` (0; 1 = 7tta `risky` kaytnchr).
- **Ktaba:** intertitres `## ` f nnosos twal (site kayredhom `<h2>`), siya9 mn archive d site (`/api/bot/archive`), lien d masdar f kol article.
- **Signature** (ZIANI ALI / ZIANI AZIZ / هيئة تحرير سايسبريس) kaydirha site bo7do, machi bot.
- Khass site v87 wla jdad.

## Chno tbddel f 2026-12-23

- **Nchr bo7do tfa** (talab d l idara): `AUTO_REGION` default wlla `0`. Akhbar Fès-Meknès katwsel card mn `REGION_MIN_SCORE` (7) b7al 9bel, walakin ma kaytnchro f site ghir b click; mor kol card jihawiya kaywsel alert 🚨📍 (reply). Post Facebook kaywsel nichan mor l click. Bach yrje3: variable GitHub `AUTO_REGION` = `1`.
- **Posts Facebook jihawiyin:** post d maqal li tnchr bo7do ma b9ach kaywsel nichan mor nchr; `fb_push()` kaysifto mn `FB_FROM` (10) l `FB_TO` (15), w morah `FB_ALERTS` (5) tanbihat. Li tnchr bra had l w9t kaytsna 10:00. Commande `/facebook` wla `/fb` katjib ga3 posts d 24 sa3a. Akhbar li kaytnchro b click: b7al 9bel (post nichan mor nchr).
- Sa3a kat7seb b UTC (l Maghrib GMT l 3am kaml mn 2026-09-20).
- Tjrreb b Telegram wehmi, mazal ma tchaf f group l7a9i9i.

## Khass ytchaf / ba9i

- [ ] **Facebook b darija:** ma tjrrbch m3a Gemini l7a9i9i. Chouf awel post Facebook f Telegram (l3arbiya, tol, wach ma zadch ma3loumat).
- [ ] **Story + lien:** ma tjrrbch f Telegram l7a9i9i (ghir b mock). Chouf wach message wa7d kaywsel mor nchr f site.
- [ ] **Relay l site:** `relay/worker.js` tbeddel (route `/api/bot/*` d saispress.com, l runners li Hostinger kayblocki): khass deploy jdid f Cloudflare, w f log d run `[site] … relay HTTP 200`.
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
