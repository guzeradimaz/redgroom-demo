# Red Groom: one-link visitka, booking bot and Direct replies

A commercial proposal with live demos, made for Red Groom, a solo dog groomer in Minsk (11 Bratskaya St). The master posts in Google as «ред грум на Братской, 11», has no website, clients find her through Kufar ads, and her map cards carry different names. The demos are concepts. They were made without the business's involvement.

Live: https://guzerchuk.site/demo/redgroom/

| Path | What it is |
| --- | --- |
| `public/index.html` | Commercial proposal (КП): pains, offer, embedded demos, price, timeline |
| `public/site/` | **The main part.** A mobile-first "visitka" (link-in-bio page): master photo placeholder, prices by size and popular breeds ("от", marked "примерно"), before/after gallery placeholders, prep checklist, Book / Call / Instagram buttons, address with map links. `?breed=spitz` opens the spitz price |
| `public/bot/` | Web emulator of the booking bot, works without a token: client and master views, "⏩ day before the visit", "⏩ +6 weeks" and "▶ Сценарий" autoplay |
| `public/insta/` | Instagram Direct emulator: "сколько стоит шпиц" gets the price and the visitka link `?breed=spitz`. Brand data in `insta/brand.js` |
| `public/data/data.js` | Generated from `bot/config.json` (`python -m redgroom_bot.sync_public`); the visitka and emulators read it |
| `public/tokens.css` | Shared design tokens (warm paper, one brand red, Unbounded + Onest) |
| `public/img/` | Stock photos from Wikimedia Commons; see `img/CREDITS.txt` |
| `bot/` | The real Telegram booking bot for one master: Python 3.11 + aiogram 3 + SQLite, HTTP API on port 8826, pytest suite, Dockerfile |
| `DEMO_SCRIPT.md` | 2-minute phone demo script and questions for the master (Russian) |

## Where to change prices, breeds and the schedule

Everything lives in **one file, `bot/config.json`**: business data, sizes (small / medium / large), services with a "from" price and a duration per size, popular breeds with size and grooming interval in weeks, the work schedule (days, open/close, slot step), the busy auto-reply text, reminder settings and the prep checklist. All numbers are placeholders, marked "примерно" everywhere. The Instagram handle is a placeholder (`ваш_instagram`, see `_todo_instagram`).

```bash
cd bot && python -m redgroom_bot.sync_public   # rewrites public/data/data.js for the visitka and emulators
python -m pytest -q                             # slots, booking flow, reminders, API, data.js in sync
```

## How the bot works

The bot **is** the booking system, there is no external calendar.

- Client: `/start` (or `t.me/<bot>?start=spitz` from the visitka) → breed or size → service → free day and time (one master, service duration from config, schedule from config) → pet name and specifics → request.
- Master (`MASTER_IDS`): the request arrives with "Подтвердить / Другое время"; `/week` shows the next 7 days, `/block` closes a day, `/busy` toggles the "on a haircut" mode.
- Auto-reply: while busy mode is on or a confirmed visit is in progress, any message gets "Мастер сейчас на стрижке, ответит до 18:00, а записаться можно прямо здесь" and is forwarded to the master.
- Reminders: the evening before (`reminder.day_before_hour`) with "Буду / Перенести"; after the visit, "Пора на стрижку" in N weeks (per breed).
- Demo commands (`DEMO_MODE=1`): `/demo_admin` (become the master), `/demo_tomorrow`, `/demo_6weeks`, `/demo_reset`.

## Run

Pages (static, no build step):

```bash
cd public && python3 -m http.server 8080
```

Bot:

```bash
cd bot
python3.11 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
cp .env.example .env                              # BOT_TOKEN from @BotFather, MASTER_IDS
.venv/bin/python -m redgroom_bot.main --check     # dry run without a token
.venv/bin/python -m redgroom_bot.main
.venv/bin/python -m pytest -q                     # fake Telegram session, no network, no paid APIs
```

## Docker

```bash
cd bot && cp .env.example .env    # fill in the token and the master id
docker compose up -d --build      # SQLite in the redgroom-state volume, API on 127.0.0.1:8826
```

`config.json` is mounted read-only, so prices and the schedule change without a rebuild (`docker compose restart`).

## Deploying the visitka

`public/site/` needs `../tokens.css`, `../img/` and `../data/data.js`. For a real launch:

1. Copy `site/index.html` to the web root with `tokens.css`, `img/`, `data/` next to it and change the `../` paths to `./`. Remove the "Демо-версия" bar and the `noindex` meta, put in her photo and real before/after works.
2. In `site/index.html` set `DEMO = false`, so "Записаться" opens `links.bot` (`t.me/<bot>?start=<breed>`). Set `links.visitka` in `config.json` to the new address.
3. Host:
   - **Vercel**: `npx vercel deploy --prod` from the folder (static, no framework).
   - **Netlify**: drag the folder onto app.netlify.com/drop, or `npx netlify deploy --prod --dir .`.
   - **guzerchuk.site** (current demo): `cd .. && ./deploy.sh redgroom`.
   - A `.by` domain can be attached on any of them.
4. Links to share: `https://<domain>/` and per breed `https://<domain>/?breed=spitz`.

**Instagram bio:** Edit profile → Links → Add external link → paste the visitka URL (title "Цены и запись"). Pin a story highlight "Цены" with the same link sticker.

**Kufar:** put the visitka link into the ad text (Kufar may not make it clickable, so also write it as plain text) and into the seller profile description.

The bot is not deployed for the demo: it needs a token. The API (port 8826) is only needed if the visitka should show live free slots.

## По-русски: текст объявления для Kufar

```
Груминг собак на Братской, 11 - Red Groom

Комплекс для мелких пород - от 50 BYN (мытьё, сушка, стрижка, когти, уши).
Экспресс-линька, гигиена, когти.

Цены по породам, фото работ и запись на свободное время - по одной ссылке:
redgroom.by (или guzerchuk.site/demo/redgroom/site/)

Записаться можно сразу в Telegram, мастер подтвердит.
Телефон: +375 29 521-25-07
Минск, ул. Братская 11
```

Цены в тексте примерные - заменить на реальные перед публикацией.

## По-русски: одно название на картах

Сейчас у карточек на картах разные названия. Клиент ищет «Red Groom» и не находит, отзывы делятся между карточками.

**Google Business Profile** (business.google.com):
1. Войти в аккаунт, которым публикуются посты «ред грум на Братской, 11».
2. Профиль → «Изменить профиль» → «Название компании»: `Red Groom - груминг`. Адрес: Минск, ул. Братская 11.
3. Сайт: ссылка на визитку. Телефон: +375 29 521-25-07. Часы работы, категория «Груминг».
4. Если есть вторая карточка на тот же адрес - на ней «Предложить исправление» → «Закрыто или удалено» → «Дубликат», либо запросить права на неё и объединить через поддержку.

**Яндекс Бизнес** (yandex.ru/sprav или business.yandex.by):
1. Найти организацию по адресу → «Это моя организация» → подтвердить звонком или SMS.
2. «Данные организации» → название `Red Groom`, рубрика «Груминг», сайт - визитка, телефон, часы.
3. Для дублей: на лишней карточке «Исправить неточность» → «Организация - дубликат», указать основную. Модерация обычно несколько дней.

Название везде одинаковое: на Kufar, в Instagram, на Google и Яндексе. Тогда поиск по названию всегда приводит к одной карточке с отзывами и ссылкой на визитку.

Author: Dmitry Guzerchuk, [guzerchuk.site](https://guzerchuk.site), [@guzerchuk](https://t.me/guzerchuk)
