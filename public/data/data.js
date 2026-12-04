/* Сгенерировано из bot/config.json (python -m redgroom_bot.sync_public). Не править руками. */
window.RG = {
 "_comment": "Единый источник данных для визитки (site/), бота и эмуляторов. Цены, длительность и график - ПРИМЕРНЫЕ (демо), заменить на реальные. После правки: python -m redgroom_bot.sync_public",
 "timezone": "Europe/Minsk",
 "business": {
  "name": "Red Groom",
  "tagline": "груминг на Братской 11",
  "niche": "груминг",
  "city": "Минск",
  "address": "ул. Братская 11",
  "phone": "+375 29 521-25-07",
  "phone_tel": "+375295212507",
  "instagram_handle": "ваш_instagram",
  "_todo_instagram": "TODO: реальный Instagram мастера неизвестен, подставить handle и ссылку",
  "instagram": "https://instagram.com/",
  "maps": {
   "yandex": "https://yandex.by/maps/?text=%D0%9C%D0%B8%D0%BD%D1%81%D0%BA%2C%20%D1%83%D0%BB.%20%D0%91%D1%80%D0%B0%D1%82%D1%81%D0%BA%D0%B0%D1%8F%2011",
   "google": "https://www.google.com/maps/search/?api=1&query=%D0%9C%D0%B8%D0%BD%D1%81%D0%BA%2C%20%D1%83%D0%BB.%20%D0%91%D1%80%D0%B0%D1%82%D1%81%D0%BA%D0%B0%D1%8F%2011",
   "embed": "https://www.openstreetmap.org/export/embed.html?bbox=27.5005%2C53.8735%2C27.5185%2C53.8815&layer=mapnik"
  }
 },
 "links": {
  "visitka": "https://guzerchuk.site/demo/redgroom/site/",
  "bot": "https://t.me/redgroom_demo_bot",
  "_note": "В продакшене visitka - свой домен (например redgroom.by), bot - реальный @username бота"
 },
 "currency": "BYN",
 "price_note": "Цены примерные, «от». Точную цену мастер скажет после осмотра: зависит от шерсти, колтунов и поведения.",
 "sizes": [
  {
   "id": "s",
   "name": "Мелкие",
   "one": "мелкая",
   "hint": "до 10 кг"
  },
  {
   "id": "m",
   "name": "Средние",
   "one": "средняя",
   "hint": "10-25 кг"
  },
  {
   "id": "l",
   "name": "Крупные",
   "one": "крупная",
   "hint": "от 25 кг"
  }
 ],
 "services": [
  {
   "id": "complex",
   "name": "Комплекс",
   "desc": "мытьё, сушка, стрижка, когти, уши",
   "price": {
    "s": 50,
    "m": 70,
    "l": 100
   },
   "minutes": {
    "s": 120,
    "m": 150,
    "l": 180
   }
  },
  {
   "id": "deshed",
   "name": "Экспресс-линька",
   "desc": "мытьё, вычёсывание подшёрстка, сушка",
   "price": {
    "s": 40,
    "m": 55,
    "l": 75
   },
   "minutes": {
    "s": 90,
    "m": 120,
    "l": 150
   }
  },
  {
   "id": "hygiene",
   "name": "Гигиена",
   "desc": "когти, уши, глаза, лапы",
   "price": {
    "s": 25,
    "m": 30,
    "l": 40
   },
   "minutes": {
    "s": 45,
    "m": 60,
    "l": 60
   }
  }
 ],
 "breeds": [
  {
   "id": "spitz",
   "name": "Шпиц",
   "size": "s",
   "weeks": 6
  },
  {
   "id": "yorkie",
   "name": "Йоркширский терьер",
   "size": "s",
   "weeks": 6
  },
  {
   "id": "maltipoo",
   "name": "Мальтипу",
   "size": "s",
   "weeks": 5
  },
  {
   "id": "poodle",
   "name": "Той-пудель",
   "size": "s",
   "weeks": 5
  },
  {
   "id": "shihtzu",
   "name": "Ши-тцу",
   "size": "s",
   "weeks": 6
  },
  {
   "id": "bichon",
   "name": "Бишон фризе",
   "size": "s",
   "weeks": 5
  },
  {
   "id": "schnauzer",
   "name": "Цвергшнауцер",
   "size": "s",
   "weeks": 8
  },
  {
   "id": "cocker",
   "name": "Кокер-спаниель",
   "size": "m",
   "weeks": 6
  },
  {
   "id": "corgi",
   "name": "Корги",
   "size": "m",
   "weeks": 8
  },
  {
   "id": "samoyed",
   "name": "Самоед",
   "size": "l",
   "weeks": 8
  },
  {
   "id": "golden",
   "name": "Золотистый ретривер",
   "size": "l",
   "weeks": 8
  }
 ],
 "schedule": {
  "_note": "График примерный: заменить на реальный",
  "days": [
   2,
   3,
   4,
   5,
   6
  ],
  "_days_note": "ISO: 1 - понедельник ... 7 - воскресенье",
  "days_text": "вт-сб",
  "open": "10:00",
  "close": "19:00",
  "step_minutes": 30,
  "lead_minutes": 60,
  "horizon_days": 14
 },
 "busy": {
  "reply_until": "18:00",
  "text": "Мастер сейчас на стрижке, ответит до {until}, а записаться можно прямо здесь."
 },
 "reminder": {
  "day_before_hour": 18,
  "default_weeks": 6
 },
 "prep": [
  "Выгуляйте питомца перед визитом",
  "Не кормите плотно за 2-3 часа",
  "Возьмите любимое лакомство",
  "Скажите заранее, если боится фена или кусается",
  "Колтуны дома не вычёсывайте - разберём на месте"
 ]
};
