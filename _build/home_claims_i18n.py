# -*- coding: utf-8 -*-
"""2026-12-10. Fix stale / inaccurate claims found by a live + disk audit (idempotent).

JS strings (js/i18n/<lang>.js):
  * en/de/es/fr/pt had legacy lines with several keys on one line. tools.strings_for()
    only parses one key per line, so prerender skipped those keys: the served HTML kept
    English card titles on the de/es/fr/pt home pages and English nav/footer on their
    rotation pages, while the browser showed the JS value. Lines are split one key per
    line; on duplicate keys the FIRST (newer) value is kept (step1_desc said '11 tests').
  * why2_desc claimed every result has a confidence interval (only the IQ test has one).
  * step3_desc claimed 'global percentile data' (there is none).
  * typ_desc claimed a global ranking (there is none).
HTML:
  * home: 4th step 'Share It' removed (section says three steps; step 3 already covers sharing).
  * /tests/: '11 Free Tests Available' badge removed (there are 20).
  * test pages: 'Global ranking' badge removed (no global ranking exists).
  * meta: /tests/ description said 9/10 tests; privacy description said 'we store no
    results' (IQ + Mental Rotation store anonymous answer data); ro home said 'Zece';
    og/twitter descriptions copied from the meta description (home og said 'Nine');
    IQ og/twitter titles said '40 questions' (36).
Run from the site root, then prerender + refresh + checks.
"""
import io, os, re, glob
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
def rd(p): return io.open(p, encoding='utf-8').read()
def wr(p, s): io.open(p, 'w', encoding='utf-8', newline='\n').write(s)

# lang: (why2_desc, step3_desc, typ_desc, tests meta desc, privacy meta desc)
S = {
'en': ("The IQ test gives a confidence interval instead of a falsely precise number, and every test says plainly what it can and cannot tell you.",
       "Instant results with a plain explanation of what your score means. Share it with one click if you like.",
       "How fast do you type? Find out your words per minute and your accuracy.",
       "20 free tests built on published research: IQ, memory, reaction time, attention, personality, vision, hearing, anxiety and more. No sign-up, instant results.",
       "No account, and no names or emails collected. See what anonymous data the IQ and Mental Rotation tests record, and how ads and analytics use cookies."),
'af': ("Die IK-toets gee 'n vertrouensinterval eerder as 'n vals presiese getal, en elke toets sê reguit wat dit wel en nie kan vertel nie.",
       "Kitsuitslae met 'n duidelike verduideliking van wat jou telling beteken. Deel dit met een klik as jy wil.",
       "Hoe vinnig tik jy? Vind jou woorde per minuut en jou akkuraatheid uit.",
       "20 gratis toetse gebou op gepubliseerde navorsing: IK, geheue, reaksietyd, aandag, persoonlikheid, sig, gehoor, angs en meer. Geen registrasie nie, kitsuitslae.",
       "Geen rekening nie, en geen name of e-posadresse word ingesamel nie. Sien watter anonieme data die IK- en Mentale Rotasietoets aanteken, en hoe advertensies en ontleding koekies gebruik."),
'ar': ("يعطي اختبار الذكاء فاصل ثقة بدل رقم دقيق زائفًا، ويقول كل اختبار بوضوح ما يستطيع أن يخبرك به وما لا يستطيع.",
       "نتيجة فورية مع شرح واضح لمعنى درجتك. شاركها بنقرة واحدة إن أردت.",
       "ما سرعة كتابتك؟ اعرف عدد كلماتك في الدقيقة ودقتك.",
       "عشرون اختبارًا مجانيًا مبنيًا على أبحاث منشورة: الذكاء والذاكرة وزمن الاستجابة والانتباه والشخصية والبصر والسمع والقلق وغيرها. بلا تسجيل، ونتائج فورية.",
       "لا حساب، ولا نجمع أسماء أو عناوين بريد إلكتروني. اطّلع على البيانات المجهولة التي يسجّلها اختبار الذكاء واختبار التدوير الذهني، وعلى استخدام الإعلانات والتحليلات لملفات تعريف الارتباط."),
'bg': ("Тестът за интелигентност дава доверителен интервал вместо привидно точно число, а всеки тест казва ясно какво може и какво не може да ви покаже.",
       "Незабавен резултат с ясно обяснение какво означава вашият резултат. Споделете го с едно щракване, ако желаете.",
       "Колко бързо пишете? Разберете колко думи в минута пишете и колко точно.",
       "20 безплатни теста, изградени върху публикувани изследвания: интелигентност, памет, време за реакция, внимание, личност, зрение, слух, тревожност и още. Без регистрация, незабавни резултати.",
       "Без профил и без събиране на имена или имейли. Вижте какви анонимни данни записват тестът за интелигентност и тестът за мислено завъртане и как рекламите и анализите използват бисквитки."),
'cs': ("Test IQ uvádí interval spolehlivosti místo falešně přesného čísla a každý test otevřeně říká, co vám může a co nemůže říct.",
       "Okamžitý výsledek se srozumitelným vysvětlením, co vaše skóre znamená. Jedním kliknutím ho můžete sdílet.",
       "Jak rychle píšete? Zjistěte počet slov za minutu a svou přesnost.",
       "20 testů zdarma postavených na publikovaném výzkumu: IQ, paměť, reakční doba, pozornost, osobnost, zrak, sluch, úzkost a další. Bez registrace, výsledky ihned.",
       "Bez účtu, nesbíráme jména ani e-maily. Podívejte se, jaká anonymní data zaznamenávají test IQ a test mentální rotace a jak reklamy a analytika používají cookies."),
'da': ("IQ-testen giver et konfidensinterval i stedet for et falsk præcist tal, og hver test siger ligeud, hvad den kan og ikke kan fortælle dig.",
       "Øjeblikkelige resultater med en klar forklaring på, hvad din score betyder. Del den med ét klik, hvis du vil.",
       "Hvor hurtigt skriver du? Find dine ord i minuttet og din nøjagtighed.",
       "20 gratis tests bygget på publiceret forskning: IQ, hukommelse, reaktionstid, opmærksomhed, personlighed, syn, hørelse, angst og mere. Ingen tilmelding, resultater med det samme.",
       "Ingen konto, og vi indsamler ikke navne eller e-mails. Se, hvilke anonyme data IQ-testen og testen i mental rotation registrerer, og hvordan annoncer og analyse bruger cookies."),
'de': ("Der IQ-Test nennt ein Konfidenzintervall statt einer scheingenauen Zahl, und jeder Test sagt offen, was er aussagen kann und was nicht.",
       "Sofortiges Ergebnis mit einer klaren Erklärung, was dein Wert bedeutet. Teile ihn mit einem Klick, wenn du möchtest.",
       "Wie schnell tippst du? Finde deine Wörter pro Minute und deine Genauigkeit heraus.",
       "20 kostenlose Tests auf Basis publizierter Forschung: IQ, Gedächtnis, Reaktionszeit, Aufmerksamkeit, Persönlichkeit, Sehen, Hören, Angst und mehr. Ohne Anmeldung, sofort Ergebnis.",
       "Kein Konto, keine Namen oder E-Mail-Adressen. Sehen Sie, welche anonymen Daten der IQ-Test und der Test zur mentalen Rotation erfassen und wie Werbung und Analyse Cookies nutzen."),
'el': ("Το τεστ νοημοσύνης δίνει διάστημα εμπιστοσύνης αντί για έναν ψευδώς ακριβή αριθμό, και κάθε τεστ λέει καθαρά τι μπορεί και τι δεν μπορεί να σας πει.",
       "Άμεσο αποτέλεσμα με απλή εξήγηση του τι σημαίνει η βαθμολογία σας. Μοιραστείτε τη με ένα κλικ, αν θέλετε.",
       "Πόσο γρήγορα πληκτρολογείτε; Μάθετε τις λέξεις ανά λεπτό και την ακρίβειά σας.",
       "20 δωρεάν τεστ βασισμένα σε δημοσιευμένη έρευνα: νοημοσύνη, μνήμη, χρόνος αντίδρασης, προσοχή, προσωπικότητα, όραση, ακοή, άγχος και άλλα. Χωρίς εγγραφή, άμεσα αποτελέσματα.",
       "Χωρίς λογαριασμό, χωρίς συλλογή ονομάτων ή email. Δείτε ποια ανώνυμα δεδομένα καταγράφουν το τεστ νοημοσύνης και το τεστ νοερής περιστροφής και πώς οι διαφημίσεις και τα αναλυτικά στοιχεία χρησιμοποιούν cookies."),
'es': ("El test de IQ da un intervalo de confianza en lugar de un número falsamente preciso, y cada test dice con claridad lo que puede y no puede decirte.",
       "Resultados al instante con una explicación clara de lo que significa tu puntuación. Compártela con un clic si quieres.",
       "¿Qué tan rápido escribes? Descubre tus palabras por minuto y tu precisión.",
       "20 tests gratuitos basados en investigación publicada: IQ, memoria, tiempo de reacción, atención, personalidad, visión, audición, ansiedad y más. Sin registro, resultados al instante.",
       "Sin cuenta y sin recoger nombres ni correos. Mira qué datos anónimos registran el test de IQ y el de rotación mental, y cómo los anuncios y la analítica usan cookies."),
'et': ("IQ-test annab usaldusvahemiku, mitte näiliselt täpse arvu, ja iga test ütleb otse, mida see sulle öelda saab ja mida mitte.",
       "Kohene tulemus koos selge selgitusega, mida sinu skoor tähendab. Soovi korral jaga seda ühe klikiga.",
       "Kui kiiresti sa trükid? Uuri välja oma sõnad minutis ja täpsus.",
       "20 tasuta testi, mis põhinevad avaldatud uuringutel: IQ, mälu, reaktsiooniaeg, tähelepanu, isiksus, nägemine, kuulmine, ärevus ja muu. Registreerimata, kohesed tulemused.",
       "Kontot pole ja nimesid ega e-posti aadresse ei koguta. Vaata, milliseid anonüümseid andmeid IQ-test ja mentaalse pööramise test salvestavad ning kuidas reklaamid ja analüütika küpsiseid kasutavad."),
'fa': ("آزمون هوش به‌جای عددی با دقت ساختگی، بازهٔ اطمینان می‌دهد و هر آزمون روشن می‌گوید چه چیزی را می‌تواند و چه چیزی را نمی‌تواند به شما بگوید.",
       "نتیجهٔ فوری با توضیحی روشن دربارهٔ معنای امتیاز شما. اگر خواستید، آن را با یک کلیک به اشتراک بگذارید.",
       "چقدر سریع تایپ می‌کنید؟ تعداد کلمه در دقیقه و دقت خود را بدانید.",
       "۲۰ آزمون رایگان بر پایهٔ پژوهش‌های منتشرشده: هوش، حافظه، زمان واکنش، توجه، شخصیت، بینایی، شنوایی، اضطراب و بیشتر. بدون ثبت‌نام، نتیجهٔ فوری.",
       "بدون حساب کاربری و بدون جمع‌آوری نام یا ایمیل. ببینید آزمون هوش و آزمون چرخش ذهنی چه داده‌های ناشناسی ثبت می‌کنند و تبلیغات و تحلیل‌ها چگونه از کوکی استفاده می‌کنند."),
'fi': ("ÄO-testi antaa luottamusvälin eikä näennäisen tarkkaa lukua, ja jokainen testi kertoo suoraan, mitä se voi ja ei voi kertoa sinusta.",
       "Välitön tulos ja selkeä selitys siitä, mitä pistemääräsi tarkoittaa. Jaa se halutessasi yhdellä napsautuksella.",
       "Kuinka nopeasti kirjoitat? Selvitä sanasi minuutissa ja tarkkuutesi.",
       "20 ilmaista testiä julkaistun tutkimuksen pohjalta: ÄO, muisti, reaktioaika, tarkkaavaisuus, persoonallisuus, näkö, kuulo, ahdistus ja muuta. Ei rekisteröitymistä, tulokset heti.",
       "Ei tiliä, eikä nimiä tai sähköpostiosoitteita kerätä. Katso, mitä nimettömiä tietoja ÄO-testi ja mentaalisen rotaation testi tallentavat ja miten mainokset ja analytiikka käyttävät evästeitä."),
'fr': ("Le test de QI donne un intervalle de confiance plutôt qu'un chiffre faussement précis, et chaque test dit clairement ce qu'il peut et ne peut pas vous apprendre.",
       "Résultats immédiats, avec une explication claire de ce que signifie votre score. Partagez-le en un clic si vous le souhaitez.",
       "À quelle vitesse tapez-vous ? Découvrez vos mots par minute et votre précision.",
       "20 tests gratuits fondés sur des recherches publiées : QI, mémoire, temps de réaction, attention, personnalité, vue, audition, anxiété et plus. Sans inscription, résultats immédiats.",
       "Sans compte, et sans collecte de noms ni d'e-mails. Découvrez quelles données anonymes enregistrent le test de QI et le test de rotation mentale, et comment la publicité et les statistiques utilisent les cookies."),
'he': ("מבחן האינטליגנציה נותן רווח בר-סמך במקום מספר מדויק לכאורה, וכל מבחן אומר בפשטות מה הוא יכול ומה אינו יכול לומר לכם.",
       "תוצאה מיידית עם הסבר פשוט למשמעות הציון. אפשר לשתף אותו בלחיצה אחת.",
       "כמה מהר אתם מקלידים? גלו כמה מילים לדקה אתם מקלידים ובאיזה דיוק.",
       "20 מבחנים חינמיים הבנויים על מחקר שפורסם: אינטליגנציה, זיכרון, זמן תגובה, קשב, אישיות, ראייה, שמיעה, חרדה ועוד. בלי הרשמה, תוצאות מיידיות.",
       "בלי חשבון, ואיננו אוספים שמות או כתובות דוא״ל. ראו אילו נתונים אנונימיים רושמים מבחן האינטליגנציה ומבחן הסיבוב המנטלי, וכיצד פרסומות וניתוח נתונים משתמשים בעוגיות."),
'hi': ("बुद्धि परीक्षण झूठी सटीकता वाले अंक के बजाय विश्वास अंतराल देता है, और हर परीक्षण साफ़ बताता है कि वह आपके बारे में क्या बता सकता है और क्या नहीं।",
       "तुरंत परिणाम, साथ में आसान व्याख्या कि आपके स्कोर का क्या अर्थ है। चाहें तो एक क्लिक में साझा करें।",
       "आप कितनी तेज़ी से टाइप करते हैं? अपने प्रति मिनट शब्द और सटीकता जानिए।",
       "प्रकाशित शोध पर बने 20 मुफ़्त परीक्षण: बुद्धि, स्मृति, प्रतिक्रिया समय, ध्यान, व्यक्तित्व, दृष्टि, श्रवण, चिंता और बहुत कुछ। कोई पंजीकरण नहीं, तुरंत परिणाम।",
       "कोई खाता नहीं, और नाम या ईमेल एकत्र नहीं किए जाते। देखें कि बुद्धि परीक्षण और मानसिक घूर्णन परीक्षण कौन-सा गुमनाम डेटा दर्ज करते हैं, और विज्ञापन व विश्लेषण कुकीज़ का उपयोग कैसे करते हैं।"),
'hr': ("Test inteligencije daje interval pouzdanosti umjesto lažno preciznog broja, a svaki test otvoreno kaže što vam može, a što ne može reći.",
       "Trenutačni rezultat s jasnim objašnjenjem što vaš rezultat znači. Podijelite ga jednim klikom ako želite.",
       "Koliko brzo tipkate? Saznajte broj riječi u minuti i svoju točnost.",
       "20 besplatnih testova građenih na objavljenim istraživanjima: inteligencija, pamćenje, vrijeme reakcije, pažnja, osobnost, vid, sluh, anksioznost i više. Bez registracije, odmah rezultati.",
       "Bez računa, ne prikupljamo imena ni e-adrese. Pogledajte koje anonimne podatke bilježe test inteligencije i test mentalne rotacije te kako oglasi i analitika koriste kolačiće."),
'hu': ("Az IQ-teszt konfidenciaintervallumot ad álpontos szám helyett, és minden teszt kimondja, mit tud és mit nem tud megmutatni Önnek.",
       "Azonnali eredmény, érthető magyarázattal arról, mit jelent a pontszáma. Ha szeretné, egy kattintással megoszthatja.",
       "Milyen gyorsan gépel? Tudja meg, hány szót ír percenként, és milyen pontosan.",
       "20 ingyenes teszt publikált kutatás alapján: IQ, memória, reakcióidő, figyelem, személyiség, látás, hallás, szorongás és más. Regisztráció nélkül, azonnali eredménnyel.",
       "Nincs fiók, és nem gyűjtünk neveket vagy e-mail-címeket. Nézze meg, milyen névtelen adatokat rögzít az IQ-teszt és a mentális forgatás tesztje, és hogyan használnak sütiket a hirdetések és az elemzés."),
'id': ("Tes IQ memberikan selang kepercayaan, bukan angka yang seolah-olah presisi, dan setiap tes menyatakan terus terang apa yang bisa dan tidak bisa ia katakan tentang Anda.",
       "Hasil instan dengan penjelasan jelas tentang arti skor Anda. Bagikan dengan satu klik jika mau.",
       "Seberapa cepat Anda mengetik? Ketahui kata per menit dan akurasi Anda.",
       "20 tes gratis yang dibangun dari riset yang dipublikasikan: IQ, memori, waktu reaksi, perhatian, kepribadian, penglihatan, pendengaran, kecemasan, dan lainnya. Tanpa daftar, hasil instan.",
       "Tanpa akun, dan tidak ada nama atau email yang dikumpulkan. Lihat data anonim apa yang dicatat tes IQ dan tes rotasi mental, serta bagaimana iklan dan analitik menggunakan cookie."),
'it': ("Il test del QI fornisce un intervallo di confidenza invece di un numero falsamente preciso, e ogni test dice chiaramente cosa può e cosa non può dirti.",
       "Risultati immediati con una spiegazione chiara di cosa significa il tuo punteggio. Condividilo con un clic, se vuoi.",
       "Quanto velocemente scrivi? Scopri le tue parole al minuto e la tua precisione.",
       "20 test gratuiti costruiti su ricerca pubblicata: QI, memoria, tempo di reazione, attenzione, personalità, vista, udito, ansia e altro. Senza registrazione, risultati immediati.",
       "Nessun account, nessun nome o email raccolti. Scopri quali dati anonimi registrano il test del QI e quello di rotazione mentale, e come pubblicità e statistiche usano i cookie."),
'ja': ("知能検査は見かけだけ正確な数値ではなく信頼区間を示します。どの検査も、分かること・分からないことをはっきり説明します。",
       "結果はすぐに表示され、スコアの意味が分かりやすく説明されます。希望すればワンクリックで共有できます。",
       "あなたのタイピングはどれくらい速い？1分あたりの単語数と正確さを確かめましょう。",
       "公表された研究に基づく20種類の無料テスト。知能、記憶、反応時間、注意力、性格、視覚、聴覚、不安など。登録不要、結果はすぐに表示。",
       "アカウント不要で、氏名やメールアドレスは収集しません。知能検査とメンタルローテーション検査が記録する匿名データ、広告と解析によるCookieの利用について説明します。"),
'ko': ("지능 검사는 그럴듯하게 정밀한 숫자 대신 신뢰구간을 제시하며, 모든 검사는 무엇을 알려 줄 수 있고 무엇은 알려 줄 수 없는지 분명히 밝힙니다.",
       "결과가 바로 나오며 점수의 의미를 쉽게 설명해 드립니다. 원하면 한 번의 클릭으로 공유할 수 있습니다.",
       "타자 속도는 얼마나 빠를까요? 분당 단어 수와 정확도를 확인해 보세요.",
       "공개된 연구를 바탕으로 만든 20가지 무료 검사: 지능, 기억력, 반응 시간, 주의력, 성격, 시력, 청력, 불안 등. 가입 없이 바로 결과 확인.",
       "계정이 없고 이름이나 이메일을 수집하지 않습니다. 지능 검사와 심적 회전 검사가 기록하는 익명 데이터와 광고 및 분석의 쿠키 사용 방식을 확인하세요."),
'lt': ("Intelekto testas pateikia pasikliautinąjį intervalą, o ne apgaulingai tikslų skaičių, ir kiekvienas testas aiškiai pasako, ką jis gali ir ko negali jums parodyti.",
       "Rezultatas iš karto, su aiškiu paaiškinimu, ką reiškia jūsų balas. Jei norite, pasidalykite juo vienu spustelėjimu.",
       "Kaip greitai rašote? Sužinokite, kiek žodžių per minutę parašote ir kokiu tikslumu.",
       "20 nemokamų testų, sukurtų pagal paskelbtus tyrimus: intelektas, atmintis, reakcijos laikas, dėmesys, asmenybė, regėjimas, klausa, nerimas ir kt. Be registracijos, rezultatai iš karto.",
       "Jokios paskyros, nerenkame vardų ar el. pašto adresų. Sužinokite, kokius anoniminius duomenis įrašo intelekto ir mintinio sukimo testai ir kaip reklamos bei analitika naudoja slapukus."),
'lv': ("Intelekta tests sniedz ticamības intervālu, nevis maldinoši precīzu skaitli, un katrs tests skaidri pasaka, ko tas var un ko nevar jums parādīt.",
       "Tūlītējs rezultāts ar skaidru paskaidrojumu, ko nozīmē jūsu rezultāts. Ja vēlaties, dalieties ar to vienā klikšķī.",
       "Cik ātri jūs rakstāt? Uzziniet savus vārdus minūtē un precizitāti.",
       "20 bezmaksas testi, balstīti publicētos pētījumos: intelekts, atmiņa, reakcijas laiks, uzmanība, personība, redze, dzirde, trauksme un citi. Bez reģistrācijas, tūlītēji rezultāti.",
       "Bez konta, un mēs nevācam vārdus vai e-pasta adreses. Uzziniet, kādus anonīmus datus ieraksta intelekta tests un mentālās rotācijas tests un kā reklāmas un analītika izmanto sīkdatnes."),
'mk': ("Тестот за интелигенција дава интервал на доверба наместо лажно прецизен број, а секој тест јасно кажува што може, а што не може да ви каже.",
       "Резултат веднаш, со јасно објаснување што значи вашиот резултат. Ако сакате, споделете го со еден клик.",
       "Колку брзо пишувате? Дознајте колку зборови во минута пишувате и колку точно.",
       "20 бесплатни тестови изградени врз објавени истражувања: интелигенција, меморија, време на реакција, внимание, личност, вид, слух, анксиозност и повеќе. Без регистрација, резултати веднаш.",
       "Без профил и без собирање имиња или е-пошта. Видете какви анонимни податоци бележат тестот за интелигенција и тестот за ментална ротација и како рекламите и аналитиката користат колачиња."),
'ms': ("Ujian IQ memberi selang keyakinan, bukan angka yang kelihatan tepat, dan setiap ujian menyatakan terus terang apa yang boleh dan tidak boleh ia beritahu anda.",
       "Keputusan segera dengan penjelasan jelas tentang maksud skor anda. Kongsi dengan satu klik jika mahu.",
       "Berapa pantas anda menaip? Ketahui perkataan seminit dan ketepatan anda.",
       "20 ujian percuma dibina daripada penyelidikan diterbitkan: IQ, ingatan, masa tindak balas, perhatian, personaliti, penglihatan, pendengaran, kebimbangan dan banyak lagi. Tanpa daftar, keputusan segera.",
       "Tiada akaun, dan tiada nama atau e-mel dikumpul. Lihat data tanpa nama yang direkodkan oleh ujian IQ dan ujian putaran mental, serta cara iklan dan analitik menggunakan kuki."),
'nl': ("De IQ-test geeft een betrouwbaarheidsinterval in plaats van een schijnnauwkeurig getal, en elke test zegt ronduit wat hij je wel en niet kan vertellen.",
       "Direct resultaat met een duidelijke uitleg van wat je score betekent. Deel hem met één klik als je wilt.",
       "Hoe snel typ jij? Ontdek je woorden per minuut en je nauwkeurigheid.",
       "20 gratis tests gebouwd op gepubliceerd onderzoek: IQ, geheugen, reactietijd, aandacht, persoonlijkheid, zicht, gehoor, angst en meer. Geen aanmelding, direct resultaat.",
       "Geen account, en we verzamelen geen namen of e-mailadressen. Bekijk welke anonieme gegevens de IQ-test en de mentale-rotatietest vastleggen, en hoe advertenties en analyse cookies gebruiken."),
'no': ("IQ-testen gir et konfidensintervall i stedet for et falskt presist tall, og hver test sier rett ut hva den kan og ikke kan fortelle deg.",
       "Umiddelbart resultat med en tydelig forklaring av hva poengsummen betyr. Del den med ett klikk hvis du vil.",
       "Hvor fort skriver du? Finn ut hvor mange ord i minuttet du skriver, og hvor nøyaktig.",
       "20 gratis tester bygget på publisert forskning: IQ, hukommelse, reaksjonstid, oppmerksomhet, personlighet, syn, hørsel, angst og mer. Ingen registrering, resultat med en gang.",
       "Ingen konto, og vi samler ikke inn navn eller e-postadresser. Se hvilke anonyme data IQ-testen og testen i mental rotasjon registrerer, og hvordan annonser og analyse bruker informasjonskapsler."),
'pl': ("Test inteligencji podaje przedział ufności zamiast pozornie precyzyjnej liczby, a każdy test wprost mówi, co może, a czego nie może Ci powiedzieć.",
       "Wynik od razu, z jasnym wyjaśnieniem, co oznacza Twój wynik. Jeśli chcesz, udostępnij go jednym kliknięciem.",
       "Jak szybko piszesz? Sprawdź liczbę słów na minutę i swoją dokładność.",
       "20 darmowych testów opartych na opublikowanych badaniach: IQ, pamięć, czas reakcji, uwaga, osobowość, wzrok, słuch, lęk i więcej. Bez rejestracji, wynik od razu.",
       "Bez konta, nie zbieramy imion ani adresów e-mail. Zobacz, jakie anonimowe dane zapisują test inteligencji i test rotacji mentalnej oraz jak reklamy i analityka używają plików cookie."),
'pt': ("O teste de QI dá um intervalo de confiança em vez de um número falsamente preciso, e cada teste diz com clareza o que pode e não pode revelar sobre si.",
       "Resultados imediatos, com uma explicação clara do que significa a sua pontuação. Partilhe-a com um clique, se quiser.",
       "Quão rápido escreve? Descubra as suas palavras por minuto e a sua precisão.",
       "20 testes gratuitos construídos sobre investigação publicada: QI, memória, tempo de reação, atenção, personalidade, visão, audição, ansiedade e mais. Sem registo, resultados imediatos.",
       "Sem conta, e sem recolha de nomes ou e-mails. Veja que dados anónimos registam o teste de QI e o de rotação mental, e como a publicidade e a análise usam cookies."),
'ro': ("Testul de inteligență oferă un interval de încredere în loc de un număr fals precis, iar fiecare test spune limpede ce poate și ce nu poate arăta despre tine.",
       "Rezultate imediate, cu o explicație clară a ce înseamnă scorul tău. Dacă vrei, îl poți distribui cu un clic.",
       "Cât de repede tastezi? Află câte cuvinte pe minut scrii și cât de precis.",
       "20 de teste gratuite construite pe cercetare publicată: inteligență, memorie, timp de reacție, atenție, personalitate, vedere, auz, anxietate și altele. Fără cont, rezultate imediate.",
       "Fără cont, nu colectăm nume sau adrese de email. Vezi ce date anonime înregistrează testul de inteligență și cel de rotație mentală și cum folosesc reclamele și analiza cookie-urile."),
'ru': ("Тест интеллекта даёт доверительный интервал, а не мнимо точное число, и каждый тест прямо говорит, что он может и чего не может о вас сказать.",
       "Мгновенный результат с понятным объяснением, что означает ваш балл. При желании поделитесь им одним щелчком.",
       "Как быстро вы печатаете? Узнайте свою скорость в словах в минуту и точность.",
       "20 бесплатных тестов на основе опубликованных исследований: интеллект, память, время реакции, внимание, личность, зрение, слух, тревожность и другое. Без регистрации, мгновенный результат.",
       "Без учётной записи, мы не собираем имена и адреса почты. Узнайте, какие анонимные данные записывают тест интеллекта и тест мысленного вращения и как реклама и аналитика используют cookie."),
'sk': ("Test IQ uvádza interval spoľahlivosti namiesto falošne presného čísla a každý test otvorene hovorí, čo vám môže a čo nemôže povedať.",
       "Okamžitý výsledok so zrozumiteľným vysvetlením, čo vaše skóre znamená. Ak chcete, zdieľajte ho jedným kliknutím.",
       "Ako rýchlo píšete? Zistite počet slov za minútu a svoju presnosť.",
       "20 bezplatných testov postavených na publikovanom výskume: IQ, pamäť, reakčný čas, pozornosť, osobnosť, zrak, sluch, úzkosť a ďalšie. Bez registrácie, výsledky ihneď.",
       "Bez účtu, nezbierame mená ani e-maily. Pozrite sa, aké anonymné údaje zaznamenávajú test IQ a test mentálnej rotácie a ako reklamy a analytika používajú cookies."),
'sl': ("Test inteligentnosti poda interval zaupanja namesto lažno natančne številke, vsak test pa odkrito pove, kaj vam lahko pove in česa ne.",
       "Takojšen rezultat z jasno razlago, kaj pomeni vaš rezultat. Če želite, ga delite z enim klikom.",
       "Kako hitro tipkate? Ugotovite, koliko besed na minuto natipkate in kako natančno.",
       "20 brezplačnih testov, zgrajenih na objavljenih raziskavah: inteligentnost, spomin, reakcijski čas, pozornost, osebnost, vid, sluh, anksioznost in več. Brez registracije, takojšnji rezultati.",
       "Brez računa, ne zbiramo imen ali e-naslovov. Oglejte si, katere anonimne podatke beležita test inteligentnosti in test mentalne rotacije ter kako oglasi in analitika uporabljajo piškotke."),
'sq': ("Testi i inteligjencës jep një interval besimi në vend të një numri me saktësi të rreme, dhe çdo test thotë hapur çfarë mund dhe çfarë nuk mund t'ju tregojë.",
       "Rezultat i menjëhershëm me një shpjegim të qartë se çfarë do të thotë pikët tuaja. Nëse doni, ndajeni me një klikim.",
       "Sa shpejt shkruani? Zbuloni fjalët në minutë dhe saktësinë tuaj.",
       "20 teste falas të ndërtuara mbi kërkime të botuara: inteligjencë, kujtesë, kohë reagimi, vëmendje, personalitet, shikim, dëgjim, ankth dhe të tjera. Pa regjistrim, rezultate të menjëhershme.",
       "Pa llogari, nuk mbledhim emra ose email. Shihni çfarë të dhënash anonime regjistrojnë testi i inteligjencës dhe ai i rrotullimit mendor, dhe si përdorin cookies reklamat dhe analitika."),
'sr': ("Тест интелигенције даје интервал поверења уместо лажно прецизног броја, а сваки тест отворено каже шта вам може, а шта не може рећи.",
       "Тренутни резултат са јасним објашњењем шта ваш резултат значи. Ако желите, поделите га једним кликом.",
       "Колико брзо куцате? Сазнајте број речи у минути и своју тачност.",
       "20 бесплатних тестова грађених на објављеним истраживањима: интелигенција, памћење, време реакције, пажња, личност, вид, слух, анксиозност и више. Без регистрације, резултати одмах.",
       "Без налога, не прикупљамо имена ни имејл адресе. Погледајте које анонимне податке бележе тест интелигенције и тест менталне ротације и како огласи и аналитика користе колачиће."),
'sv': ("IQ-testet ger ett konfidensintervall i stället för en falskt exakt siffra, och varje test säger rakt ut vad det kan och inte kan berätta för dig.",
       "Direkt resultat med en tydlig förklaring av vad din poäng betyder. Dela den med ett klick om du vill.",
       "Hur snabbt skriver du? Ta reda på dina ord per minut och din noggrannhet.",
       "20 gratis test byggda på publicerad forskning: IQ, minne, reaktionstid, uppmärksamhet, personlighet, syn, hörsel, ångest och mer. Ingen registrering, resultat direkt.",
       "Inget konto, och vi samlar inte in namn eller e-postadresser. Se vilka anonyma data IQ-testet och testet i mental rotation registrerar och hur annonser och analys använder kakor."),
'sw': ("Kipimo cha akili kinatoa kipindi cha uhakika badala ya namba yenye usahihi wa uongo, na kila kipimo kinasema wazi kinachoweza na kisichoweza kukueleza.",
       "Matokeo papo hapo pamoja na maelezo rahisi ya maana ya alama yako. Ukipenda, ishiriki kwa kubofya mara moja.",
       "Unaandika kwa kasi gani? Jua maneno yako kwa dakika na usahihi wako.",
       "Majaribio 20 bila malipo yaliyojengwa juu ya utafiti uliochapishwa: akili, kumbukumbu, muda wa mwitikio, umakini, utu, uoni, usikivu, wasiwasi na mengine. Bila kujisajili, matokeo papo hapo.",
       "Hakuna akaunti, na hatukusanyi majina wala barua pepe. Ona data isiyo na utambulisho ambayo kipimo cha akili na kipimo cha mzunguko wa kiakili hurekodi, na jinsi matangazo na takwimu hutumia vidakuzi."),
'th': ("แบบทดสอบเชาวน์ปัญญาให้ช่วงความเชื่อมั่นแทนตัวเลขที่ดูแม่นยำเกินจริง และทุกแบบทดสอบบอกตรง ๆ ว่าบอกอะไรเกี่ยวกับคุณได้และบอกอะไรไม่ได้",
       "ได้ผลทันทีพร้อมคำอธิบายที่เข้าใจง่ายว่าคะแนนของคุณหมายถึงอะไร แชร์ได้ในคลิกเดียวหากต้องการ",
       "คุณพิมพ์เร็วแค่ไหน? ดูจำนวนคำต่อนาทีและความแม่นยำของคุณ",
       "แบบทดสอบฟรี 20 ชุดที่สร้างจากงานวิจัยที่ตีพิมพ์: เชาวน์ปัญญา ความจำ เวลาตอบสนอง สมาธิ บุคลิกภาพ การมองเห็น การได้ยิน ความวิตกกังวล และอื่น ๆ ไม่ต้องสมัคร รู้ผลทันที",
       "ไม่ต้องมีบัญชี และเราไม่เก็บชื่อหรืออีเมล ดูว่าแบบทดสอบเชาวน์ปัญญาและแบบทดสอบการหมุนภาพในใจบันทึกข้อมูลนิรนามอะไรบ้าง และโฆษณากับการวิเคราะห์ใช้คุกกี้อย่างไร"),
'tl': ("Nagbibigay ang pagsusulit sa katalinuhan ng confidence interval sa halip na numerong mukhang eksakto, at malinaw na sinasabi ng bawat pagsusulit kung ano ang kaya at hindi nito masasabi sa iyo.",
       "Agad na resulta na may malinaw na paliwanag kung ano ang ibig sabihin ng iskor mo. Ibahagi ito sa isang click kung gusto mo.",
       "Gaano ka kabilis mag-type? Alamin ang iyong salita bawat minuto at katumpakan.",
       "20 libreng pagsusulit na nakabatay sa nailathalang pananaliksik: IQ, memorya, oras ng pagtugon, atensyon, personalidad, paningin, pandinig, pagkabalisa at iba pa. Walang sign-up, agad ang resulta.",
       "Walang account, at hindi kami nangongolekta ng pangalan o email. Tingnan kung anong anonimong datos ang itinatala ng pagsusulit sa katalinuhan at ng mental rotation, at kung paano gumagamit ng cookies ang mga ad at analytics."),
'tr': ("Zeka testi sahte bir kesinlik taşıyan tek sayı yerine güven aralığı verir; her test size neyi söyleyip neyi söyleyemeyeceğini açıkça belirtir.",
       "Anında sonuç ve puanınızın ne anlama geldiğine dair açık bir açıklama. İsterseniz tek tıkla paylaşın.",
       "Ne kadar hızlı yazıyorsunuz? Dakikadaki kelime sayınızı ve doğruluğunuzu öğrenin.",
       "Yayımlanmış araştırmalara dayanan 20 ücretsiz test: zeka, hafıza, tepki süresi, dikkat, kişilik, görme, işitme, kaygı ve daha fazlası. Kayıt yok, anında sonuç.",
       "Hesap yok, ad veya e-posta toplamıyoruz. Zeka testi ile zihinsel döndürme testinin hangi anonim verileri kaydettiğini ve reklamlarla analizin çerezleri nasıl kullandığını görün."),
'uk': ("Тест інтелекту дає довірчий інтервал замість удавано точного числа, і кожен тест прямо каже, що він може, а чого не може вам сказати.",
       "Миттєвий результат із зрозумілим поясненням, що означає ваш бал. За бажання поділіться ним одним клацанням.",
       "Як швидко ви друкуєте? Дізнайтеся кількість слів за хвилину і свою точність.",
       "20 безкоштовних тестів на основі опублікованих досліджень: інтелект, пам'ять, час реакції, увага, особистість, зір, слух, тривожність та інше. Без реєстрації, миттєвий результат.",
       "Без облікового запису, ми не збираємо імена чи адреси пошти. Дізнайтеся, які анонімні дані записують тест інтелекту й тест на уявне обертання та як реклама й аналітика використовують cookie."),
'vi': ("Bài kiểm tra trí tuệ đưa ra khoảng tin cậy thay vì một con số chính xác giả tạo, và mỗi bài kiểm tra đều nói rõ điều nó có thể và không thể cho bạn biết.",
       "Kết quả ngay lập tức kèm lời giải thích dễ hiểu về ý nghĩa điểm số của bạn. Chia sẻ bằng một cú nhấp nếu bạn muốn.",
       "Bạn gõ phím nhanh đến đâu? Tìm hiểu số từ mỗi phút và độ chính xác của bạn.",
       "20 bài kiểm tra miễn phí dựa trên nghiên cứu đã công bố: trí tuệ, trí nhớ, thời gian phản xạ, chú ý, tính cách, thị lực, thính lực, lo âu và hơn nữa. Không cần đăng ký, có kết quả ngay.",
       "Không cần tài khoản, chúng tôi không thu thập tên hay email. Xem dữ liệu ẩn danh nào được bài kiểm tra trí tuệ và bài kiểm tra xoay hình trong đầu ghi lại, và quảng cáo cùng công cụ phân tích dùng cookie như thế nào."),
'zh': ("智力测验给出置信区间，而不是一个看似精确的数字；每项测验都会直说它能告诉你什么、不能告诉你什么。",
       "结果即时显示，并用通俗的话解释分数的含义。愿意的话，一键即可分享。",
       "你打字有多快？测出你每分钟的字数和准确率。",
       "20项基于公开研究的免费测验：智力、记忆、反应时间、注意力、性格、视力、听力、焦虑等。无需注册，即时出结果。",
       "无需账号，我们不收集姓名或邮箱。了解智力测验和心理旋转测验会记录哪些匿名数据，以及广告和统计分析如何使用 Cookie。"),
}
KEYS = ('why2_desc', 'step3_desc', 'typ_desc')
PAIR = re.compile(r'([A-Za-z_][A-Za-z0-9_]*)\s*:\s*("(?:[^"\\]|\\.)*")\s*,?\s*')

def js_split_and_set(lang):
    f = 'js/i18n/%s.js' % lang; s = rd(f); out = []; seen = set(); ch = 0
    for line in s.split('\n'):
        ind = re.match(r'\s*', line).group(0); body = line.strip()
        pairs = []; pos = 0
        while pos < len(body):
            m = PAIR.match(body, pos)
            if not m: pairs = None; break
            pairs.append((m.group(1), m.group(2))); pos = m.end()
        if pairs and pos == len(body) and (len(pairs) > 1 or pairs[0][0] in KEYS + ('step1_desc',)):
            for k, v in pairs:
                if k == 'step1_desc' and k in seen: ch += 1; continue   # duplicate: keep first (newer) value
                seen.add(k)
                if k in KEYS:
                    nv = '"%s"' % S[lang][KEYS.index(k)].replace('\\', '\\\\').replace('"', '\\"')
                    if nv != v: v = nv; ch += 1
                out.append('%s%s:%s,' % (ind, k, v))
            if len(pairs) > 1: ch += 1
        else:
            out.append(line)
    ns = '\n'.join(out)
    # last pair before the closing brace may not have had a trailing comma: harmless in JS
    if ns != s: wr(f, ns)
    return ch

def meta_set(h, attr, val):
    return re.sub(r'(<meta %s content=")[^"]*(">)' % re.escape(attr), lambda m: m.group(1) + val + m.group(2), h, count=1)

def get(h, attr):
    m = re.search(r'<meta %s content="([^"]*)">' % re.escape(attr), h); return m.group(1) if m else None

def page(lang, p):
    return os.path.join(p, 'index.html') if lang == 'en' else os.path.join(lang, p, 'index.html')

def html_fix(lang):
    n = 0
    # home
    f = 'index.html' if lang == 'en' else os.path.join(lang, 'index.html'); h = rd(f); o = h
    h = re.sub(r'\s*<div class="step observe"><div class="step-num">4</div><h4[^>]*>[^<]*</h4><p[^>]*>[^<]*</p></div>', '', h, count=1)
    if lang == 'ro': h = h.replace('content="Zece teste gratuite', 'content="20 de teste gratuite')
    if h != o: wr(f, h); n += 1
    # tests index
    f = page(lang, 'tests'); h = rd(f); o = h
    h = re.sub(r'\s*<div class="hero-badge"[^>]*><span class="dot"></span><span data-i18n="tests_badge">[^<]*</span></div>', '', h, count=1)
    d = S[lang][3]; h = meta_set(h, 'name="description"', d)
    if h != o: wr(f, h); n += 1
    # privacy
    f = page(lang, 'privacy'); h = rd(f); o = h
    h = meta_set(h, 'name="description"', S[lang][4])
    if h != o: wr(f, h); n += 1
    # global-ranking badge on test pages
    for f in glob.glob(page(lang, 'tests/*')):
        h = rd(f); o = h
        h = re.sub(r'\s*<span class="badge badge-primary">&#127758; <span data-i18n="badge_global">[^<]*</span></span>', '', h)
        if h != o: wr(f, h); n += 1
    return n

def sync_social():
    """og/twitter description := meta description on every sitemap page; IQ og/twitter title := <title>."""
    urls = re.findall(r'<loc>https://[^/]+(/[^<]*)</loc>', rd('sitemap.xml')); n = 0
    for u in urls:
        p = u.strip('/'); f = os.path.join(p, 'index.html') if p else 'index.html'
        h = rd(f); o = h; d = get(h, 'name="description"')
        if d is not None:
            for a in ('property="og:description"', 'name="twitter:description"'): h = meta_set(h, a, d)
        if re.search(r'(^|/)tests/iq$', p):
            t = re.search(r'<title>([^<]*)</title>', h).group(1)
            for a in ('property="og:title"', 'name="twitter:title"'): h = meta_set(h, a, t)
        if h != o: wr(f, h); n += 1
    return n

if __name__ == '__main__':
    langs = sorted(S); assert len(langs) == 43, len(langs)
    for k, v in S.items():
        for x in v[3:]: assert '"' not in x and '<' not in x, k
    js = sum(js_split_and_set(l) for l in langs)
    ht = sum(html_fix(l) for l in langs)
    so = sync_social()
    print('js changes %d, html files %d, social-meta files %d' % (js, ht, so))
