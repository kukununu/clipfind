"use strict";
const PAGE_TEXT = [
 [
  "ClipFind — поиск по видео",
  "ClipFind — бейнеден іздеу"
 ],
 [
  "／ Монтажная",
  "／ Монтаж"
 ],
 [
  "Локальная обработка",
  "Осы компьютерде өңделеді"
 ],
 [
  "РАБОЧЕЕ ПРОСТРАНСТВО",
  "ЖҰМЫС КЕҢІСТІГІ"
 ],
 [
  "Поиск по видео",
  "Бейнеден іздеу"
 ],
 [
  "Найди реплику и открой нужный момент.",
  "Керек сөзді тауып, бейненің сол тұсын аш."
 ],
 [
  "Сохранённые проекты",
  "Сақталған жобалар"
 ],
 [
  "ЗАГРУЖАЕМ…",
  "ЖҮКТЕЛІП ЖАТЫР…"
 ],
 [
  "Загружаем список проектов…",
  "Жобалар тізімі жүктеліп жатыр…"
 ],
 [
  " Видео",
  " Бейне"
 ],
 [
  "НЕТ ФАЙЛА",
  "ФАЙЛ ЖОҚ"
 ],
 [
  "Добавь интервью",
  "Сұхбатты қос"
 ],
 [
  "Перетащи MP4 сюда или выбери файл.",
  "MP4 файлын осында сүйреп әкел немесе файлды таңда."
 ],
 [
  "Выбрать видео",
  "Бейнені таңдау"
 ],
 [
  "ФАЙЛ",
  "ФАЙЛ"
 ],
 [
  "Видео не выбрано",
  "Бейне таңдалмады"
 ],
 [
  "ЯЗЫК РЕЧИ",
  "СӨЙЛЕУ ТІЛІ"
 ],
 [
  "Распознать речь",
  "Сөйлеуді тану"
 ],
 [
  "Отменить обработку",
  "Өңдеуді тоқтату"
 ],
 [
  "Удалить",
  "Жою"
 ],
 [
  "Сохранить на этом ПК",
  "Осы компьютерге сақтау"
 ],
 [
  "Закрыть проект",
  "Жобаны жабу"
 ],
 [
  " Расшифровка",
  " Мәтінге түсірілген сөздер"
 ],
 [
  "0 ФРАГМЕНТОВ",
  "0 ҮЗІНДІ"
 ],
 [
  "Режим",
  "Режим"
 ],
 [
  "Точно",
  "Дәл іздеу"
 ],
 [
  "По словам",
  "Сөз түрлері бойынша"
 ],
 [
  "По смыслу",
  "Мағынасы бойынша"
 ],
 [
  " Только выбранное лицо в кадре",
  " Кадрда таңдалған адам ғана"
 ],
 [
  "Расшифровки пока нет",
  "Мәтін әлі дайын емес"
 ],
 [
  "После распознавания здесь появятся фразы с таймкодами.",
  "Сөйлеу танылған соң, мұнда уақыт белгісі бар сөйлемдер шығады."
 ],
 [
  "Показать ещё",
  "Тағы көрсету"
 ],
 [
  " Кто в кадре",
  " Кадрдағы адам"
 ],
 [
  "НЕОБЯЗАТЕЛЬНО",
  "МІНДЕТТІ ЕМЕС"
 ],
 [
  "Добавь фото одного взрослого человека с его согласия, чтобы отфильтровать фрагменты. ",
  "Үзінділерді сүзу үшін кәмелетке толған бір адамның суретін оның келісімімен қос. "
 ],
 [
  "Лицо в кадре ≠ говорящий.",
  "Кадрдағы адам міндетті түрде сөйлеп тұрған адам емес."
 ],
 [
  " Есть согласие на обработку фото и видео",
  " Фото мен бейнені өңдеуге келісім бар"
 ],
 [
  "Выбрать фото",
  "Фото таңдау"
 ],
 [
  "Найти в кадре",
  "Кадрдан табу"
 ],
 [
  "Сначала добавь и обработай видео.",
  "Алдымен бейне қосып, оны өңде."
 ],
 [
  "Как проверяли качество",
  "Сапаны қалай тексердік"
 ],
 [
  "РЕЗУЛЬТАТЫ ТЕСТОВ",
  "СЫНАҚ НӘТИЖЕЛЕРІ"
 ],
 [
  "Видео и фото обрабатываются на этом компьютере, без отправки в облако.",
  "Бейне мен фото осы компьютерде өңделеді, бұлтқа жіберілмейді."
 ],
 [
  "ЭКСПОРТ",
  "ЭКСПОРТ"
 ],
 [
  "Вырезать фрагмент",
  "Үзіндіні қиып алу"
 ],
 [
  "Начало ",
  "Басы "
 ],
 [
  "Конец ",
  "Соңы "
 ],
 [
  "Введи секунды или минуты:секунды. Можно указать доли секунды.",
  "Уақытты секундпен немесе минут:секунд түрінде жаз. Секундтың бөлшегін де көрсетуге болады."
 ],
 [
  "Отмена",
  "Бас тарту"
 ],
 [
  "Скачать MP4",
  "MP4 жүктеп алу"
 ],
 [
  "РАСШИФРОВКА",
  "МӘТІН"
 ],
 [
  "Исправить текст",
  "Мәтінді түзету"
 ],
 [
  "Текст реплики ",
  "Сөйлем мәтіні "
 ],
 [
  "Таймкод не изменится. Поиск сразу учтёт исправление.",
  "Уақыт белгісі өзгермейді. Іздеу түзетілген мәтінді бірден қолданады."
 ],
 [
  "Сохранить текст",
  "Мәтінді сақтау"
 ],
 [
  "Видео интервью",
  "Сұхбат бейнесі"
 ],
 [
  "Язык речи",
  "Сөйлеу тілі"
 ],
 [
  "Прогресс обработки",
  "Өңдеу барысы"
 ],
 [
  "Поиск по расшифровке",
  "Мәтіннен іздеу"
 ],
 [
  "Найти слово или фразу",
  "Сөзді немесе сөз тіркесін іздеу"
 ],
 [
  "Режим поиска",
  "Іздеу режимі"
 ],
 [
  "Закрыть окно экспорта",
  "Экспорт терезесін жабу"
 ],
 [
  "Закрыть редактор",
  "Мәтін өңдегішін жабу"
 ]
];
const TRANSLATIONS = {
 "Авто (один язык)": "Автоматты (бір тіл)",
 "авто": "автоматты",
 "Қазақша": "Қазақша",
 "казахский": "қазақша",
 "Русский": "Орысша",
 "русский": "орысша",
 "английский": "ағылшынша",
 "Қазақша + русский (бета)": "Қазақша + орысша (бета)",
 "казахский + русский": "қазақша + орысша",
 "Останавливаем обработку…": "Өңдеу тоқтатылып жатыр…",
 "Обработка отменена. Уберите файл, чтобы выбрать другой.": "Өңдеу тоқтатылды. Басқа бейне таңдау үшін осы файлды алып таста.",
 "Видео в очереди.": "Бейне кезекте тұр.",
 "Распознаём речь. Обычно длинные записи обрабатываются дольше.": "Сөйлеу мәтінге түсіріліп жатыр. Ұзын бейнелерді өңдеуге көбірек уақыт кетеді.",
 "Готово. Введи слово или фразу справа.": "Дайын. Оң жақтағы іздеуге сөз не сөз тіркесін жаз.",
 "Не удалось распознать речь.": "Сөйлеуді тану мүмкін болмады.",
 "Сервис не ответил. Проверь, запущен ли ClipFind.": "Қызмет жауап бермеді. ClipFind іске қосулы ма, тексер.",
 "Не удалось выполнить действие.": "Әрекетті орындау мүмкін болмады.",
 "До ": "Дейін ",
 " ГиБ": " ГиБ",
 " МиБ": " МиБ",
 "Этот файл пустой.": "Бұл файл бос.",
 "Файл больше допустимого размера. ": "Файл рұқсат етілген өлшемнен үлкен. ",
 "Отменяем…": "Тоқтатылып жатыр…",
 "Отменить загрузку": "Жүктеуді тоқтату",
 "Отменить обработку": "Өңдеуді тоқтату",
 "Выбери файл с расширением .mp4.": "Кеңейтімі .mp4 болатын файлды таңда.",
 "Файл выбран. Нажми «Распознать речь».": "Файл таңдалды. «Сөйлеуді тану» түймесін бас.",
 "Видео передано. Ждём ответа ClipFind…": "Бейне жіберілді. ClipFind жауабын күтіп жатырмыз…",
 "Файл больше допустимого размера.": "Файл рұқсат етілген өлшемнен үлкен.",
 "ClipFind не принял видео. Попробуйте снова.": "ClipFind бейнені қабылдамады. Қайта көр.",
 "Отменено": "Тоқтатылды",
 "Связь оборвалась. Попробуйте загрузить видео снова.": "Байланыс үзілді. Бейнені қайта жүктеп көр.",
 "Ход загрузки": "Жүктеу барысы",
 "Загружаем видео…": "Бейне жүктеліп жатыр…",
 "Загрузка отменена. Можно попробовать снова.": "Жүктеу тоқтатылды. Қайталап көруге болады.",
 "Модель: ": "Модель: ",
 "Ход обработки": "Өңдеу барысы",
 "Сначала добавь и обработай видео.": "Алдымен бейне қосып, оны өңде.",
 "Модели поиска лица пока не подключены.": "Бетті іздеу модельдері әлі қосылмаған.",
 "Ищем лицо в кадрах…": "Бетті кадрлардан іздеп жатырмыз…",
 " кадров с совпадением.": " кадрдан сәйкестік табылды.",
 "Не удалось обработать фото.": "Фотосуретті өңдеу мүмкін болмады.",
 "Выбери лицо для поиска в кадре.": "Кадрдан іздейтін адамның суретін таңда.",
 "Удалить видео и его расшифровку из ClipFind? Исходный файл останется на компьютере.": "Бейне мен оның мәтінін ClipFind ішінен жоямыз ба? Бастапқы файл компьютерде қалады.",
 "Видео не выбрано": "Бейне таңдалмады",
 "НЕТ ФАЙЛА": "ФАЙЛ ЖОҚ",
 "Добавляем фото…": "Фото қосылып жатыр…",
 "ФРАГМЕНТОВ": "ҮЗІНДІ",
 "ФРАГМЕНТ": "ҮЗІНДІ",
 "ФРАГМЕНТА": "ҮЗІНДІ",
 "Слова в исходной форме. Фраза целиком — выше в списке.": "Сөздерді берілген қалпында іздейді. Дәл тіркестер тізімнің басында тұрады.",
 "Ищет слова и их формы.": "Сөздерді және олардың түрлерін іздейді.",
 "Ищет близкие по смыслу фрагменты, даже без совпадения слов.": "Сөздер бірдей болмаса да, мағынасы ұқсас үзінділерді іздейді.",
 "ClipFind вернул результат в другом режиме.": "ClipFind нәтижені басқа режимде қайтарды.",
 "Не удалось выполнить поиск.": "Іздеуді орындау мүмкін болмады.",
 " Можно вручную выбрать «Точно».": " «Дәл іздеу» режимін таңдап көр.",
 " Фильтр лица применяется к первым 20 результатам поиска.": " Адам бойынша сүзгі іздеудің алғашқы 20 нәтижесіне қолданылады.",
 "Ищем фрагменты": "Үзінділер ізделіп жатыр",
 "Результаты появятся здесь.": "Нәтижелер осында шығады.",
 "Поиск не выполнен": "Іздеу орындалмады",
 "Выбери «Точно» или попробуй снова.": "«Дәл іздеу» режимін таңда немесе қайта көр.",
 "Ничего не найдено": "Ештеңе табылмады",
 "Попробуй убрать фильтр по лицу или измени запрос.": "Адам бойынша сүзгіні алып таста немесе басқа сөз іздеп көр.",
 "Попробуй другое слово или короткую фразу.": "Басқа сөз немесе қысқа сөз тіркесін іздеп көр.",
 "Нет распознанных реплик": "Танылған сөйлемдер жоқ",
 "Попробуй видео с более чёткой речью.": "Сөзі анығырақ естілетін бейнені қолданып көр.",
 "Расшифровка готовится": "Сөйлеу мәтінге түсіріліп жатыр",
 "Когда обработка закончится, здесь появятся фразы.": "Өңдеу аяқталғанда сөйлемдер осында шығады.",
 "Расшифровки пока нет": "Мәтін әлі дайын емес",
 "После распознавания здесь появятся фразы с таймкодами.": "Сөйлеу танылған соң, мұнда уақыт белгісі бар сөйлемдер шығады.",
 "Лицо найдено рядом с фрагментом": "Осы үзіндінің маңында таңдалған адам кадрда бар",
 "Не удалось открыть таймкод. Проверь, воспроизводится ли видео.": "Осы уақыт белгісіне өту мүмкін болмады. Бейне ойнатыла ма, тексер.",
 "Вырезать": "Қиып алу",
 "Вырезать фрагмент с ": "Үзіндіні мына уақыттан бастап қиып алу: ",
 "Править": "Түзету",
 "Исправить реплику с ": "Сөйлемді мына уақыттан бастап түзету: ",
 "Модель речи не подключена. Проверь запуск ClipFind.": "Сөйлеуді тану моделі қосылмаған. ClipFind іске қосулы ма, тексер.",
 "Сохранённое видео": "Сақталған бейне",
 " из ": " / ",
 " кадров с нужным лицом найдено · ": " кадрдан ізделген бет табылды · ",
 " ложных совпадений из ": " жалған сәйкестік / ",
 " кадров без него.": " адам жоқ кадр.",
 "Проверка на тестовом ролике: ": "Сынақ бейнесінде тексерілді: ",
 " сек. в синтетических условиях. Точность ваших видео может отличаться.": " сек. Жасанды сынақ жағдайы. Өз бейнеңдегі дәлдік басқаша болуы мүмкін.",
 " (записей: ": " (жазба саны: ",
 " FastConformer в приложении (казахский, пропуск тишины): ": " Қолданбадағы FastConformer (қазақша, үнсіз бөліктер өткізіледі): ",
 "Whisper Turbo, доля ошибок в словах (WER): ": "Whisper Turbo, қате сөздер үлесі (WER): ",
 " Проверено на публичных записях чтения FLEURS, не на интервью.": " Сұхбатта емес, FLEURS топтамасындағы ашық оқу жазбаларында тексерілді.",
 "Используй секунды или формат 00:15.5.": "Уақытты секундпен немесе 00:15.5 түрінде жаз.",
 "Выбери отрезок от 0,2 секунды до 5 минут в пределах видео.": "Бейненің ішінен ұзақтығы 0,2 секундтан 5 минутқа дейінгі үзіндіні таңда.",
 "Готовим MP4. Исходное видео останется без изменений.": "MP4 дайындалып жатыр. Бастапқы бейне өзгермейді.",
 "Не удалось вырезать фрагмент.": "Үзіндіні қиып алу мүмкін болмады.",
 "ClipFind не вернул файл MP4.": "ClipFind MP4 файлын қайтармады.",
 "Получен пустой файл.": "Бос файл алынды.",
 "MP4 отправлен в загрузки браузера.": "MP4 браузердің жүктемелеріне жіберілді.",
 "Видео без названия": "Атауы жоқ бейне",
 "Открыт": "Ашық",
 "Открыть": "Ашу",
 "Открыть проект ": "Жобаны ашу: ",
 "Удалить": "Жою",
 "Удалить сохранённый проект ": "Сақталған жобаны жою: ",
 "Сохранённых проектов пока нет. После распознавания нажми «Сохранить на этом ПК».": "Сақталған жоба жоқ. Сөйлеуді танығаннан кейін «Осы компьютерге сақтау» түймесін бас.",
 "НЕТ СВЯЗИ": "БАЙЛАНЫС ЖОҚ",
 "Открыть сохранённый проект? Текущая несохранённая работа будет закрыта.": "Сақталған жобаны ашамыз ба? Қазіргі сақталмаған жұмыс жабылады.",
 "Этот проект больше не сохранён. Обнови список.": "Бұл жоба сақтаулы емес. Тізімді жаңарт.",
 "Удалить сохранённый проект «": "«",
 "» с этого ПК? Копия видео и исправленная расшифровка будут удалены. Исходный файл не изменится.": "» жобасын осы компьютерден жоямыз ба? Бейне көшірмесі мен түзетілген мәтін жойылады. Бастапқы файл өзгермейді.",
 "ClipFind не подтвердил сохранение проекта.": "ClipFind жобаның сақталғанын растамады.",
 "Проект сохранён на этом ПК.": "Жоба осы компьютерге сақталды.",
 "РЕПЛИКА · ": "СӨЙЛЕМ · ",
 "Введи текст реплики: не больше 4 000 символов.": "Ұзындығы 4 000 таңбадан аспайтын сөйлемді жаз.",
 "ClipFind не вернул обновлённую расшифровку.": "ClipFind жаңартылған мәтінді қайтармады.",
 "Текст исправлен и сохранён в проекте.": "Мәтін түзетіліп, жобаға сақталды.",
 "Текст исправлен. Чтобы оставить проект на ПК, нажми «Сохранить на этом ПК».": "Мәтін түзетілді. Жобаны сақтау үшін «Осы компьютерге сақтау» түймесін бас.",
 "English": "Ағылшынша"
};
const SERVER_TEXT = {
 "Недопустимый источник запроса.": "Бұл сұрауға рұқсат жоқ.",
 "Некорректный размер запроса.": "Сұрау көлемі дұрыс көрсетілмеген.",
 "Недостаточно места для загрузки, звука и клипов.": "Видеоны жүктеуге, дыбыс пен үзінділерге дискіде орын жетпейді.",
 "В папке модели нет model.bin.": "Модель қалтасында model.bin файлы жоқ.",
 "Проверяю видео и извлекаю звук…": "Видео тексеріліп, дыбысы бөлініп жатыр…",
 "Запись должна быть не длиннее двух часов.": "Жазба 2 сағаттан аспауы керек.",
 "Распознаю речь локально…": "Сөйлеу компьютерде мәтінге айналып жатыр…",
 "Обработка отменена.": "Өңдеу тоқтатылды.",
 "Не удалось прочитать видео. Попробуй MP4 (H.264).": "Видео ашылмады. MP4 (H.264) файлын қолданып көріңіз.",
 "Не удалось прочитать аудиодорожку.": "Дыбыс жолы оқылмады.",
 "Готово": "Дайын",
 "Разборчивой речи не найдено.": "Анық сөйлеу табылмады.",
 "Распознаю казахскую и русскую речь локально…": "Қазақша және орысша сөйлеу компьютерде мәтінге айналып жатыр…",
 "Распознаю казахскую речь локально…": "Қазақша сөйлеу компьютерде мәтінге айналып жатыр…",
 "CUDA недоступна, распознаю на процессоре…": "CUDA қолжетімсіз. Сөйлеу процессор арқылы мәтінге айналып жатыр…",
 "Не удалось обработать видео.": "Видео өңделмеді.",
 "Видео недоступно.": "Видео қолжетімсіз.",
 "Модели YuNet и SFace не готовы.": "YuNet және SFace модельдері әлі дайын емес.",
 "Добавь фото JPG, PNG или WebP.": "JPG, PNG немесе WebP форматындағы суретті қосыңыз.",
 "Скачай клип со страницы ClipFind.": "Үзіндіні ClipFind бетінен жүктеп алыңыз.",
 "Ищу лицо в кадрах…": "Бет-әлпет кадрлардан ізделіп жатыр…",
 "Дождись окончания обработки.": "Өңдеу аяқталғанша күтіңіз.",
 "Загружаю фото…": "Сурет жүктеліп жатыр…",
 "Дождись обработки перед удалением.": "Жою үшін өңдеу аяқталғанша күтіңіз.",
 "Дождись окончания распознавания или сохранения.": "Мәтінге айналдыру немесе сақтау аяқталғанша күтіңіз.",
 "Начало и конец должны быть внутри видео; конец должен быть позже начала.": "Басы мен соңы видеоның ішінде болуы керек. Соңы басынан кейін болуы тиіс.",
 "Длина клипа: от 0,2 секунды до 5 минут.": "Үзіндінің ұзақтығы: 0,2 секундтан 5 минутқа дейін.",
 "Уже готовится другой клип. Попробуй через несколько секунд.": "Басқа үзінді дайындалып жатыр. Бірнеше секундтан кейін қайталап көріңіз.",
 "Клип не успел сохраниться. Попробуй выбрать более короткий фрагмент.": "Үзінді уақытында сақталмады. Қысқарақ бөлікті таңдаңыз.",
 "Не удалось вырезать клип. Попробуй MP4 с дорожкой видео.": "Үзінді қиылмады. Бейне жолы бар MP4 файлын қолданып көріңіз.",
 "Останови видео и попробуй ещё раз.": "Видеоны тоқтатып, қайталап көріңіз.",
 "Не удалось обработать фото.": "Сурет өңделмеді.",
 "Реплика не может быть пустой.": "Сөйлем мәтіні бос болмауы керек.",
 "Выбери способ поиска.": "Іздеу тәсілін таңдаңыз.",
 "Введи слово или фразу.": "Сөзді немесе сөз тіркесін енгізіңіз.",
 "Локальная модель поиска по смыслу не установлена.": "Мағына бойынша іздеу моделі осы компьютерге орнатылмаған.",
 "Такой проект уже есть на диске.": "Мұндай жоба дискіде бар.",
 "На диске мало места для сохранения копии видео.": "Видео көшірмесін сақтауға дискіде орын жетпейді.",
 "Не удалось сохранить проект на диск. Проверь свободное место и права доступа.": "Жоба дискіге сақталмады. Бос орынды және жазу рұқсатын тексеріңіз.",
 "Реплика не найдена.": "Сөйлем табылмады.",
 "Сначала распознай речь.": "Алдымен сөйлеуді мәтінге айналдырыңыз.",
 "Сократи запрос до 50 слов.": "Сұрауды 50 сөзге дейін қысқартыңыз.",
 "Не удалось выполнить поиск. Попробуй поиск по словам.": "Іздеу орындалмады. Сөз бойынша іздеп көріңіз.",
 "Открыт сохранённый проект.": "Сақталған жоба ашылды.",
 "Не удалось сохранить исправление.": "Түзету сақталмады.",
 "Недостаточно места на диске для видео, звука и клипов.": "Видео, дыбыс және үзінділер үшін дискіде орын жетпейді.",
 "Видео не найдено или сеанс завершён.": "Видео табылмады немесе сеанс аяқталған.",
 "Выбери MP4, MOV или WebM.": "MP4, MOV немесе WebM файлын таңдаңыз.",
 "Неизвестный язык.": "Бұл тілге қолдау көрсетілмейді.",
 "Некорректный номер загрузки.": "Жүктеу нөмірі дұрыс емес.",
 "Передай исходный видеофайл.": "Түпнұсқа видеофайлды жіберіңіз.",
 "Укажи размер видео.": "Видео көлемін көрсетіңіз.",
 "Файл пуст.": "Файл бос.",
 "Размер видео не совпадает с запросом.": "Видео көлемі сұрауда көрсетілген көлемге сәйкес келмейді.",
 "FastConformer не установлен.": "FastConformer орнатылмаған.",
 "Загрузка занята. Дождись завершения или освободи место в очереди.": "Жүктеу кезегі толы. Аяқталғанша күтіңіз немесе кезектен орын босатыңыз.",
 "Загрузка видео.": "Видео жүктеліп жатыр.",
 "В очереди на обработку.": "Өңдеу кезегінде.",
 "Видео загрузилось не полностью.": "Видео толық жүктелмеді.",
 "Загрузка отменена.": "Жүктеу тоқтатылды.",
 "Не удалось записать видео: проверь свободное место.": "Видео дискіге жазылмады. Бос орынды тексеріңіз.",
 "Обработка уже закончилась.": "Өңдеу аяқталған.",
 "Останавливаю обработку.": "Өңдеу тоқтатылып жатыр.",
 "Файл слишком большой.": "Файл тым үлкен.",
 "Загрузка прервана.": "Жүктеу үзіліп қалды.",
 "Размер видео превысил заявленный.": "Видео көлемі көрсетілген мөлшерден асты.",
 "Файл пустой.": "Файл бос."
};
let interfaceLanguage = "kk";
try { if (localStorage.getItem("clipfind:interface-language") === "ru") interfaceLanguage = "ru"; } catch {}
function locale() { return interfaceLanguage === "kk" ? "kk-KZ" : "ru-RU"; }
function t(ru) { return interfaceLanguage === "kk" ? (TRANSLATIONS[ru] ?? ru) : ru; }
function serverText(value, fallback) {
 if(!value) return fallback ?? "";
 if(interfaceLanguage==="ru") return value;
 if(Object.hasOwn(TRANSLATIONS,value)) return TRANSLATIONS[value];
 if(Object.hasOwn(SERVER_TEXT,value)) return SERVER_TEXT[value];
 let match=value.match(/^Файл слишком большой\. Лимит(?: видео)?: (.+) МиБ\.$/u);
 if(match)return "Файл тым үлкен. Шекті көлем: "+match[1]+" МиБ.";
 match=value.match(/^Совпадений в выбранных кадрах: (\d+)$/u);
 if(match)return "Таңдалған кадрлардағы сәйкестіктер: "+match[1];
 return fallback ?? t("Не удалось выполнить действие.");
}

const $=id=>document.getElementById(id), ui=Object.fromEntries(Array.from(document.querySelectorAll("[id]"),el=>[el.id,el]));
const LANGS={auto:["Авто (один язык)","авто"],kk:["Қазақша","казахский"],ru:["Русский","русский"],en:["English","английский"],"kk-ru":["Қазақша + русский (бета)","казахский + русский"]};
for(const [code,[label]] of Object.entries(LANGS)){const option=document.createElement("option");option.value=code;option.textContent=t(label);if(code==="kk-ru")option.hidden=option.disabled=true;ui.language.append(option)}
ui.language.value="kk";
function languageName(code){if(!code)return "";try{return LANGS[code]?t(LANGS[code][1]):new Intl.DisplayNames([locale()],{type:"language",fallback:"code"}).of(code)}catch{return String(code)}}
const DEFAULT_UPLOAD_LIMIT=4*1024**3;
const state={uploadLimit:DEFAULT_UPLOAD_LIMIT,xhr:null,canceling:false,id:null,job:null,file:null,ref:null,uploading:false,facePosting:false,asr:null,face:null,timer:null,seq:0,limit:80,url:null,active:null,projects:[],projectSeq:0,projectBusy:false,semantic:false,mixedBeta:false,searchTimer:null,searchController:null,remote:null};
const statusText=()=>({cancelling:t("Останавливаем обработку…"),cancelled:t("Обработка отменена. Уберите файл, чтобы выбрать другой."),queued:t("Видео в очереди."),processing:t("Распознаём речь. Обычно длинные записи обрабатываются дольше."),ready:t("Готово. Введи слово или фразу справа."),error:t("Не удалось распознать речь.")});
async function api(path,options){let res;try{res=await fetch(path,{cache:"no-store",...options})}catch(err){if(err.name==="AbortError")throw err;throw new Error(t("Сервис не ответил. Проверь, запущен ли ClipFind."))}if(res.status===204)return {};let data;try{data=await res.json()}catch{throw new Error(t("Сервис не ответил. Проверь, запущен ли ClipFind."))}if(!res.ok){throw new Error(typeof data.detail==="string"?serverText(data.detail):t("Не удалось выполнить действие."))}return data}
function message(el,txt,error=false){el.hidden=!txt;el.textContent=txt||"";el.dataset.error=String(error)}
function fmt(seconds){seconds=Math.max(0,Math.floor(seconds||0));let h=Math.floor(seconds/3600),m=Math.floor(seconds/60)%60,s=seconds%60;return (h?h+":"+String(m).padStart(2,"0"):String(m).padStart(2,"0"))+":"+String(s).padStart(2,"0")}
function ruler(){const el=ui.player;ui.time.textContent=fmt(el.currentTime);ui.duration.textContent=Number.isFinite(el.duration)?fmt(el.duration):"—:—";ui.needle.style.left=(el.duration?Math.min(100,el.currentTime/el.duration*100):0)+"%"}
for(const event of ["timeupdate","loadedmetadata","durationchange","emptied"])ui.player.addEventListener(event,ruler);
function source(url){if(state.url){URL.revokeObjectURL(state.url);state.url=null}if(url){ui.player.src=url;ui.player.hidden=false;ui.drop.hidden=true}else{ui.player.removeAttribute("src");ui.player.load();ui.player.hidden=true;ui.drop.hidden=false}ruler()}
function remembered(val){try{if(val)sessionStorage.setItem("clipfind:job",val);else sessionStorage.removeItem("clipfind:job")}catch{}}
function schedule(){clearTimeout(state.timer);state.timer=setTimeout(poll,1000)}
function busy(s){return s==="queued"||s==="processing"||s==="cancelling"}
function setUploadLimit(value){
 state.uploadLimit=Number.isSafeInteger(value)&&value>0?value:DEFAULT_UPLOAD_LIMIT;
 const gib=state.uploadLimit/1024**3,mib=state.uploadLimit/1024**2;
 const format=new Intl.NumberFormat(locale(),{maximumFractionDigits:2});
 ui["upload-limit"].textContent=interfaceLanguage==="kk"?format.format(gib>=1?gib:mib)+(gib>=1?" ГиБ":" МиБ")+" дейін":t("До ")+format.format(gib>=1?gib:mib)+(gib>=1?t(" ГиБ"):t(" МиБ"));
}
function validSize(file){
 if(!file.size){message(ui.status,t("Этот файл пустой."),true);return false}
 if(file.size>state.uploadLimit){message(ui.status,t("Файл больше допустимого размера. ")+ui["upload-limit"].textContent+".",true);return false}
 return true;
}
function controls(){const job=state.job, blocked=state.uploading||!!state.id;
 ui.start.disabled=state.projectBusy||!state.file||blocked||state.asr===false;
 ui.pick.disabled=state.projectBusy||blocked;
 ui.language.disabled=blocked;
 const cancelJob=busy(job?.status);
 ui["cancel-job"].hidden=!state.uploading&&!cancelJob;
 ui["cancel-job"].disabled=job?.status==="cancelling"||state.canceling||state.uploading&&!state.xhr&&!cancelJob;
 ui["cancel-job"].textContent=job?.status==="cancelling"||state.canceling?t("Отменяем…"):state.uploading?t("Отменить загрузку"):t("Отменить обработку");
 ui.remove.hidden=!!job?.saved||state.uploading||!state.file&&!state.id;
 ui["save-project"].hidden=job?.status!=="ready"||!!job.saved;
 ui["save-project"].disabled=projectBusy();
 ui["close-project"].hidden=!job?.saved;
 ui["close-project"].disabled=projectBusy();
 updateProjectControls();
 ui.remove.disabled=state.projectBusy||state.uploading||busy(job?.status)||busy(job?.face_status)||state.facePosting;
 const faceReady=!state.projectBusy&&job?.status==="ready"&&state.face!==false&&ui.consent.checked&&!state.facePosting&&!busy(job?.face_status);
 ui["face-pick"].disabled=!faceReady;
 ui["face-start"].disabled=!faceReady||!state.ref;
 ui.search.disabled=job?.status!=="ready"||!(job.segments?.length);
 ui["search-mode"].disabled=ui.search.disabled;
 const sem=ui["search-mode"].querySelector('option[value="semantic"]');sem.hidden=sem.disabled=!state.semantic;
 const mixed=ui.language.querySelector('option[value="kk-ru"]');mixed.hidden=mixed.disabled=!state.mixedBeta;
 if(!state.semantic&&ui["search-mode"].value==="semantic")ui["search-mode"].value="exact";
 if(!state.mixedBeta&&ui.language.value==="kk-ru")ui.language.value="kk";
 ui["filter-wrap"].hidden=job?.face_status!=="ready";
 ui.filter.disabled=job?.face_status!=="ready";
}
function choose(file){if(!file||state.id||state.uploading||state.projectBusy)return;if(!/\.mp4$/i.test(file.name)){message(ui.status,t("Выбери файл с расширением .mp4."),true);return}
 if(!validSize(file))return;
 state.file=file;ui.filename.textContent=file.name;ui.media.textContent="MP4";source(URL.createObjectURL(file));state.url=ui.player.src;message(ui.status,t("Файл выбран. Нажми «Распознать речь»."));controls();ui.start.scrollIntoView({block:"nearest"});ui.start.focus({preventScroll:true})
}
ui.pick.addEventListener("click",()=>ui.video.click());
ui.video.addEventListener("change",()=>choose(ui.video.files[0]));
for(const name of ["dragover","dragleave","drop"])ui.stage.addEventListener(name,e=>{e.preventDefault();if(name==="dragover"&&!state.id)ui.stage.classList.add("drag");else ui.stage.classList.remove("drag");if(name==="drop")choose(e.dataTransfer.files[0])});
function uploadVideo(file,language){
 return new Promise((resolve,reject)=>{
  const xhr=new XMLHttpRequest();
  const uploadId=crypto.randomUUID().replaceAll("-","");
  xhr.clipfindUploadId=uploadId;
  const params=new URLSearchParams({filename:file.name,language,upload_id:uploadId});
  xhr.open("POST","/api/uploads?"+params);
  xhr.setRequestHeader("Content-Type","application/octet-stream");
  xhr.setRequestHeader("X-File-Size",String(file.size));
  xhr.responseType="json";
  xhr.upload.addEventListener("progress",event=>{
   if(state.xhr!==xhr)return;
   const percentage=Math.min(100,Math.floor(event.loaded*100/file.size));
   ui.progress.value=percentage;ui.percent.textContent=percentage+"%";
   if(percentage===100)message(ui.status,t("Видео передано. Ждём ответа ClipFind…"));
  });
  xhr.addEventListener("load",()=>{
   const result=xhr.response;
   if(xhr.status>=200&&xhr.status<300&&result?.id){resolve(result);return}
   reject(new Error(typeof result?.detail==="string"?serverText(result.detail):xhr.status===413?t("Файл больше допустимого размера."):t("ClipFind не принял видео. Попробуйте снова.")));
  });
  xhr.addEventListener("abort",()=>reject(new DOMException(t("Отменено"),"AbortError")));
  xhr.addEventListener("error",()=>reject(new Error(t("Связь оборвалась. Попробуйте загрузить видео снова."))));
  state.xhr=xhr;controls();xhr.send(file);
 });
}
ui.upload.addEventListener("submit",async e=>{
 e.preventDefault();
 if(!state.file||state.id||state.uploading||!validSize(state.file))return;
 state.uploading=true;ui["progress-box"].hidden=false;
 ui.progress.setAttribute("aria-label",t("Ход загрузки"));
 ui.progress.value=0;ui.percent.textContent="0%";
 message(ui.status,t("Загружаем видео…"));
 try{
  const response=await uploadVideo(state.file,ui.language.value);
  state.id=response.id;remembered(state.id);state.job={status:"queued"};state.file=null;
  state.uploading=false;state.xhr=null;controls();await poll();
 }catch(err){
  ui["progress-box"].hidden=true;
  message(ui.status,err.name==="AbortError"?t("Загрузка отменена. Можно попробовать снова."):err.message,err.name!=="AbortError");
 }finally{state.uploading=false;state.xhr=null;controls()}
});
ui["cancel-job"].addEventListener("click",async()=>{
 if(state.xhr){
  const uploadId=state.xhr.clipfindUploadId;
  state.xhr.abort();
  if(uploadId)api("/api/jobs/"+encodeURIComponent(uploadId)+"/cancel",{method:"POST"}).catch(()=>{});
  return
 }
 if(!state.id||!busy(state.job?.status)||state.job?.status==="cancelling"||state.canceling)return;
 const id=state.id;state.canceling=true;controls();
 try{const job=await api("/api/jobs/"+encodeURIComponent(id)+"/cancel",{method:"POST"});if(state.id===id){if(job?.status){state.job=job;state.seq++;controls()}await poll()}}
 catch(err){if(state.id===id)message(ui.status,err.message,true)}
 finally{state.canceling=false;controls()}
});
function presentJob(job){
  if(job.filename)ui.filename.textContent=job.filename;
  const detected=job.status==="ready"?languageName(job.detected_language):"";
  const extension=job.filename?.split(".").pop()?.toUpperCase()||"MP4";
  ui.media.textContent=detected?extension+" · "+detected:extension;
  message(ui["asr-model"],typeof job.asr_model==="string"&&job.asr_model?t("Модель: ")+job.asr_model:"");
  ui["progress-box"].hidden=!busy(job.status);
  ui.progress.setAttribute("aria-label",t("Ход обработки"));
  ui.progress.value=Math.max(0,Math.min(100,Number(job.progress)||0));ui.percent.textContent=ui.progress.value+"%";
  message(ui.status,serverText(job.message,statusText()[job.status]||""),job.status==="error");
  if(job.status!=="ready")message(ui["face-status"],t("Сначала добавь и обработай видео."));
  else if(state.face===false)message(ui["face-status"],t("Модели поиска лица пока не подключены."));
  else if(busy(job.face_status))message(ui["face-status"],serverText(job.face_message,t("Ищем лицо в кадрах…")));
  else if(job.face_status==="ready")message(ui["face-status"],((job.face_times?.length||0)+t(" кадров с совпадением.")));
  else if(job.face_status==="error")message(ui["face-status"],serverText(job.face_message,t("Не удалось обработать фото.")),true);
  else message(ui["face-status"],t("Выбери лицо для поиска в кадре."));
}
async function poll(){if(!state.id)return;const id=state.id,token=++state.seq;try{const job=await api("/api/jobs/"+encodeURIComponent(id));if(id!==state.id||token!==state.seq)return;const was=state.job;state.job=job;
  presentJob(job);
  if(job.face_status!=="ready")ui.filter.checked=false;controls();
  if(was?.status!==job.status||was?.face_status!==job.face_status)render();
  if(busy(job.status)||busy(job.face_status)||job.face_status==="idle"&&state.facePosting)schedule()
 }catch(err){if(state.id!==id)return;message(ui.status,err.message,true);schedule()}}
ui.remove.addEventListener("click",async()=>{if(state.job?.saved||projectBusy())return;if(state.id){if(!confirm(t("Удалить видео и его расшифровку из ClipFind? Исходный файл останется на компьютере.")))return;try{await api("/api/jobs/"+encodeURIComponent(state.id),{method:"DELETE"})}catch(err){message(ui.status,err.message,true);return}}
 clearTimeout(state.timer);state.seq++;Object.assign(state,{id:null,job:null,file:null,ref:null,limit:80,active:null});remembered(null);source(null);clearRemote();message(ui["asr-model"],"");ui.video.value="";ui.reference.value="";ui.search.value="";ui.filter.checked=false;ui.consent.checked=false;ui.filename.textContent=t("Видео не выбрано");ui.media.textContent=t("НЕТ ФАЙЛА");ui["reference-name"].textContent="";ui["progress-box"].hidden=true;message(ui.status,"");message(ui["face-status"],t("Сначала добавь и обработай видео."));controls();render();ui.pick.focus()});
ui.consent.addEventListener("change",controls);ui["face-pick"].addEventListener("click",()=>ui.reference.click());
ui.reference.addEventListener("change",()=>{state.ref=ui.reference.files[0]||null;ui["reference-name"].textContent=state.ref?.name||"";controls()});
ui["face-form"].addEventListener("submit",async e=>{e.preventDefault();if(ui["face-start"].disabled||!state.ref||!state.id)return;state.facePosting=true;controls();const data=new FormData();data.append("image",state.ref);message(ui["face-status"],t("Добавляем фото…"));
 try{await api("/api/jobs/"+encodeURIComponent(state.id)+"/face",{method:"POST",body:data});state.job.face_status="queued";ui.filter.checked=false;await poll();if(busy(state.job?.face_status))schedule()}catch(err){message(ui["face-status"],err.message,true)}finally{state.facePosting=false;controls()}});
const normalize=s=>s.normalize("NFKC").toLocaleLowerCase((state.job?.detected_language||state.job?.language)==="tr"?"tr":"und").replaceAll("ё","е").replace(/[^\p{L}\p{N}]+/gu," ").trim();
const words=s=>normalize(s).split(/\s+/).filter(Boolean);
function matchScore(s,q){if(!q)return 1;const n=" "+normalize(s)+" ", terms=words(q);if(!terms.length)return 1;if(n.includes(" "+terms.join(" ")+" "))return 3;return terms.every(t=>n.includes(" "+t+" "))?2:0}
function marked(el,txt,q){const terms=words(q);for(const part of txt.split(/([\p{L}\p{N}]+)/gu)){const n=normalize(part);if(n&&terms.includes(n)){const mark=document.createElement("mark");mark.textContent=part;el.append(mark)}else el.append(document.createTextNode(part))}}
function fragments(n){const x=n%100,y=n%10;return n+" "+(x>=11&&x<=14?t("ФРАГМЕНТОВ"):y===1?t("ФРАГМЕНТ"):y>=2&&y<=4?t("ФРАГМЕНТА"):t("ФРАГМЕНТОВ"))}
function setEmpty(title,text){ui["empty-title"].textContent=title;ui["empty-text"].textContent=text;ui.empty.hidden=false}

const SEARCH_HINT=()=>({exact:t("Слова в исходной форме. Фраза целиком — выше в списке."),forms:t("Ищет слова и их формы."),semantic:t("Ищет близкие по смыслу фрагменты, даже без совпадения слов.")});
function clearRemote(){
 clearTimeout(state.searchTimer);
 if(state.searchController)state.searchController.abort();
 state.searchController=null;state.remote=null;
}
function requestSearch(){
 clearRemote();state.limit=80;
 const id=state.id,mode=ui["search-mode"].value||"exact",query=ui.search.value.trim();
 if(!id||state.job?.status!=="ready"||!query||mode==="exact"){render();return}
 if(mode==="semantic"&&!state.semantic){render();return}
 const ctrl=new AbortController(),remote={id,mode,query,status:"waiting",matches:new Map()};
 state.searchController=ctrl;state.remote=remote;
 state.searchTimer=setTimeout(async()=>{
  try{
   const payload=await api("/api/jobs/"+encodeURIComponent(id)+"/search",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({query,mode,limit:20}),signal:ctrl.signal});
   if(state.remote!==remote||ctrl.signal.aborted)return;
   if(payload.mode!==mode||!Array.isArray(payload.matches))throw new Error(t("ClipFind вернул результат в другом режиме."));
   const matches=new Map();
   for(const item of payload.matches){
    if(Number.isInteger(item?.index)&&item.index>=0&&Number.isFinite(item.score)&&!matches.has(item.index))matches.set(item.index,{score:item.score,rank:matches.size})
   }
   remote.status="ready";remote.matches=matches;
  }catch(err){
   if(state.remote!==remote||ctrl.signal.aborted)return;
   remote.status="error";remote.error=err.message||t("Не удалось выполнить поиск.");
  }finally{
   if(state.remote===remote&&!ctrl.signal.aborted){state.searchController=null;render()}
  }
 },220);
 render();
}
function render(){const segs=Array.isArray(state.job?.segments)?state.job.segments:[], q=ui.search.value.trim(), times=Array.isArray(state.job?.face_times)?state.job.face_times:[];
 const mode=ui["search-mode"].value||"exact", usingRemote=!!q&&mode!=="exact";
 const remote=usingRemote&&state.remote?.id===state.id&&state.remote?.mode===mode&&state.remote?.query===q?state.remote:null;
 let hint=!ui.search.disabled?SEARCH_HINT()[mode]||"":"";
 if(remote?.status==="error")hint=remote.error+t(" Можно вручную выбрать «Точно».");
 else if(usingRemote&&ui.filter.checked)hint+=t(" Фильтр лица применяется к первым 20 результатам поиска.");
 message(ui["search-help"],hint,remote?.status==="error");
 let rows=segs.map((s,index)=>({s,index})).filter(({s})=>Number.isFinite(s?.start)&&Number.isFinite(s.end)&&typeof s.text==="string"&&s.text.trim()).map(({s,index})=>({s,index,score:usingRemote?0:matchScore(s.text,q),hit:remote?.matches.get(index),inFrame:times.some(t=>t>=s.start-1.5&&t<=s.end+1.5)})).filter(r=>(usingRemote?r.hit:!!r.score)&&(!ui.filter.checked||r.inFrame)).sort((a,b)=>usingRemote?a.hit.rank-b.hit.rank:b.score-a.score||a.s.start-b.s.start);
 ui.count.textContent=fragments(rows.length);ui.results.replaceChildren();ui.empty.hidden=!!rows.length;ui.more.hidden=rows.length<=state.limit;
 if(!rows.length){if(state.job?.status==="ready"){if(usingRemote&&remote?.status==="waiting")setEmpty(t("Ищем фрагменты"),t("Результаты появятся здесь."));else if(usingRemote&&remote?.status==="error")setEmpty(t("Поиск не выполнен"),t("Выбери «Точно» или попробуй снова."));else if(q||ui.filter.checked)setEmpty(t("Ничего не найдено"),ui.filter.checked?t("Попробуй убрать фильтр по лицу или измени запрос."):t("Попробуй другое слово или короткую фразу."));else setEmpty(t("Нет распознанных реплик"),t("Попробуй видео с более чёткой речью."))}else if(busy(state.job?.status))setEmpty(t("Расшифровка готовится"),t("Когда обработка закончится, здесь появятся фразы."));else setEmpty(t("Расшифровки пока нет"),t("После распознавания здесь появятся фразы с таймкодами."));return}
 const group=document.createDocumentFragment();for(const row of rows.slice(0,state.limit)){
  const {s}=row,b=document.createElement("button"),timeNode=document.createElement("time"),body=document.createElement("span"),arrow=document.createElement("span");
  b.className="result";b.type="button";b.setAttribute("aria-label",fmt(s.start)+" "+s.text);b.setAttribute("aria-current",String(state.active===s.start));timeNode.textContent=fmt(s.start);marked(body,s.text,q);
  if(row.inFrame&&state.job?.face_status==="ready"){const tag=document.createElement("small");tag.textContent=t("Лицо найдено рядом с фрагментом");body.append(tag)}
  arrow.textContent="↗";arrow.setAttribute("aria-hidden","true");b.append(timeNode,body,arrow);b.addEventListener("click",()=>{try{ui.player.currentTime=s.start}catch{message(ui.status,t("Не удалось открыть таймкод. Проверь, воспроизводится ли видео."),true);return}state.active=s.start;ui.results.querySelectorAll("[aria-current=true]").forEach(x=>x.setAttribute("aria-current","false"));b.setAttribute("aria-current","true");if(window.matchMedia("(max-width: 680px)").matches)ui.player.scrollIntoView({block:"nearest"});ui.player.play().catch(()=>{})});const wrap=document.createElement("div"),cut=document.createElement("button");wrap.className="result-row";cut.type="button";cut.className="secondary cut";cut.textContent=t("Вырезать");cut.setAttribute("aria-label",t("Вырезать фрагмент с ")+fmt(s.start));cut.addEventListener("click",()=>openClip(s));const tools=document.createElement("div"),edit=document.createElement("button");tools.className="result-tools";edit.type="button";edit.className="secondary";edit.textContent=t("Править");edit.setAttribute("aria-label",t("Исправить реплику с ")+fmt(s.start));edit.addEventListener("click",()=>openEdit(row.index,s));tools.append(edit,cut);wrap.append(b,tools);group.append(wrap)
 }ui.results.append(group)
}
ui.search.addEventListener("input",requestSearch);ui["search-mode"].addEventListener("change",requestSearch);ui.filter.addEventListener("change",()=>{state.limit=80;render()});ui.more.addEventListener("click",()=>{state.limit+=80;render()});
document.addEventListener("keydown",e=>{if(e.key==="/"&&!ui.search.disabled&&!e.altKey&&!e.metaKey&&!e.ctrlKey&&!e.target.closest("input, textarea, select, [contenteditable]")){e.preventDefault();ui.search.focus()}});
setUploadLimit(DEFAULT_UPLOAD_LIMIT);
(async()=>{try{const info=await api("/api/status");setUploadLimit(info.upload_limit_bytes);state.asr=info.asr;state.face=info.face;state.semantic=info.semantic===true;state.mixedBeta=info.mixed_beta===true;controls();if(info.asr===false)message(ui.status,t("Модель речи не подключена. Проверь запуск ClipFind."),true)}catch(err){message(ui.status,err.message,true)}let id;try{id=sessionStorage.getItem("clipfind:job")}catch{}if(id&&/^[a-z0-9_-]{1,100}$/i.test(id)){try{const job=await api("/api/jobs/"+encodeURIComponent(id));state.id=id;ui.filename.textContent=job.filename||t("Сохранённое видео");ui.media.textContent="MP4";source("/api/jobs/"+encodeURIComponent(id)+"/video");await poll();renderProjects()}catch{remembered(null)}}controls()})();

function renderFaceQuality(data){
 const face=data?.face, run=face?.overall;
 if(!run||![run.tp,run.positive,run.fp,run.negative,face.seconds_of_video].every(Number.isFinite))return;
 ui["quality-result"].textContent=interfaceLanguage==="kk"?"Ізделген бет бар "+run.positive+" кадрдың "+run.tp+"-інде табылды. Бет жоқ "+run.negative+" кадрдың "+run.fp+"-інде жалған сәйкестік шықты.":run.tp+t(" из ")+run.positive+t(" кадров с нужным лицом найдено · ")+run.fp+t(" ложных совпадений из ")+run.negative+t(" кадров без него.");
 ui["quality-caveat"].textContent=t("Проверка на тестовом ролике: ")+new Intl.NumberFormat(locale(),{maximumFractionDigits:1}).format(face.seconds_of_video)+t(" сек. в синтетических условиях. Точность ваших видео может отличаться.");
 ui.quality.hidden=false;
}

function renderAsrQuality(d){
 const by={...(d?.asr?.test_seconds_by_language??d?.test_seconds_by_language??{}),...(d?.asr_en?.test_seconds_by_language??{})};
 const rows=Object.entries(by||{}).filter(([,v])=>Number.isFinite(v?.summary?.clips)&&v.summary.clips>0&&Number.isFinite(v.summary.wer));
 if(!rows.length)return;
 const f=new Intl.NumberFormat(locale(),{style:"percent",maximumFractionDigits:1}), count=new Intl.NumberFormat(locale());
 const results=rows.map(([code,{summary:row}])=>languageName(code)+": "+f.format(row.wer)+t(" (записей: ")+count.format(row.clips)+")");
 const fc=d?.asr_fastconformer_app?.test_seconds_by_language?.kk?.summary;
 const add=Number.isFinite(fc?.wer)&&Number.isFinite(fc?.clips)?t(" FastConformer в приложении (казахский, пропуск тишины): ")+f.format(fc.wer)+t(" (записей: ")+count.format(fc.clips)+").":"";
 ui["quality-asr"].textContent=t("Whisper Turbo, доля ошибок в словах (WER): ")+results.join(" · ")+"."+add+t(" Проверено на публичных записях чтения FLEURS, не на интервью.");
 ui["quality-asr"].hidden=false;ui.quality.hidden=false;
}

function renderQuality(){if(state.benchmark){renderFaceQuality(state.benchmark);renderAsrQuality(state.benchmark)}}
(async()=>{try{state.benchmark=await api("/api/benchmark");renderQuality()}catch{}})();

function formatInput(seconds){const ms=Math.max(0,Math.round(seconds*1000)),whole=Math.floor(ms/1000),fractional=ms%1000;return fmt(whole)+(fractional?"."+String(fractional).padStart(3,"0").replace(/0+$/,""):"")}
function parseInput(value){
 const txt=value.trim().replace(",",".");
 if(/^\d+(?:\.\d+)?$/.test(txt))return Number(txt);
 const parts=txt.split(":");if(parts.length<2||parts.length>3||!parts.slice(0,-1).every(v=>/^\d+$/.test(v))||!/^\d{1,2}(?:\.\d+)?$/.test(parts.at(-1)))return NaN;
 const n=parts.map(Number);if(n.at(-1)>=60||n.length===3&&n[1]>=60)return NaN;
 return n.reduce((acc,v)=>acc*60+v,0)
}
let clipOwner=null,clipBusy=false;
function openClip(segment){
 if(!state.id||!state.job||state.job.status!=="ready")return;
 clipOwner=state.id;ui["clip-start"].value=formatInput(segment.start);ui["clip-end"].value=formatInput(segment.end);
 ui["clip-quote"].textContent=segment.text;
 message(ui["clip-status"],"");ui["clip-dialog"].showModal();
}
function closeClip(){if(clipBusy)return;ui["clip-dialog"].close();clipOwner=null}
ui["clip-close"].addEventListener("click",closeClip);
ui["clip-cancel"].addEventListener("click",closeClip);
ui["clip-dialog"].addEventListener("cancel",e=>{e.preventDefault();closeClip()});
ui["clip-form"].addEventListener("submit",async e=>{
 e.preventDefault();const owner=clipOwner;
 if(clipBusy||!owner||owner!==state.id)return;
 const start=parseInput(ui["clip-start"].value),requestedEnd=parseInput(ui["clip-end"].value),duration=Number(state.job.duration)||ui.player.duration;
 if(!Number.isFinite(start)||!Number.isFinite(requestedEnd)){message(ui["clip-status"],t("Используй секунды или формат 00:15.5."),true);return}
 const end=Number.isFinite(duration)?Math.min(requestedEnd,duration):requestedEnd;
 if(start<0||end-start<0.2-1e-9||end-start>300||Number.isFinite(duration)&&requestedEnd>duration+0.01){message(ui["clip-status"],t("Выбери отрезок от 0,2 секунды до 5 минут в пределах видео."),true);return}
 const disabled=["clip-start","clip-end","clip-close","clip-cancel","clip-download"].map(id=>ui[id]);
 clipBusy=true;disabled.forEach(el=>el.disabled=true);message(ui["clip-status"],t("Готовим MP4. Исходное видео останется без изменений."));
 try{
  const params=new URLSearchParams({start:String(start),end:String(end)});
  let res;try{res=await fetch("/api/jobs/"+encodeURIComponent(owner)+"/clip?"+params,{cache:"no-store"})}catch{throw new Error(t("Сервис не ответил. Проверь, запущен ли ClipFind."))}
  if(!res.ok){let base=t("Не удалось вырезать фрагмент.");try{const error=await res.json();if(typeof error.detail==="string")base=serverText(error.detail)}catch{}throw new Error(base)}
  if(!(res.headers.get("content-type")||"").includes("video/mp4"))throw new Error(t("ClipFind не вернул файл MP4."));
  const blob=await res.blob();if(!blob.size)throw new Error(t("Получен пустой файл."));
  const url=URL.createObjectURL(blob),a=document.createElement("a");a.href=url;a.download="ClipFind-clip.mp4";document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),30000);
  message(ui["clip-status"],t("MP4 отправлен в загрузки браузера."));
 }catch(err){message(ui["clip-status"],err.message,true)}
 finally{clipBusy=false;disabled.forEach(el=>el.disabled=false)}
});

function resetWorkspace(){
 clearTimeout(state.timer);state.seq++;
 Object.assign(state,{id:null,job:null,file:null,ref:null,limit:80,active:null});remembered(null);source(null);clearRemote();message(ui["asr-model"],"");
 ui.video.value="";ui.reference.value="";ui.search.value="";ui.filter.checked=false;ui.consent.checked=false;ui.filename.textContent=t("Видео не выбрано");ui.media.textContent=t("НЕТ ФАЙЛА");ui["reference-name"].textContent="";ui["progress-box"].hidden=true;
 message(ui.status,"");message(ui["face-status"],t("Сначала добавь и обработай видео."));controls();render();
}
function projectBusy(){
 return state.projectBusy||state.uploading||state.facePosting||busy(state.job?.status)||busy(state.job?.face_status);
}
function updateProjectControls(){
 const disabled=projectBusy();
 for(const el of ui["project-list"].querySelectorAll("button"))el.disabled=disabled||el.dataset.open===state.id;
}
function renderProjects(){
 ui["project-count"].textContent=String(state.projects.length);
 ui["project-list"].replaceChildren();
 for(const p of state.projects){
  const row=document.createElement("div"),details=document.createElement("div"),title=document.createElement("strong"),sub=document.createElement("span"),open=document.createElement("button"),del=document.createElement("button");
  row.className="project-row";title.textContent=p.filename||t("Видео без названия");sub.className="quiet";
  const meta=[Number.isFinite(p.duration)?fmt(p.duration):"",languageName(p.detected_language||p.language)];
  const date=new Date(p.updated_at||p.saved_at);if(Number.isFinite(date.getTime()))meta.push(date.toLocaleDateString(locale()));
  sub.textContent=meta.filter(Boolean).join(" · ");details.append(title,sub);
  open.type=del.type="button";open.className="secondary";del.className="secondary delete-project";
  open.textContent=p.id===state.id?t("Открыт"):t("Открыть");open.dataset.open=p.id;
  open.setAttribute("aria-label",t("Открыть проект ")+title.textContent);del.textContent=t("Удалить");
  del.setAttribute("aria-label",t("Удалить сохранённый проект ")+title.textContent);
  open.addEventListener("click",()=>openProject(p.id));del.addEventListener("click",()=>deleteProject(p.id,title.textContent));
  row.append(details,open,del);ui["project-list"].append(row)
 }
 updateProjectControls();
}
async function refreshProjects(initial=false){
 const token=++state.projectSeq;
 try{
  const data=await api("/api/projects");if(token!==state.projectSeq)return false;
  state.projects=Array.isArray(data.projects)?data.projects.filter(p=>typeof p?.id==="string"&&p.id):[];
  if(initial&&state.projects.length&&!state.id)ui["project-panel"].open=true;
  renderProjects();
  message(ui["project-status"],state.projects.length?"":t("Сохранённых проектов пока нет. После распознавания нажми «Сохранить на этом ПК»."));
  return true;
 }catch(err){if(token===state.projectSeq){ui["project-count"].textContent=t("НЕТ СВЯЗИ");message(ui["project-status"],err.message,true)}return false}
}
async function openProject(id){
 if(projectBusy()||id===state.id)return;
 const replacing=state.file||state.id&&!state.job?.saved;
 if(replacing&&!confirm(t("Открыть сохранённый проект? Текущая несохранённая работа будет закрыта.")))return;
 state.projectBusy=true;controls();
 try{
  const job=await api("/api/jobs/"+encodeURIComponent(id));
  if(!job.saved)throw new Error(t("Этот проект больше не сохранён. Обнови список."));
  if(state.id&&!state.job?.saved)await api("/api/jobs/"+encodeURIComponent(state.id),{method:"DELETE"});
  resetWorkspace();state.id=id;state.job=job;remembered(id);
  source("/api/jobs/"+encodeURIComponent(id)+"/video");
  ui.media.textContent="MP4";ui.filename.textContent=job.filename||t("Сохранённое видео");
  await poll();render();renderProjects();
  ui.stage.scrollIntoView({block:"nearest"});ui.player.focus({preventScroll:true})
 }catch(err){message(ui["project-status"],err.message,true)}
 finally{state.projectBusy=false;controls()}
}
async function deleteProject(id,label){
 if(projectBusy()||!confirm(t("Удалить сохранённый проект «")+label+t("» с этого ПК? Копия видео и исправленная расшифровка будут удалены. Исходный файл не изменится.")))return;
 state.projectBusy=true;controls();
 try{
  if(id===state.id){ui.player.pause();source(null)}
  await api("/api/jobs/"+encodeURIComponent(id),{method:"DELETE"});
  if(id===state.id)resetWorkspace();
  await refreshProjects();
 }catch(err){if(id===state.id)source("/api/jobs/"+encodeURIComponent(id)+"/video");message(ui["project-status"],err.message,true)}
 finally{state.projectBusy=false;controls()}
}
ui["save-project"].addEventListener("click",async()=>{
 if(projectBusy()||!state.id||state.job?.saved||state.job?.status!=="ready")return;
 state.projectBusy=true;controls();
 try{
  const next=await api("/api/jobs/"+encodeURIComponent(state.id)+"/save",{method:"POST"});
  if(next?.saved!==true)throw new Error(t("ClipFind не подтвердил сохранение проекта."));
  state.job=next;ui["project-panel"].open=true;
  if(await refreshProjects())message(ui["project-status"],t("Проект сохранён на этом ПК."));
 }catch(err){message(ui.status,err.message,true)}
 finally{state.projectBusy=false;controls()}
});
ui["close-project"].addEventListener("click",()=>{if(projectBusy()||!state.job?.saved)return;resetWorkspace();renderProjects();ui["project-panel"].open=true;ui.pick.focus()});
let editTarget=null,editBusy=false;
function openEdit(index,segment){
 if(!state.id||state.job?.status!=="ready")return;
 editTarget={id:state.id,index};
 ui["edit-time"].textContent=t("РЕПЛИКА · ")+fmt(segment.start);
 ui["edit-text"].value=segment.text;message(ui["edit-status"],"");
 ui["edit-dialog"].showModal();ui["edit-text"].focus();
}
function closeEdit(){if(editBusy)return;ui["edit-dialog"].close();editTarget=null}
ui["edit-x"].addEventListener("click",closeEdit);ui["edit-cancel"].addEventListener("click",closeEdit);
ui["edit-dialog"].addEventListener("cancel",e=>{e.preventDefault();closeEdit()});
ui["edit-form"].addEventListener("submit",async e=>{
 e.preventDefault();if(editBusy||!editTarget||editTarget.id!==state.id)return;
 const txt=ui["edit-text"].value.trim();
 if(!txt||txt.length>4000){message(ui["edit-status"],t("Введи текст реплики: не больше 4 000 символов."),true);return}
 const {id,index}=editTarget,disabled=["edit-text","edit-x","edit-cancel","edit-submit"].map(k=>ui[k]);editBusy=true;disabled.forEach(el=>el.disabled=true);
 try{
  const next=await api("/api/jobs/"+encodeURIComponent(id)+"/segments/"+index,{method:"PATCH",headers:{"Content-Type":"application/json"},body:JSON.stringify({text:txt})});
  if(state.id!==id)return;
  if(!Array.isArray(next?.segments))throw new Error(t("ClipFind не вернул обновлённую расшифровку."));
  state.job=next;requestSearch();
  message(ui.status,next.saved?t("Текст исправлен и сохранён в проекте."):t("Текст исправлен. Чтобы оставить проект на ПК, нажми «Сохранить на этом ПК»."));
  editBusy=false;closeEdit();
  if(!ui.search.disabled)ui.search.focus({preventScroll:true});
  if(next.saved)await refreshProjects();
 }catch(err){message(ui["edit-status"],err.message,true)}
 finally{editBusy=false;disabled.forEach(el=>el.disabled=false)}
});
refreshProjects(true);

function applyInterfaceLanguage(){
 const i=interfaceLanguage==="kk"?1:0;
 document.documentElement.lang=interfaceLanguage;
 document.querySelectorAll("[data-i18n]").forEach(el=>{el.textContent=PAGE_TEXT[el.dataset.i18n][i]});
 for(const attr of ["aria-label","placeholder"]){
  document.querySelectorAll("[data-i18n-"+attr+"]").forEach(el=>{
   el.setAttribute(attr,PAGE_TEXT[el.getAttribute("data-i18n-"+attr)][i]);
  });
 }
 const group=ui["interface-kk"].parentElement;
 group.setAttribute("aria-label",interfaceLanguage==="kk"?"Интерфейс тілі":"Язык интерфейса");
 for(const code of ["kk","ru"])ui["interface-"+code].setAttribute("aria-pressed",String(code===interfaceLanguage));
 for(const option of ui.language.options)option.textContent=t(LANGS[option.value][0]);
}
function switchInterfaceLanguage(code){
 if(code===interfaceLanguage)return;
 const sources={...TRANSLATIONS,...SERVER_TEXT};
 const toRussian=new Map(Object.entries(sources).map(([ru,kk])=>[kk,ru]));
 const messages=["status","face-status","project-status","clip-status","edit-status"].map(key=>{
  const el=ui[key],txt=el.textContent;
  const base=interfaceLanguage==="kk"?(toRussian.get(txt)||txt):txt;
  return [el,base,el.dataset.error==="true"];
 });
 interfaceLanguage=code;try{localStorage.setItem("clipfind:interface-language",code)}catch{}
 applyInterfaceLanguage();setUploadLimit(state.uploadLimit);
 if(state.job)presentJob(state.job);
 else if(state.file){ui.filename.textContent=state.file.name;ui.media.textContent="MP4"}
 for(const [el,base,error] of messages){
  if(!base)continue;
  const translated=interfaceLanguage==="kk"?serverText(base,base):base;
  message(el,translated,error);
 }
 if(state.uploading)ui.progress.setAttribute("aria-label",t("Ход загрузки"));
 if(editTarget){
  const segment=state.job?.segments?.[editTarget.index];
  if(segment)ui["edit-time"].textContent=t("РЕПЛИКА · ")+fmt(segment.start);
 }
 renderProjects();controls();render();renderQuality();
}
for(const code of ["kk","ru"])ui["interface-"+code].addEventListener("click",()=>switchInterfaceLanguage(code));
applyInterfaceLanguage();
setUploadLimit(state.uploadLimit);
controls();
render();
