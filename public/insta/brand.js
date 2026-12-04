/* Brand data for the Direct emulator (insta/index.html). Prices and durations come from ../data/data.js
   (window.RG, generated from bot/config.json), so Direct answers with the same numbers as the visitka and the bot.
   "Classes" are dog sizes, "services" are grooming services. Breed questions ("сколько стоит шпиц") are intents:
   the reply carries the price and the visitka link ?breed=<id>. */
(function () {
  const R = window.RG, B = R.business, CUR = R.currency;
  const dur = m => { const h = Math.floor(m / 60), mm = m % 60; return h ? '~' + h + ' ч' + (mm ? ' ' + mm + ' мин' : '') : '~' + mm + ' мин'; };
  const VISIT = '../site/', BOT = '../bot/';
  const SHOWN = 'guzerchuk.site/demo/redgroom/site/'; // в продакшене: свой домен, например redgroom.by
  const sizeIdx = Object.fromEntries(R.sizes.map((s, i) => [s.id, i]));
  const keys = {
    spitz: ['шпиц', 'померан'], yorkie: ['йорк'], maltipoo: ['мальтипу'], poodle: ['пудел'], shihtzu: ['ши-тцу', 'ши тцу', 'шитцу'],
    bichon: ['бишон'], schnauzer: ['шнауцер', 'цверг'], cocker: ['кокер', 'спаниел'], corgi: ['корги'], samoyed: ['самоед'], golden: ['ретривер', 'голден']
  };
  const breedIntent = b => ({
    keys: keys[b.id] || [b.name.toLowerCase()],
    svc: 'complex',
    html: '<p><b>' + b.name + '</b>, примерно:</p><p>' +
      R.services.map(s => s.name + ' - <b>от ' + s.price[b.size] + ' ' + CUR + '</b>').join('<br>') +
      '</p><p>Цена, работы и запись по одной ссылке:<br><a class="lnk" href="' + VISIT + '?breed=' + b.id + '" target="_blank" rel="noopener">' +
      SHOWN + '?breed=' + b.id + '</a></p>',
    buttons: [{ t: 'Открыть визитку', href: VISIT + '?breed=' + b.id, ext: true }, { t: 'Записаться в Telegram', href: BOT + '?breed=' + b.id, ext: true }]
  });

  window.BRAND = {
    name: B.name,
    handle: B.instagram_handle, // TODO: реальный Instagram мастера неизвестен
    initials: 'RG',
    category: 'Груминг · ' + B.city,
    city: 'Братская 11',
    address: B.city + ', ' + B.address,
    phone: B.phone,
    phoneTel: B.phone_tel,
    rating: B.tagline,
    hours: { text: R.schedule.days_text + ' ' + R.schedule.open + '-' + R.schedule.close + ' (примерно)', open: 10, close: 19 },
    masters: ['мастер'],
    masterOnDuty: 'мастер',
    currency: CUR,
    priceNote: 'Цены примерные, «от». Точнее после осмотра.',

    links: { booking: VISIT, bot: BOT, back: '../' },

    classes: R.sizes.map(s => ({ t: s.name, short: s.name, keys: [s.name.toLowerCase().slice(0, 5), s.one.slice(0, 5)] })),

    services: [
      { id: 'complex', name: 'Комплекс', short: 'Комплекс', keys: ['стриж', 'комплекс', 'подстри'] },
      { id: 'deshed', name: 'Экспресс-линька', short: 'Линька', keys: ['линьк', 'вычес', 'подшерст'] },
      { id: 'hygiene', name: 'Гигиена', short: 'Гигиена', keys: ['гигиен', 'когт', 'уши'] }
    ].map(s => {
      const c = R.services.find(x => x.id === s.id);
      return Object.assign(s, { p: R.sizes.map(z => c.price[z.id]), dur: dur(c.minutes.s) + ' для мелких' });
    }),

    times: ['10:00', '11:00', '12:30', '14:00', '15:30', '17:00'],

    quick: ['Сколько стоит стрижка шпица?', 'Есть окно в субботу?', 'Где вы находитесь?', 'Как подготовить собаку?'],

    intents: R.breeds.map(breedIntent).concat([
      { keys: ['подготов', 'перед стрижк', 'перед грумин'],
        html: '<p><b>Как подготовить питомца:</b></p><p>' + R.prep.map(p => '• ' + p).join('<br>') + '</p>',
        buttons: [{ t: 'Открыть визитку', href: VISIT + '#prep', ext: true }] },
      { keys: ['сайт', 'ссылк', 'визитк', 'кинь', 'скинь'],
        html: '<p>Всё по одной ссылке: цены, работы, адрес, запись.</p><p><a class="lnk" href="' + VISIT + '" target="_blank" rel="noopener">' + SHOWN + '</a></p>',
        buttons: [{ t: 'Открыть визитку', href: VISIT, ext: true }] }
    ]),

    text: {
      priceAll: 'Цены «от» по размеру собаки 👇',
      priceDepends: ', зависит от размера',
      priceBook: 'Записать? Или выберите время сами в Telegram-боте.',
      hoursWho: 'Мастер работает ',
      photosChip: 'Работы',
      photosIntro: 'Пара работ 👇',
      photosOutro: 'Больше - на визитке.',
      bookAsk: 'Что делаем?',
      clsAsk: 'Какого размера собака?',
      clsLabel: 'Размер',
      btnSite: 'Визитка: цены и адрес',
      btnBot: 'Записаться в Telegram-боте',
      afterBook: 'Напоминание накануне придёт в Telegram-боте.',
      commentAsk: 'Какая порода? Подскажу цену.',
      leadsTitle: 'Заявок за день',
      onDuty: 'мастер на стрижке, ответит вечером',
      confirmHello: ', здравствуйте!',
      pricePrefix: 'от ',
      clsLower: true,
      asideH1: '«Сколько стоит шпиц?» - цена и ссылка за 3 секунды',
      asideLead: 'Мастер стрижёт, директ отвечает сам.',
      asideList: '<li><b>Цена по породе</b> сразу</li><li><b>Ссылка на визитку</b> с этой ценой</li><li><b>Запись</b> в Telegram-боте</li>',
      asideHint: 'Нажмите «Смотреть сценарий». Демо, цены примерные.'
    },

    works: [
      { src: '../img/bath.jpg', tag: 'ДО', cap: 'Пример: мытьё (фото Wikimedia Commons)' },
      { src: '../img/after.jpg', tag: 'ПОСЛЕ', cap: 'Пример: шпиц после (фото Wikimedia Commons)' },
      { src: '../img/hero.jpg', cap: 'Здесь будут ваши работы' }
    ],

    story: { img: '../img/after.jpg', text: 'Шпиц после комплекса · Братская 11', service: 'complex', reply: 'А сколько стоит такой шпиц?', cls: 0 },

    post: {
      img: '../img/after.jpg',
      caption: 'Шпиц после комплекса. Цена по породе и запись - по ссылке в профиле.',
      likes: 23,
      comments: [],
      comment: 'цена?',
      service: 'complex'
    },

    demo: {
      start: '14:20',
      autoCls: 0,
      client: { name: 'Ольга', handle: 'olga.spitz.demo', initials: 'О', phone: '+375 29 000-00-01' }
    },

    // demo leads (invented, for the master tab)
    leads: [
      { name: 'Демо-клиент', handle: 'demo.client1', initials: 'Д', src: 'direct', time: '12:05', svc: 'complex', cls: 0, day: 1, at: '11:00',
        phone: '+375 29 000-00-02', status: 'new', quote: 'Йорк, нужна стрижка на завтра' },
      { name: 'Демо-клиент 2', handle: 'demo.client2', initials: 'Д', src: 'comment', time: '11:40', svc: 'deshed', cls: 1,
        status: 'new', quote: 'цена?', note: 'Получила цены в директ, пока без записи' }
    ]
  };
})();
