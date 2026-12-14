# -*- coding: utf-8 -*-
"""Site content. Every fact here comes from the original trade-films.com pages
(home, /pro-nas, /kontakti, /shkola, /prajsy, /dostavka-ta-oplata,
/povernennya-ta-obmin, year pages /2017…/2025, Google reviews block)."""

SITE = {
    'name': 'Trade Films',
    'url': 'https://trade-films.com/',
    'phone': '+380674231341',
    'phone_label': '+38 067 423 13 41',
    'viber': 'viber://chat?number=%2B380675157583',
    'telegram': 'https://t.me/trade_films',
    'email': 'tradefilms.ukraine@gmail.com',
    'instagram': 'https://instagram.com/trade_films/',
    'facebook': 'https://www.facebook.com/tradefilms.com.ua/',
    'youtube': 'https://www.youtube.com/channel/UCk2dZiAky5BLyv85LIdKScg/featured',
    'tiktok': 'https://www.tiktok.com/@brawix_films',
    'google_reviews': 'https://www.google.com/maps/place/?q=place_id:ChIJm3YF1N_N1EARkFTMlDBJY6E',
    'rating': '4.9',
    'reviews_count': 42,
    'origin': 'https://trade-films.com',
}

HOURS = [('Пн–Пт', '9:00–18:00'), ('Сб', '10:00–14:00'), ('Нд', 'вихідний')]

# Category configuration. key = folder name in crawled data.
CATEGORIES = [
    dict(key='antygravijna-plivka', path='katalog/antygravijna-plivka/', name='Антигравійна плівка', short='Антигравійна', menu='Кузов · PPF',
         h1='Антигравійна плівка для авто', icon='i-car', img='cat/ppf.webp',
         intro='Поліуретанові, гібридні та кольорові PPF‑плівки BRAWIX, XPEL, VAVILON і SunFlex. Захищають кузов від гравію, піску, солі та подряпин — у рулонах і на відріз.',
         title='Антигравійна плівка для авто — купити PPF BRAWIX, XPEL, VAVILON | Trade Films',
         brands=[('brawix', 'BRAWIX'), ('brawix-color-ppf', 'BRAWIX Color PPF'), ('sunflex', 'SUNFLEX'), ('vavilon', 'VAVILON'), ('vavilon_color_ppf', 'VAVILON Color PPF')]),
    dict(key='tonuvalna-plivka', path='katalog/tonuvalna-plivka/', name='Тонувальна плівка', short='Тонувальна', menu='Скло авто',
         h1='Тонувальна плівка для авто', icon='i-window', img='cat/tint.webp',
         intro='Тонувальні плівки для автомобільного скла BRAWIX, XPEL, SunFlex і VAVILON — різні відсотки світлопропускання, у рулонах і на відріз.',
         title='Тонувальна плівка для авто — купити BRAWIX, XPEL, SunFlex | Trade Films',
         brands=[('brawix', 'BRAWIX'), ('xpel', 'XPEL'), ('sunflex', 'SUNFLEX'), ('vavilon', 'VAVILON')]),
    dict(key='tonuvalna-plivka_atermalna-plivka', path='katalog/tonuvalna-plivka/atermalna-plivka/', name='Атермальна плівка', short='Атермальна', menu='Захист від тепла',
         h1='Атермальна плівка на авто', icon='i-sun', img='cat/atermal.webp', parent='tonuvalna-plivka',
         intro='Атермальні плівки BRAWIX та XPEL для автомобільного скла: блокують тепло і зберігають гарну видимість.',
         title='Атермальна плівка на авто — купити BRAWIX, XPEL | Trade Films',
         brands=[('brawix', 'BRAWIX'), ('xpel', 'XPEL')]),
    dict(key='zahyst-lobovogo', path='katalog/zahyst-lobovogo/', name='Захист лобового скла', short='Лобове скло', menu='Лобове скло',
         h1='Захисна плівка на лобове скло', icon='i-windshield', img='cat/windshield.webp',
         intro='Прозорі захисні плівки BRAWIX Fusion і BRAWIX Plex для лобового скла — захист від механічних пошкоджень.',
         title='Захисна плівка на лобове скло — BRAWIX Fusion, Plex | Trade Films',
         brands=[('brawix', 'BRAWIX')]),
    dict(key='plivka-na-fary', path='katalog/plivka-na-fary/', name='Плівка на фари', short='Фари', menu='Оптика',
         h1='Захисні плівки для фар авто', icon='i-headlight', img='cat/headlights.webp',
         intro='Захисні та тонувальні плівки для автомобільної оптики: прозорі, гібридні та кольорові.',
         title='Плівка на фари — захисні та тонувальні плівки для оптики | Trade Films',
         brands=[('brawix', 'BRAWIX')]),
    dict(key='arhitekturna-plivka', path='katalog/arhitekturna-plivka/', name='Архітектурна плівка', short='Архітектурна', menu='Вікна та фасади',
         h1='Архітектурні плівки для скла', icon='i-building', img='cat/arch.webp',
         intro='Плівки для вікон, перегородок і фасадів: сонцезахисні, дзеркальні, декоративні та захисні (бронеплівки) BRAWIX і SunFlex.',
         title='Архітектурна плівка для вікон — сонцезахисна, дзеркальна, бронеплівка | Trade Films',
         brands=[('brawix', 'BRAWIX'), ('sunflex', 'SUNFLEX')]),
    dict(key='instrumenty-ta-himiya', path='katalog/instrumenty-ta-himiya/', name='Інструменти та хімія', short='Інструменти', menu='Для інсталяторів',
         h1='Інструменти та хімія для поклейки плівок', icon='i-tools', img='cat/tools.webp',
         intro='Вигонки (ракелі), ножі, леза, розпилювачі та інше приладдя для професійної поклейки плівок.',
         title='Інструменти для поклейки плівки — вигонки, ножі, леза | Trade Films', brands=[]),
    dict(key='reklamna-produkciya', path='katalog/reklamna-produkciya/', name='Рекламна продукція', short='Мерч і реклама', menu='Мерч',
         h1='Рекламна продукція', icon='i-flag', img='cat/promo.webp',
         intro='Брендований одяг і рекламні матеріали: худі, поло, футболки, банери та стенди для студій‑партнерів.',
         title='Рекламна продукція Trade Films — мерч, банери, стенди', brands=[]),
    dict(key='sertyfikaty-ta-protokoly', path='katalog/sertyfikaty-ta-protokoly/', name='Сертифікати та протоколи', short='Сертифікати', menu='Документи',
         h1='Сертифікати та протоколи', icon='i-award', img='cat/certs.webp',
         intro='Документи, що підтверджують відповідність продукції: висновки експертиз і сертифікати класів захисту.',
         title='Сертифікати та протоколи на плівки BRAWIX | Trade Films', brands=[]),
]

FACET_ORDER = ['Виробник', 'Тип плівки', 'Поверхня', 'Колір захисної плівки', 'Колір тонувальної плівки', 'Товщина плівки (мкм)',
               'Формат рулону', 'Вид інструменту', 'Призначення', 'Застосування', 'Наявність']
FACET_PARAM = {'Виробник': 'brand', 'Тип плівки': 'type', 'Поверхня': 'surface', 'Колір захисної плівки': 'color', 'Колір тонувальної плівки': 'tint',
               'Товщина плівки (мкм)': 'thickness', 'Формат рулону': 'width', 'Вид інструменту': 'tool', 'Призначення': 'purpose', 'Застосування': 'use', 'Наявність': 'stock'}

BRANDS = [
    dict(name='BRAWIX', logo='brands/brawix.webp', role='Власний бренд', text='Бренд антигравійних, тонувальних, кольорових та архітектурних плівок, запущений Trade Films у 2020 році. Сьогодні представлений в Україні та Європі.', link='katalog/antygravijna-plivka/brawix/'),
    dict(name='XPEL', logo='brands/xpel.webp', role="Офіційний дистриб'ютор", text="Офіційний дистриб'ютор XPEL в Україні — антигравійні та тонувальні плівки світового бренду.", link='katalog/tonuvalna-plivka/xpel/'),
    dict(name='VAVILON', logo='brands/vavilon.webp', role='З 2025 року', text='Антигравійні та кольорові PPF‑плівки зі збалансованою ціною та стабільним результатом.', link='katalog/antygravijna-plivka/vavilon/'),
    dict(name='SunFlex', logo='brands/sunflex.webp', role='В асортименті', text='Антигравійні, тонувальні та архітектурні плівки для авто і будівель.', link='katalog/arhitekturna-plivka/sunflex/'),
]

REVIEWS = [
    dict(name='REStyling Ternopil', date='13.03.2025', text='Від самого початку появи на ринку продукції Trade Films та Brawix, використовуємо в роботі тільки їхні матеріали та плівки! Якість перевірена роками! Тонувальна плівка, атермальна плівка, матова, кольорова плівка PPF, і все інше — усе високоякісне та надійне! Дякуємо Вам!'),
    dict(name='baby_007', date='27.02.2025', text='Залишився вражений якістю роботи цієї компанії! Вибір плівки для авто виявився не таким простим, але менеджери виявилися справжніми професіоналами – детально роз’яснили всі варіанти та допомогли знайти оптимальне рішення. Встановлення плівки пройшло без проблем, результат на вищому рівні. Плівка не лише захищає, а й додає авто стильного вигляду. Рекомендую!'),
    dict(name='Роман Буряк', date='22.01.2025', text='Дуже класна плівка, легка у тонуванні, гарно просвітляється з середини, не пропускає УФ-промені. Сам нею тоную та іншим рекомендую 👍'),
    dict(name='artem demianenko', date='06.12.2024', text='Вирішив затонувати авто атермальною плівкою BRAWIX, і залишився повністю задоволений. Плівка якісна, добре блокує тепло і захищає салон від вигоряння, при цьому видимість чудова. Влітку в машині значно комфортніше, навіть у сильну спеку. Виглядає стильно, а головне — виконує свою функцію на всі 100%. Рекомендую.'),
    dict(name='Roman Varyan', date='11.11.2024', text='Привіт. Дуже класна фірма, привітні менеджери, приємні в розмові. Дуже велика база лекал як на кузов авто так і на інтерʼєр, особисто переконався після покупки лекал на Volkswagen Touareg 2024 року. Всім рекомендую, ціни супер!!!'),
]

WD = 'Пн–Пт 09:00–18:00 · Сб 10:00–14:00 · Нд вихідний'
OFFICES = [
    dict(city='Київ', group='ua', type='Офіс', addr='вул. Костянтинівська, 71 (ТЦ «Шоколад»)', map='https://maps.app.goo.gl/cca4szimZRiHErh58', phones=['+38 067 423 13 41'], ig='brawix_ukraine', hours=WD),
    dict(city='Дніпро', group='ua', type='Офіс', addr='вул. Січових Стрільців, 3‑А, поверх 2, офіс 213', map='https://maps.app.goo.gl/4zXyYKEocGJ8JyQK9', phones=['+38 067 423 13 41'], ig='brawix_ukraine', hours=WD),
    dict(city='Одеса', group='ua', type='Офіс', addr='вул. Чорноморського Козацтва, поверх 2, офіс 103', map='https://maps.app.goo.gl/nu1NZHHYkTPzX8wC6', phones=['+38 067 423 13 41'], ig='brawix_ukraine', hours=WD),
    dict(city='Тернопіль', group='ua', type='Офіс', addr='вул. Піскова, 10, автоцентр «ReStyling»', map='https://maps.app.goo.gl/Y1Ce4YjSMTus171V8', phones=['+38 067 423 13 41'], ig='brawix_ukraine', hours=WD),
    dict(city='Харків', group='ua', type='Представництво', addr='вул. Лосівська, 9, Angar.37', map='https://maps.app.goo.gl/D12Utk4htC1n8qtU9', phones=['+38 097 655 12 15'], ig='angar.37', hours=WD),
    dict(city='Львів', group='ua', type='Представництво', addr='вул. Зелена, 256‑A', map='https://maps.app.goo.gl/by3YJHWHE17tH98X8', phones=['+38 067 423 13 41'], ig='brawix_ukraine', hours=WD),
    dict(city='Вінниця', group='ua', type='Представництво', addr='вул. Стельмаха, 53‑Б', map='https://maps.app.goo.gl/LyPyPx7ZbehrXh1m9', phones=['+38 097 152 91 60', '+38 073 152 91 60'], ig='brawix_ukraine', hours=WD),
    dict(city='Чернівці', group='ua', type='Представництво', addr='вул. Головна, 222, AutoToy', map='https://maps.app.goo.gl/aVUVwyJrsa4mzGzh7', phones=['+38 067 889 93 30'], ig='brawix_ukraine', hours=WD),
    dict(city='Івано‑Франківськ', group='ua', type='Представництво', addr='с. Крихівці, вул. 22 Січня, 152‑В, Volt Detailing', map='https://maps.app.goo.gl/eNkxDu3Paoa2c3Hw9', phones=['+38 098 581 58 48', '+38 096 814 15 46'], ig='volt.detailing', hours='Пн–Пт 10:00–19:00 · Сб 10:00–17:00 · Нд вихідний'),
    dict(city='Луцьк', group='ua', type='Представництво', addr='с. Рованці, вул. Третя Обʼїздна, 51‑б (PRV сервіс)', map='https://maps.app.goo.gl/BKTxv5QmGE4VUCCt9', phones=['+38 093 886 30 88', '+38 095 886 30 88', '+38 098 886 30 88'], ig='autoglamour.lutsk', hours='Пн–Пт 09:00–18:00 · Сб–Нд вихідний'),
    dict(city='Рівне', group='ua', type='Представництво', addr='вул. Петра Дорошенка, 84‑В', map='https://maps.app.goo.gl/5tA3KurFB8tvuUYx6', phones=[], ig='brawix_ukraine', hours=WD),
    dict(city='Німеччина', group='eu', type='Офіс', addr='Münchener Str. 101 / Haus 22', map='https://maps.app.goo.gl/SwgkhNFZgv92PfWt6', phones=['+49 8937040700', '+49 1525 6557606 (WhatsApp)'], ig='', hours='Пн–Пт 09:00–18:00 · Сб 09:00–14:00 · Нд вихідний'),
    dict(city='Грузія', group='eu', type='Офіс', addr='Mepis 33 Mirian Mefe St', map='https://maps.app.goo.gl/PfxXcesf8KpkrjWZ8', phones=['+995 593 473 049'], ig='', hours='Пн–Пт 09:00–18:00 · Сб 09:00–14:00 · Нд вихідний'),
    dict(city='Латвія', group='eu', type='Офіс', addr='Allažu iela 5', map='https://maps.app.goo.gl/k1KyyP2ZK5ooXgAY9', phones=[], ig='', hours='Пн–Пт 09:00–18:00 · Сб 09:00–14:00 · Нд вихідний'),
    dict(city='Литва', group='eu', type='Офіс', addr='Dzūkų g. 107', map='https://maps.app.goo.gl/GAWMFNz6KwtgUcKK7', phones=[], ig='', hours='Пн–Пт 09:00–18:00 · Сб 09:00–14:00 · Нд вихідний'),
]

REASONS = [
    ('Напряму з заводом‑виробником', 'Працюємо безпосередньо з виробником, тому реалізуємо тільки оригінальну і перевірену продукцію.'),
    ("Офіційний дистриб'ютор BRAWIX і XPEL", "Офіційний, ексклюзивний дистриб'ютор преміальних брендів автоплівок на території України."),
    ('Сертифікована продукція', 'Вся продукція проходить сертифікацію на відповідність якості та заявлених технічних показників.'),
    ('Офіси по всій Україні та за кордоном', 'Офіси в Києві, Дніпрі, Тернополі, Одесі; представництва в Харкові, Вінниці, Львові, Івано‑Франківську, Луцьку, Чернівцях, Рівному. Доставляємо в будь‑яку точку Європи.'),
    ('Професійна консультація', 'Кваліфіковані менеджери підкажуть з вибором, розрахують вартість і підготують індивідуальну пропозицію.'),
    ('Асортимент на будь‑який бюджет', 'Широкий вибір плівкових покриттів дозволяє підібрати серію на будь‑який смак і ціновий діапазон.'),
]

PRICE_LISTS = [
    dict(name='BRAWIX', logo='brands/brawix.webp', items=['Антигравійна плівка', 'Антигравійна кольорова плівка', 'Тонувальна плівка', 'Рекламна продукція'], pdf='/image/catalog/prices/Brawix-price.pdf'),
    dict(name='VAVILON', logo='brands/vavilon.webp', items=['Антигравійна плівка'], pdf='/image/catalog/prices/Vavilon-price.pdf'),
    dict(name='XPEL', logo='brands/xpel.webp', items=['Антигравійна плівка', 'Тонувальна плівка'], pdf='/image/catalog/prices/Xpel-price.pdf'),
    dict(name='SunFlex', logo='brands/sunflex.webp', items=['Антигравійна плівка', 'Тонувальна плівка', 'Архітектурна плівка'], pdf='/image/catalog/prices/SunFlex-price.pdf'),
    dict(name='Вінілова плівка', logo='brands/vinyl.webp', items=['Чорна вінілова плівка'], pdf='/image/catalog/prices/Vinyl.pdf'),
    dict(name='Інструмент', logo='brands/instrument.webp', items=['Вигонки (ракелі)', 'Ножі, леза', 'Розпилювачі', 'Інше'], pdf='/image/catalog/prices/Instrument-price.pdf'),
]

HOME_FAQ = [
    ('Як швидко ви відправляєте замовлення?', 'Замовлення приймаємо та відправляємо щодня (крім неділі) у день оформлення до 18:00 включно — Новою Поштою. У Києві, Тернополі, Дніпрі та Одесі можлива адресна доставка кур’єром компанії: 15–60 хвилин після підтвердження замовлення залежно від місцезнаходження. Якщо замовлення оформлено в неділю або святковий день, надсилання відбувається наступного робочого дня.'),
    ('Як упаковується плівка на відріз?', 'Уся плівка на відріз доставляється у міцних тубусах, які захищають її від пошкоджень під час транспортування.'),
    ('Які способи оплати доступні?', 'Оплата при отриманні (грошовий переказ НП), на розрахунковий рахунок (у тому числі з ПДВ для юридичних осіб), готівкою або онлайн.'),
    ('Чи можна повернути або обміняти товар?', 'Так, протягом 14 днів, якщо збережено товарний вигляд і розрахунковий документ — згідно із Законом України «Про захист прав споживачів». Важливо: відрізний погонажний матеріал, нарізаний під ваш розмір, поверненню та обміну не підлягає (крім заводського дефекту).'),
    ('Чи доставляєте ви за кордон?', 'Так. Окрім офісів в Україні, ми маємо офіси в Німеччині, Грузії, Латвії та Литві і доставляємо продукцію в будь‑яку точку Європи.'),
    ('Де взяти лекала (викрійки) під моє авто?', 'У нас велика база лекал для кузова та інтер’єру авто. Оберіть марку і модель у каталозі лекал — менеджер підтвердить наявність і вартість викрійки.'),
]

# Year highlights for the About timeline (short excerpts of the year pages)
YEARS = [
    dict(y=2017, tag='Старт', title='Перша виставка Auto Tech Service', text='Компанія вперше вийшла на публічну арену як учасник виставки Auto Tech Service. У портфелі — один бренд, у команді — троє людей.'),
    dict(y=2019, tag='Ріст', title='Auto Tech Service у новому масштабі', text='Представили плівки DELTA SKIN, XPEL та UltraVision і провели майстер‑класи. Отримали офіційне дилерство XPEL в Україні.'),
    dict(y=2020, tag='Власний бренд', title='Запуск BRAWIX', text='Запустили власний бренд BRAWIX — лінійку антигравійних і тонувальних плівок, створену з урахуванням потреб професіоналів.'),
    dict(y=2021, tag='Спільнота', title='XPEL Conference 2021', text='Зібрали понад 200 кращих майстрів з усієї країни. Спікер — представник XPEL в Європі.'),
    dict(y=2022, tag='Європа', title='BRAWIX у Польщі', text='Відкрили перше закордонне представництво BRAWIX — спершу у Варшаві, згодом у Познані.'),
    dict(y=2023, tag='Виставки', title='Poznań, Warsaw Motor Show, Італія', text='Poznan Motor Show, Warsaw Motor Show, BRAWIX в Італії та BRAWIX Conference 2023 у Львові.'),
    dict(y=2024, tag='Розширення', title='Варшава, Прага, Кишинів', text='Новий офіс у Варшаві, представництва в Чехії та Молдові, генеральне спонсорство Pop Korn Cars Show — зібрано 1 821 500 грн на підтримку ЗСУ.'),
    dict(y=2025, tag='Мультибренд', title='VAVILON і 10‑й офіс BRAWIX', text='Додали бренд VAVILON, відкрили 10‑й офіс BRAWIX у Луцьку, провели конференції у Варшаві, Івано‑Франківську, Луцьку та Вінниці.'),
]

SCHOOL = dict(
    bonuses=[
        ('i-award', 'Майстри з 10‑річним стажем', 'Навчання від майстрів з 10‑тирічним стажем.'),
        ('i-users', 'До 3 учнів у групі', 'Не більше трьох осіб на курсі — максимум практики для кожного.'),
        ('i-eye', 'Довічний доступ до відео', 'Навчальні відеоролики за пройденим курсом, які постійно поповнюються.'),
        ('i-percent', 'Знижка на матеріали', 'Знижка на матеріали та інструмент після навчання.'),
        ('i-chat', 'Місяць підтримки', 'Консультації та підтримка протягом місяця після курсу.'),
        ('i-grad', 'Диплом майстра', 'Диплом про проходження навчання та сертифікація.'),
    ],
    stages=[
        ('Теорія', 'Знайомство з матеріалом та інструментами, техніка роботи ракелем, правила нанесення плівок. Види плівок, їх відмінності та головні якості. Практичне тестування різних плівок.'),
        ('Підготовка до оклейки', 'Техніка безпеки, підготовка автомобіля до роботи. Вимоги до приміщення — світло, температура, вологість, габарити.'),
        ('Оклейка', 'Робота з бамперами та різними елементами кузова, різ плівки, рівні стики, розкрій. Вчимося економити матеріал і час.'),
        ('Завершальний етап', 'Повторення теорії. Іспит — оклейка передньої частини кузова поліуретановою плівкою. Підготовка автомобіля до видачі клієнту.'),
    ],
)

PATTERN_PARTS = ['Передній бампер', 'Капот повністю', 'Капот частково', 'Крила повністю', 'Крила частково', 'Фари', 'Дзеркала',
                 'Фронтальна частина даху', 'Стійки лобового скла', 'Зовнішні пороги', 'Полка заднього бампера', 'Зона під ручками', "Інтер'єр"]
