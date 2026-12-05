# -*- coding: utf-8 -*-
"""2026-12-05. Fixes three live inaccuracies on the 42 translated info pages (idempotent):
1. About: add the site owner's name (English About already has it).
2. About: the 'results are computed on your device' sentence was false for the IQ and
   Mental Rotation tests (they POST anonymous answer data to /api/response). Replaced.
3. Privacy: the 'what we collect' sentence named the Pattern test, which sends nothing
   (only js/tests/iq.js and js/tests/rotation.js call fetch). Pattern removed.
Run from the site root:  python3 _build/about_owner_i18n.py
"""
import io, os, re
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
NAME = '<strong>Eduard-Dragos Condria</strong>'
MARK = 'data-owner="1"'

# (owner paragraph, approach paragraph). [C]..[/C] = contact link, [P]..[/P] = privacy link, {N} = name
T = {
'af': ("CoreSkillAI word gebou en onderhou deur {N}, 'n onafhanklike webontwikkelaar in Roemenië. As jy 'n fout vind, skryf vir my via die [C]kontakbladsy[/C].",
       "Jy het geen rekening nodig nie, en niks wat jy invoer, word verkoop of gedeel nie. Die meeste toetse word slegs in jou blaaier bereken; die IK-toets en die Mentale Rotasietoets stuur anonieme antwoorddata (geen naam, e-pos of IP-adres nie) om die raaisels te kalibreer, soos in die [P]privaatheidsbeleid[/P] verduidelik. Hierdie instrumente is vir opvoeding en selfverkenning; hulle is nie kliniese instrumente nie, en geen aanlyn toets vervang 'n professionele sielkundige of mediese evaluering nie."),
'ar': ("يُنشئ CoreSkillAI ويديره {N}، وهو مطوّر ويب مستقل مقيم في رومانيا. إذا وجدت خطأً فراسلني عبر [C]صفحة الاتصال[/C].",
       "لا تحتاج إلى حساب، ولا يُباع أو يُشارَك أي شيء تُدخله. تُحسب معظم الاختبارات في متصفحك فقط؛ أما اختبار الذكاء واختبار التدوير الذهني فيرسلان بيانات إجابات مجهولة الهوية (بلا اسم أو بريد إلكتروني أو عنوان IP) لمعايرة الألغاز، كما توضّح [P]سياسة الخصوصية[/P]. هذه الأدوات للتعلّم واستكشاف الذات، وليست أدوات سريرية، ولا يغني أي اختبار عبر الإنترنت عن تقييم نفسي أو طبي متخصص."),
'bg': ("CoreSkillAI се създава и поддържа от {N}, независим уеб разработчик в Румъния. Ако откриете грешка, пишете ми чрез [C]страницата за контакт[/C].",
       "Не е нужен профил и нищо от въведеното не се продава и не се споделя. Повечето тестове се изчисляват само във вашия браузър; тестът за интелигентност и тестът за мислено завъртане изпращат анонимни данни за отговорите (без име, имейл или IP адрес), за да се калибрират задачите, както е обяснено в [P]политиката за поверителност[/P]. Тези инструменти са за обучение и опознаване на себе си; те не са клинични инструменти и никой онлайн тест не замества професионална психологическа или медицинска оценка."),
'cs': ("CoreSkillAI vytváří a spravuje {N}, nezávislý webový vývojář z Rumunska. Pokud najdete chybu, napište mi přes [C]kontaktní stránku[/C].",
       "Nepotřebujete účet a nic, co zadáte, se neprodává ani nesdílí. Většina testů se vyhodnocuje jen ve vašem prohlížeči; test IQ a test mentální rotace odesílají anonymní data o odpovědích (bez jména, e-mailu či IP adresy) ke kalibraci úloh, jak vysvětlují [P]zásady ochrany soukromí[/P]. Tyto nástroje slouží ke vzdělávání a poznávání sebe sama; nejsou to klinické nástroje a žádný online test nenahradí odborné psychologické nebo lékařské vyšetření."),
'da': ("CoreSkillAI er bygget og vedligeholdes af {N}, en uafhængig webudvikler i Rumænien. Hvis du finder en fejl, så skriv til mig via [C]kontaktsiden[/C].",
       "Du behøver ingen konto, og intet, du indtaster, bliver solgt eller delt. De fleste tests beregnes kun i din browser; IQ-testen og testen i mental rotation sender anonyme svardata (intet navn, ingen e-mail eller IP-adresse) for at kalibrere opgaverne, som forklaret i [P]privatlivspolitikken[/P]. Disse værktøjer er til læring og selvindsigt; de er ikke kliniske instrumenter, og ingen onlinetest erstatter en professionel psykologisk eller medicinsk vurdering."),
'de': ("CoreSkillAI wird von {N} entwickelt und betreut, einem unabhängigen Webentwickler aus Rumänien. Wenn Sie einen Fehler finden, schreiben Sie mir über die [C]Kontaktseite[/C].",
       "Sie brauchen kein Konto, und nichts, was Sie eingeben, wird verkauft oder weitergegeben. Die meisten Tests werden nur in Ihrem Browser ausgewertet; der IQ-Test und der Test zur mentalen Rotation senden anonyme Antwortdaten (ohne Name, E-Mail oder IP-Adresse), um die Aufgaben zu kalibrieren, wie in der [P]Datenschutzerklärung[/P] beschrieben. Diese Werkzeuge dienen der Bildung und Selbsterkundung; sie sind keine klinischen Instrumente, und kein Online-Test ersetzt eine fachliche psychologische oder ärztliche Untersuchung."),
'el': ("Το CoreSkillAI δημιουργείται και συντηρείται από τον {N}, ανεξάρτητο προγραμματιστή ιστού στη Ρουμανία. Αν βρείτε κάποιο λάθος, γράψτε μου μέσω της [C]σελίδας επικοινωνίας[/C].",
       "Δεν χρειάζεστε λογαριασμό και τίποτα από όσα εισάγετε δεν πωλείται ούτε κοινοποιείται. Τα περισσότερα τεστ υπολογίζονται μόνο στον περιηγητή σας· το τεστ νοημοσύνης και το τεστ νοερής περιστροφής στέλνουν ανώνυμα δεδομένα απαντήσεων (χωρίς όνομα, email ή διεύθυνση IP) για τη βαθμονόμηση των γρίφων, όπως εξηγεί η [P]πολιτική απορρήτου[/P]. Αυτά τα εργαλεία προορίζονται για εκπαίδευση και αυτογνωσία· δεν είναι κλινικά εργαλεία και κανένα διαδικτυακό τεστ δεν αντικαθιστά μια επαγγελματική ψυχολογική ή ιατρική αξιολόγηση."),
'es': ("CoreSkillAI lo crea y mantiene {N}, un desarrollador web independiente con sede en Rumanía. Si encuentras un error, escríbeme desde la [C]página de contacto[/C].",
       "No necesitas cuenta y nada de lo que introduces se vende ni se comparte. La mayoría de los tests se calculan solo en tu navegador; el test de IQ y el de rotación mental envían datos anónimos de respuestas (sin nombre, correo ni dirección IP) para calibrar los ejercicios, como explica la [P]política de privacidad[/P]. Estas herramientas sirven para aprender y conocerse; no son instrumentos clínicos y ningún test en línea sustituye una evaluación psicológica o médica profesional."),
'et': ("CoreSkillAI-d loob ja haldab {N}, sõltumatu veebiarendaja Rumeeniast. Kui leiad vea, kirjuta mulle [C]kontaktilehe[/C] kaudu.",
       "Kontot pole vaja ja midagi, mida sisestad, ei müüda ega jagata. Enamik teste arvutatakse ainult sinu brauseris; IQ-test ja mentaalse pööramise test saadavad anonüümseid vastuseandmeid (ilma nime, e-posti ja IP-aadressita), et ülesandeid kalibreerida, nagu on selgitatud [P]privaatsuspoliitikas[/P]. Need vahendid on mõeldud õppimiseks ja enese tundmaõppimiseks; need ei ole kliinilised vahendid ning ükski veebitest ei asenda professionaalset psühholoogilist ega meditsiinilist hindamist."),
'fa': ("CoreSkillAI را {N}، یک توسعه‌دهندهٔ مستقل وب ساکن رومانی، می‌سازد و نگهداری می‌کند. اگر اشتباهی دیدید، از طریق [C]صفحهٔ تماس[/C] برایم بنویسید.",
       "به حساب کاربری نیازی نیست و هیچ چیزی که وارد می‌کنید فروخته یا به اشتراک گذاشته نمی‌شود. بیشتر آزمون‌ها فقط در مرورگر شما محاسبه می‌شوند؛ آزمون هوش و آزمون چرخش ذهنی داده‌های ناشناس پاسخ‌ها را (بدون نام، ایمیل یا نشانی IP) برای تنظیم معماها می‌فرستند، همان‌طور که در [P]سیاست حریم خصوصی[/P] توضیح داده شده است. این ابزارها برای آموزش و خودشناسی هستند؛ ابزار بالینی نیستند و هیچ آزمون آنلاینی جای ارزیابی حرفه‌ای روان‌شناختی یا پزشکی را نمی‌گیرد."),
'fi': ("CoreSkillAI:n rakentaa ja ylläpitää {N}, itsenäinen verkkokehittäjä Romaniasta. Jos löydät virheen, kirjoita minulle [C]yhteystietosivun[/C] kautta.",
       "Et tarvitse tiliä, eikä mitään syöttämääsi myydä tai jaeta. Useimmat testit lasketaan vain selaimessasi; ÄO-testi ja mentaalisen rotaation testi lähettävät nimettömiä vastaustietoja (ei nimeä, sähköpostia tai IP-osoitetta) tehtävien kalibrointia varten, kuten [P]tietosuojakäytännössä[/P] kerrotaan. Nämä työkalut on tarkoitettu oppimiseen ja itsetuntemukseen; ne eivät ole kliinisiä välineitä, eikä mikään verkkotesti korvaa ammattilaisen psykologista tai lääketieteellistä arviota."),
'fr': ("CoreSkillAI est conçu et maintenu par {N}, développeur web indépendant basé en Roumanie. Si vous trouvez une erreur, écrivez-moi via la [C]page de contact[/C].",
       "Aucun compte n'est nécessaire et rien de ce que vous saisissez n'est vendu ni partagé. La plupart des tests sont calculés uniquement dans votre navigateur ; le test de QI et le test de rotation mentale envoient des données de réponses anonymes (sans nom, e-mail ni adresse IP) pour calibrer les exercices, comme l'explique la [P]politique de confidentialité[/P]. Ces outils servent à l'apprentissage et à la découverte de soi ; ce ne sont pas des instruments cliniques, et aucun test en ligne ne remplace une évaluation psychologique ou médicale professionnelle."),
'he': ("את CoreSkillAI בונה ומתחזק {N}, מפתח אתרים עצמאי המתגורר ברומניה. אם מצאתם טעות, כתבו לי דרך [C]דף יצירת הקשר[/C].",
       "אין צורך בחשבון, ושום דבר שאתם מזינים אינו נמכר או משותף. רוב המבחנים מחושבים רק בדפדפן שלכם; מבחן האינטליגנציה ומבחן הסיבוב המנטלי שולחים נתוני תשובות אנונימיים (ללא שם, דוא״ל או כתובת IP) לכיול החידות, כפי שמוסבר ב[P]מדיניות הפרטיות[/P]. הכלים האלה נועדו ללמידה ולהיכרות עצמית; הם אינם כלים קליניים, ושום מבחן מקוון אינו מחליף הערכה פסיכולוגית או רפואית מקצועית."),
'hi': ("CoreSkillAI को {N} बनाते और संभालते हैं, जो रोमानिया में रहने वाले एक स्वतंत्र वेब डेवलपर हैं। अगर आपको कोई गलती मिले, तो [C]संपर्क पेज[/C] से मुझे लिखें।",
       "किसी खाते की ज़रूरत नहीं है, और आप जो कुछ भी दर्ज करते हैं, वह न बेचा जाता है न साझा किया जाता है। ज़्यादातर परीक्षणों का परिणाम केवल आपके ब्राउज़र में निकाला जाता है; बुद्धि परीक्षण और मानसिक घूर्णन परीक्षण पहेलियों को अंशांकित करने के लिए गुमनाम उत्तर-डेटा (बिना नाम, ईमेल या IP पते के) भेजते हैं, जैसा कि [P]गोपनीयता नीति[/P] में बताया गया है। ये उपकरण सीखने और आत्म-खोज के लिए हैं; ये नैदानिक उपकरण नहीं हैं, और कोई भी ऑनलाइन परीक्षण पेशेवर मनोवैज्ञानिक या चिकित्सकीय मूल्यांकन की जगह नहीं ले सकता।"),
'hr': ("CoreSkillAI izrađuje i održava {N}, neovisni web-programer iz Rumunjske. Ako pronađete pogrešku, pišite mi putem [C]stranice za kontakt[/C].",
       "Ne treba vam račun i ništa što unesete ne prodaje se niti dijeli. Većina testova računa se samo u vašem pregledniku; test inteligencije i test mentalne rotacije šalju anonimne podatke o odgovorima (bez imena, e-pošte ili IP adrese) radi kalibracije zadataka, kako je objašnjeno u [P]pravilima privatnosti[/P]. Ovi alati služe učenju i samospoznaji; nisu klinički instrumenti i nijedan internetski test ne zamjenjuje stručnu psihološku ili liječničku procjenu."),
'hu': ("A CoreSkillAI-t {N}, egy Romániában élő független webfejlesztő készíti és tartja karban. Ha hibát talál, írjon nekem a [C]kapcsolati oldalon[/C] keresztül.",
       "Nincs szükség fiókra, és semmit, amit beír, nem adunk el és nem osztunk meg. A legtöbb teszt csak az Ön böngészőjében értékelődik ki; az IQ-teszt és a mentális forgatás tesztje névtelen válaszadatokat küld (név, e-mail és IP-cím nélkül) a feladatok kalibrálásához, ahogy az [P]adatvédelmi irányelvek[/P] leírják. Ezek az eszközök tanulásra és önismeretre szolgálnak; nem klinikai eszközök, és egyetlen online teszt sem helyettesíti a szakszerű pszichológiai vagy orvosi vizsgálatot."),
'id': ("CoreSkillAI dibuat dan dikelola oleh {N}, pengembang web independen yang tinggal di Rumania. Jika Anda menemukan kesalahan, tulis kepada saya melalui [C]halaman kontak[/C].",
       "Anda tidak perlu akun, dan tidak ada yang Anda masukkan yang dijual atau dibagikan. Sebagian besar tes dihitung hanya di browser Anda; tes IQ dan tes rotasi mental mengirim data jawaban anonim (tanpa nama, email, atau alamat IP) untuk mengkalibrasi soal, seperti dijelaskan dalam [P]kebijakan privasi[/P]. Alat-alat ini untuk belajar dan mengenal diri; ini bukan instrumen klinis, dan tidak ada tes online yang menggantikan penilaian psikologis atau medis profesional."),
'it': ("CoreSkillAI è realizzato e gestito da {N}, sviluppatore web indipendente con sede in Romania. Se trovi un errore, scrivimi dalla [C]pagina dei contatti[/C].",
       "Non serve un account e nulla di ciò che inserisci viene venduto o condiviso. La maggior parte dei test viene calcolata solo nel tuo browser; il test del QI e quello di rotazione mentale inviano dati anonimi sulle risposte (senza nome, email o indirizzo IP) per calibrare gli esercizi, come spiega l'[P]informativa sulla privacy[/P]. Questi strumenti servono all'apprendimento e alla conoscenza di sé; non sono strumenti clinici e nessun test online sostituisce una valutazione psicologica o medica professionale."),
'ja': ("CoreSkillAIは、ルーマニアを拠点とする個人のウェブ開発者{N}が制作・運営しています。誤りを見つけた場合は、[C]お問い合わせページ[/C]からご連絡ください。",
       "アカウントは不要で、入力した内容が販売・共有されることはありません。ほとんどの検査はお使いのブラウザ内だけで採点されます。知能検査とメンタルローテーション検査は、問題を較正するために匿名の回答データ（氏名・メールアドレス・IPアドレスは含みません）を送信します。詳しくは[P]プライバシーポリシー[/P]をご覧ください。これらのツールは学習と自己理解のためのもので、臨床用の検査ではありません。どのオンライン検査も、専門家による心理学的・医学的評価の代わりにはなりません。"),
'ko': ("CoreSkillAI는 루마니아에 있는 독립 웹 개발자 {N}이(가) 만들고 운영합니다. 오류를 발견하시면 [C]연락처 페이지[/C]로 알려 주세요.",
       "계정이 필요 없으며, 입력한 내용은 판매되거나 공유되지 않습니다. 대부분의 검사는 브라우저 안에서만 채점됩니다. 지능 검사와 심적 회전 검사는 문제를 보정하기 위해 익명의 응답 데이터(이름, 이메일, IP 주소 없음)를 전송하며, 자세한 내용은 [P]개인정보처리방침[/P]에 설명되어 있습니다. 이 도구들은 학습과 자기 이해를 위한 것이며 임상 도구가 아닙니다. 어떤 온라인 검사도 전문적인 심리 평가나 의학적 평가를 대신할 수 없습니다."),
'lt': ("CoreSkillAI kuria ir prižiūri {N}, nepriklausomas interneto svetainių kūrėjas iš Rumunijos. Jei radote klaidą, parašykite man per [C]kontaktų puslapį[/C].",
       "Paskyros nereikia, o niekas, ką įvedate, nėra parduodama ar perduodama kitiems. Dauguma testų apskaičiuojami tik jūsų naršyklėje; intelekto ir mintinio sukimo testai siunčia anoniminius atsakymų duomenis (be vardo, el. pašto ar IP adreso) užduotims kalibruoti, kaip paaiškinta [P]privatumo politikoje[/P]. Šios priemonės skirtos mokytis ir pažinti save; tai nėra klinikiniai instrumentai, ir joks internetinis testas nepakeičia profesionalaus psichologinio ar medicininio įvertinimo."),
'lv': ("CoreSkillAI veido un uztur {N}, neatkarīgs tīmekļa izstrādātājs no Rumānijas. Ja atrodat kļūdu, rakstiet man, izmantojot [C]kontaktu lapu[/C].",
       "Konts nav vajadzīgs, un nekas, ko ievadāt, netiek pārdots vai nodots citiem. Lielākā daļa testu tiek aprēķināti tikai jūsu pārlūkā; intelekta tests un mentālās rotācijas tests nosūta anonīmus atbilžu datus (bez vārda, e-pasta vai IP adreses), lai kalibrētu uzdevumus, kā skaidrots [P]privātuma politikā[/P]. Šie rīki ir paredzēti mācībām un sevis izzināšanai; tie nav klīniski instrumenti, un neviens tiešsaistes tests neaizstāj profesionālu psiholoģisku vai medicīnisku novērtējumu."),
'mk': ("CoreSkillAI го изработува и одржува {N}, независен веб-програмер од Романија. Ако најдете грешка, пишете ми преку [C]страницата за контакт[/C].",
       "Не ви треба профил и ништо што ќе внесете не се продава ниту се споделува. Повеќето тестови се пресметуваат само во вашиот прелистувач; тестот за интелигенција и тестот за ментална ротација испраќаат анонимни податоци за одговорите (без име, е-пошта или IP-адреса) за калибрирање на задачите, како што е објаснето во [P]политиката за приватност[/P]. Овие алатки се наменети за учење и самоспознавање; тие не се клинички инструменти и ниеден онлајн тест не заменува стручна психолошка или медицинска проценка."),
'ms': ("CoreSkillAI dibina dan diselenggara oleh {N}, pembangun web bebas yang berpangkalan di Romania. Jika anda menemui kesilapan, tulis kepada saya melalui [C]halaman hubungan[/C].",
       "Anda tidak memerlukan akaun, dan apa-apa yang anda masukkan tidak dijual atau dikongsi. Kebanyakan ujian dikira dalam pelayar anda sahaja; ujian IQ dan ujian putaran mental menghantar data jawapan tanpa nama (tiada nama, e-mel atau alamat IP) untuk menentukur soalan, seperti yang dijelaskan dalam [P]dasar privasi[/P]. Alat ini untuk pembelajaran dan mengenali diri; ia bukan instrumen klinikal, dan tiada ujian dalam talian yang menggantikan penilaian psikologi atau perubatan profesional."),
'nl': ("CoreSkillAI wordt gebouwd en onderhouden door {N}, een onafhankelijke webontwikkelaar in Roemenië. Vind je een fout, schrijf me dan via de [C]contactpagina[/C].",
       "Je hebt geen account nodig en niets wat je invoert wordt verkocht of gedeeld. De meeste tests worden alleen in je browser berekend; de IQ-test en de mentale-rotatietest sturen anonieme antwoordgegevens (geen naam, e-mail of IP-adres) om de opgaven te kalibreren, zoals uitgelegd in het [P]privacybeleid[/P]. Deze hulpmiddelen zijn bedoeld voor leren en zelfonderzoek; het zijn geen klinische instrumenten en geen enkele online test vervangt een professioneel psychologisch of medisch onderzoek."),
'no': ("CoreSkillAI er laget og vedlikeholdes av {N}, en uavhengig webutvikler i Romania. Hvis du finner en feil, skriv til meg via [C]kontaktsiden[/C].",
       "Du trenger ingen konto, og ingenting du skriver inn blir solgt eller delt. De fleste testene beregnes bare i nettleseren din; IQ-testen og testen i mental rotasjon sender anonyme svardata (ikke navn, e-post eller IP-adresse) for å kalibrere oppgavene, slik [P]personvernerklæringen[/P] forklarer. Disse verktøyene er for læring og selvinnsikt; de er ikke kliniske instrumenter, og ingen netttest erstatter en profesjonell psykologisk eller medisinsk vurdering."),
'pl': ("CoreSkillAI tworzy i prowadzi {N}, niezależny twórca stron internetowych z Rumunii. Jeśli znajdziesz błąd, napisz do mnie przez [C]stronę kontaktową[/C].",
       "Nie potrzebujesz konta, a nic, co wpisujesz, nie jest sprzedawane ani udostępniane. Większość testów jest obliczana wyłącznie w Twojej przeglądarce; test inteligencji i test rotacji mentalnej wysyłają anonimowe dane o odpowiedziach (bez imienia, e-maila ani adresu IP), aby kalibrować zadania, co wyjaśnia [P]polityka prywatności[/P]. Te narzędzia służą nauce i poznawaniu siebie; nie są narzędziami klinicznymi i żaden test online nie zastąpi profesjonalnej oceny psychologicznej ani lekarskiej."),
'pt': ("O CoreSkillAI é criado e mantido por {N}, programador web independente sediado na Roménia. Se encontrar um erro, escreva-me através da [C]página de contacto[/C].",
       "Não precisa de conta e nada do que introduz é vendido ou partilhado. A maioria dos testes é calculada apenas no seu navegador; o teste de QI e o de rotação mental enviam dados anónimos das respostas (sem nome, e-mail ou endereço IP) para calibrar os exercícios, como explica a [P]política de privacidade[/P]. Estas ferramentas servem para aprender e conhecer-se melhor; não são instrumentos clínicos, e nenhum teste online substitui uma avaliação psicológica ou médica profissional."),
'ro': ("CoreSkillAI este construit și întreținut de {N}, un dezvoltator web independent din România. Dacă găsești o greșeală, scrie-mi prin [C]pagina de contact[/C].",
       "Nu ai nevoie de cont și nimic din ce introduci nu este vândut sau distribuit. Majoritatea testelor se calculează doar în browserul tău; testul de inteligență și cel de rotație mentală trimit date anonime despre răspunsuri (fără nume, email sau adresă IP) pentru calibrarea exercițiilor, așa cum explică [P]politica de confidențialitate[/P]. Aceste instrumente servesc educației și explorării de sine; nu sunt instrumente clinice, și niciun test online nu înlocuiește o evaluare psihologică sau medicală profesionistă."),
'ru': ("CoreSkillAI создаёт и поддерживает {N}, независимый веб-разработчик из Румынии. Если вы нашли ошибку, напишите мне через [C]страницу контактов[/C].",
       "Учётная запись не нужна, и ничего из того, что вы вводите, не продаётся и не передаётся третьим лицам. Большинство тестов подсчитывается только в вашем браузере; тест интеллекта и тест мысленного вращения отправляют анонимные данные об ответах (без имени, электронной почты и IP-адреса) для калибровки заданий, как описано в [P]политике конфиденциальности[/P]. Эти инструменты предназначены для обучения и самопознания; они не являются клиническими методиками, и ни один онлайн-тест не заменяет профессиональную психологическую или медицинскую оценку."),
'sk': ("CoreSkillAI vytvára a spravuje {N}, nezávislý webový vývojár z Rumunska. Ak nájdete chybu, napíšte mi cez [C]kontaktnú stránku[/C].",
       "Nepotrebujete účet a nič, čo zadáte, sa nepredáva ani nezdieľa. Väčšina testov sa vyhodnocuje len vo vašom prehliadači; test IQ a test mentálnej rotácie odosielajú anonymné údaje o odpovediach (bez mena, e-mailu či IP adresy) na kalibráciu úloh, ako vysvetľujú [P]zásady ochrany súkromia[/P]. Tieto nástroje slúžia na vzdelávanie a spoznávanie seba samého; nie sú to klinické nástroje a žiadny online test nenahradí odborné psychologické ani lekárske vyšetrenie."),
'sl': ("CoreSkillAI izdeluje in vzdržuje {N}, neodvisni spletni razvijalec iz Romunije. Če najdete napako, mi pišite prek [C]strani za stik[/C].",
       "Računa ne potrebujete in ničesar, kar vnesete, ne prodajamo ali delimo. Večina testov se izračuna samo v vašem brskalniku; test inteligentnosti in test mentalne rotacije pošiljata anonimne podatke o odgovorih (brez imena, e-pošte ali naslova IP) za umerjanje nalog, kot pojasnjuje [P]politika zasebnosti[/P]. Ta orodja so namenjena učenju in spoznavanju sebe; niso klinični instrumenti in noben spletni test ne nadomesti strokovne psihološke ali zdravniške ocene."),
'sq': ("CoreSkillAI ndërtohet dhe mirëmbahet nga {N}, zhvillues i pavarur uebi me bazë në Rumani. Nëse gjeni një gabim, më shkruani përmes [C]faqes së kontaktit[/C].",
       "Nuk ju duhet llogari dhe asgjë që futni nuk shitet e as ndahet me të tjerë. Shumica e testeve llogariten vetëm në shfletuesin tuaj; testi i inteligjencës dhe ai i rrotullimit mendor dërgojnë të dhëna anonime për përgjigjet (pa emër, email ose adresë IP) për të kalibruar ushtrimet, siç shpjegohet në [P]politikën e privatësisë[/P]. Këto mjete shërbejnë për mësim dhe njohje të vetes; nuk janë instrumente klinike dhe asnjë test në internet nuk zëvendëson një vlerësim profesional psikologjik ose mjekësor."),
'sr': ("CoreSkillAI izrađuje i održava {N}, nezavisni veb-programer iz Rumunije. Ako pronađete grešku, pišite mi preko [C]stranice za kontakt[/C].",
       "Nalog vam nije potreban i ništa što unesete se ne prodaje niti deli. Većina testova se izračunava samo u vašem pregledaču; test inteligencije i test mentalne rotacije šalju anonimne podatke o odgovorima (bez imena, imejla ili IP adrese) radi kalibracije zadataka, kako je objašnjeno u [P]politici privatnosti[/P]. Ovi alati služe učenju i samospoznaji; nisu klinički instrumenti i nijedan onlajn test ne zamenjuje stručnu psihološku ili medicinsku procenu."),
'sv': ("CoreSkillAI byggs och underhålls av {N}, en oberoende webbutvecklare i Rumänien. Om du hittar ett fel, skriv till mig via [C]kontaktsidan[/C].",
       "Du behöver inget konto, och inget du skriver in säljs eller delas. De flesta testerna beräknas bara i din webbläsare; IQ-testet och testet i mental rotation skickar anonyma svarsdata (inget namn, ingen e-post eller IP-adress) för att kalibrera uppgifterna, som [P]integritetspolicyn[/P] förklarar. Verktygen är till för lärande och självkännedom; de är inte kliniska instrument, och inget onlinetest ersätter en professionell psykologisk eller medicinsk bedömning."),
'sw': ("CoreSkillAI imejengwa na inatunzwa na {N}, msanidi programu huru wa wavuti anayeishi Romania. Ukiona kosa, niandikie kupitia [C]ukurasa wa mawasiliano[/C].",
       "Huhitaji akaunti, na hakuna unachoingiza kinachouzwa au kushirikiwa. Vipimo vingi hukokotolewa ndani ya kivinjari chako pekee; kipimo cha akili na kipimo cha mzunguko wa kiakili hutuma data ya majibu bila utambulisho (bila jina, barua pepe wala anwani ya IP) ili kurekebisha maswali, kama inavyoelezwa katika [P]sera ya faragha[/P]. Zana hizi ni kwa ajili ya kujifunza na kujitambua; si vyombo vya kitabibu, na hakuna kipimo cha mtandaoni kinachochukua nafasi ya tathmini ya kitaalamu ya kisaikolojia au ya kitabibu."),
'th': ("CoreSkillAI สร้างและดูแลโดย {N} นักพัฒนาเว็บอิสระที่อาศัยอยู่ในโรมาเนีย หากพบข้อผิดพลาด โปรดเขียนถึงฉันผ่าน[C]หน้าติดต่อ[/C]",
       "ไม่ต้องมีบัญชี และสิ่งที่คุณป้อนจะไม่ถูกขายหรือแบ่งปัน แบบทดสอบส่วนใหญ่คำนวณผลในเบราว์เซอร์ของคุณเท่านั้น ส่วนแบบทดสอบเชาวน์ปัญญาและแบบทดสอบการหมุนภาพในใจจะส่งข้อมูลคำตอบแบบไม่ระบุตัวตน (ไม่มีชื่อ อีเมล หรือที่อยู่ IP) เพื่อปรับเทียบโจทย์ ตามที่อธิบายไว้ใน[P]นโยบายความเป็นส่วนตัว[/P] เครื่องมือเหล่านี้มีไว้เพื่อการเรียนรู้และการรู้จักตนเอง ไม่ใช่เครื่องมือทางคลินิก และไม่มีแบบทดสอบออนไลน์ใดแทนการประเมินทางจิตวิทยาหรือทางการแพทย์โดยผู้เชี่ยวชาญได้"),
'tl': ("Ang CoreSkillAI ay ginawa at pinapanatili ni {N}, isang independiyenteng web developer na nakabase sa Romania. Kung may makita kang mali, sumulat sa akin sa [C]pahina ng contact[/C].",
       "Hindi mo kailangan ng account, at walang anumang inilalagay mo ang ibinebenta o ibinabahagi. Karamihan sa mga pagsusulit ay kinukuwenta lamang sa iyong browser; ang pagsusulit sa katalinuhan at ang pagsusulit sa mental rotation ay nagpapadala ng anonimong datos ng sagot (walang pangalan, email o IP address) para ma-calibrate ang mga tanong, gaya ng ipinaliliwanag sa [P]patakaran sa privacy[/P]. Ang mga kasangkapang ito ay para sa pag-aaral at pagkilala sa sarili; hindi ito mga klinikal na instrumento, at walang online na pagsusulit na pumapalit sa propesyonal na sikolohikal o medikal na pagtatasa."),
'tr': ("CoreSkillAI, Romanya'da yaşayan bağımsız web geliştirici {N} tarafından hazırlanır ve sürdürülür. Bir hata bulursanız bana [C]iletişim sayfası[/C] üzerinden yazın.",
       "Hesap gerekmez ve girdiğiniz hiçbir şey satılmaz ya da paylaşılmaz. Testlerin çoğu yalnızca tarayıcınızda hesaplanır; zeka testi ve zihinsel döndürme testi, soruları kalibre etmek için anonim cevap verileri (ad, e-posta veya IP adresi olmadan) gönderir; ayrıntılar [P]gizlilik politikasında[/P] açıklanmıştır. Bu araçlar öğrenme ve kendini tanıma amaçlıdır; klinik araçlar değildir ve hiçbir çevrim içi test profesyonel bir psikolojik ya da tıbbi değerlendirmenin yerini tutmaz."),
'uk': ("CoreSkillAI створює та підтримує {N}, незалежний веброзробник із Румунії. Якщо ви знайшли помилку, напишіть мені через [C]сторінку контактів[/C].",
       "Обліковий запис не потрібен, і ніщо з того, що ви вводите, не продається й не передається іншим. Більшість тестів підраховується лише у вашому браузері; тест інтелекту й тест на уявне обертання надсилають анонімні дані про відповіді (без імені, електронної пошти та IP-адреси) для калібрування завдань, як пояснено в [P]політиці конфіденційності[/P]. Ці інструменти призначені для навчання й самопізнання; вони не є клінічними методиками, і жоден онлайн-тест не замінює професійної психологічної чи медичної оцінки."),
'vi': ("CoreSkillAI do {N}, một nhà phát triển web độc lập sống tại Romania, xây dựng và duy trì. Nếu bạn phát hiện lỗi, hãy viết cho tôi qua [C]trang liên hệ[/C].",
       "Bạn không cần tài khoản, và mọi thứ bạn nhập đều không bị bán hay chia sẻ. Hầu hết các bài kiểm tra chỉ được tính điểm trong trình duyệt của bạn; bài kiểm tra trí tuệ và bài kiểm tra xoay hình trong đầu gửi dữ liệu câu trả lời ẩn danh (không có tên, email hay địa chỉ IP) để hiệu chỉnh câu đố, như được giải thích trong [P]chính sách quyền riêng tư[/P]. Những công cụ này dành cho việc học và tự khám phá; chúng không phải là công cụ lâm sàng, và không bài kiểm tra trực tuyến nào thay thế được đánh giá tâm lý hoặc y khoa chuyên nghiệp."),
'zh': ("CoreSkillAI 由常驻罗马尼亚的独立网页开发者 {N} 制作和维护。如果你发现错误，请通过[C]联系页面[/C]告诉我。",
       "无需注册账号，你输入的任何内容都不会被出售或分享。大多数测验只在你的浏览器中计分；智力测验和心理旋转测验会发送匿名的作答数据（不含姓名、邮箱或 IP 地址），用于校准题目，详见[P]隐私政策[/P]。这些工具用于学习和自我探索，并非临床工具，任何在线测验都不能替代专业的心理或医学评估。"),
}

# Privacy: (current sentence fragment naming Pattern, corrected fragment)
PRIV = {
'es': ('el test de IQ, el de patrones o el de rotación mental registramos', 'el test de IQ o el de rotación mental registramos'),
'pt': ('o teste de QI, o de padrões ou o de rotação mental, registamos', 'o teste de QI ou o de rotação mental, registamos'),
'fr': ('le test de QI, de motifs ou de rotation mentale, nous', 'le test de QI ou de rotation mentale, nous'),
'de': ('Wenn Sie den IQ-Test, den Mustertest oder den Test zur mentalen Rotation beenden', 'Wenn Sie den IQ-Test oder den Test zur mentalen Rotation beenden'),
'it': ('il test del QI, quello dei pattern o quello di rotazione mentale registriamo', 'il test del QI o quello di rotazione mentale registriamo'),
'ro': ('testul de inteligență, cel de tipare sau cel de rotație mentală, înregistrăm', 'testul de inteligență sau cel de rotație mentală, înregistrăm'),
'pl': ('test inteligencji, test wzorów lub test rotacji mentalnej, zapisujemy', 'test inteligencji lub test rotacji mentalnej, zapisujemy'),
'ru': ('тест интеллекта, тест закономерностей или тест мысленного вращения, мы', 'тест интеллекта или тест мысленного вращения, мы'),
'tr': ('Zeka testini, örüntü testini veya zihinsel döndürme testini bitirdiğinizde', 'Zeka testini veya zihinsel döndürme testini bitirdiğinizde'),
'bg': ('теста за интелигентност, за модели или за мислено завъртане, записваме', 'теста за интелигентност или за мислено завъртане, записваме'),
'cs': ('test IQ, test vzorů nebo test mentální rotace, zaznamenáme', 'test IQ nebo test mentální rotace, zaznamenáme'),
'da': ('IQ-testen, mønstertesten eller testen i mental rotation, registrerer', 'IQ-testen eller testen i mental rotation, registrerer'),
'et': ('IQ-testi, mustritesti või mentaalse pööramise testi, salvestame', 'IQ-testi või mentaalse pööramise testi, salvestame'),
'fi': ('ÄO-testin, kuviotestin tai mentaalisen rotaation testin, kirjaamme', 'ÄO-testin tai mentaalisen rotaation testin, kirjaamme'),
'hi': ('बुद्धि, पैटर्न या मानसिक घूर्णन परीक्षण पूरा करते हैं', 'बुद्धि या मानसिक घूर्णन परीक्षण पूरा करते हैं'),
'hr': ('test inteligencije, test uzoraka ili test mentalne rotacije, bilježimo', 'test inteligencije ili test mentalne rotacije, bilježimo'),
'id': ('tes IQ, tes pola, atau tes rotasi mental, kami', 'tes IQ atau tes rotasi mental, kami'),
'ja': ('知能検査、パターン検査、またはメンタルローテーション検査を終えると', '知能検査またはメンタルローテーション検査を終えると'),
'lt': ('intelekto, raštų ar mintinio sukimo testą, užrašome', 'intelekto ar mintinio sukimo testą, užrašome'),
'lv': ('intelekta, rakstu vai mentālās rotācijas testu, mēs', 'intelekta vai mentālās rotācijas testu, mēs'),
'ms': ('ujian IQ, ujian corak atau ujian putaran mental, kami', 'ujian IQ atau ujian putaran mental, kami'),
'nl': ('de IQ-test, de patroontest of de mentale-rotatietest afrondt', 'de IQ-test of de mentale-rotatietest afrondt'),
'no': ('IQ-testen, mønstertesten eller testen i mental rotasjon, registrerer', 'IQ-testen eller testen i mental rotasjon, registrerer'),
'sk': ('test IQ, test vzorov alebo test mentálnej rotácie, zaznamenáme', 'test IQ alebo test mentálnej rotácie, zaznamenáme'),
'sl': ('test inteligentnosti, test vzorcev ali test mentalne rotacije, zabeležimo', 'test inteligentnosti ali test mentalne rotacije, zabeležimo'),
'sr': ('тест интелигенције, тест образаца или тест менталне ротације, бележимо', 'тест интелигенције или тест менталне ротације, бележимо'),
'sv': ('IQ-testet, mönstertestet eller testet i mental rotation registrerar', 'IQ-testet eller testet i mental rotation registrerar'),
'sw': ('kipimo cha akili, cha mifumo au cha mzunguko wa kiakili, tunarekodi', 'kipimo cha akili au cha mzunguko wa kiakili, tunarekodi'),
'tl': ('pagsusulit sa katalinuhan, sa pattern, o sa mental rotation, itinatala', 'pagsusulit sa katalinuhan o sa mental rotation, itinatala'),
'uk': ('тест інтелекту, тест закономірностей або тест на уявне обертання, ми', 'тест інтелекту або тест на уявне обертання, ми'),
'vi': ('bài kiểm tra trí tuệ, bài kiểm tra quy luật hoặc bài kiểm tra xoay hình trong đầu, chúng', 'bài kiểm tra trí tuệ hoặc bài kiểm tra xoay hình trong đầu, chúng'),
'zh': ('当你完成智力测验、规律测验或心理旋转测验时', '当你完成智力测验或心理旋转测验时'),
'af': ('die IK-toets, die Patroontoets of die Mentale Rotasietoets voltooi', 'die IK-toets of die Mentale Rotasietoets voltooi'),
'ar': ('اختبار الذكاء أو اختبار الأنماط أو اختبار التدوير الذهني نسجّل', 'اختبار الذكاء أو اختبار التدوير الذهني نسجّل'),
'el': ('το τεστ νοημοσύνης, μοτίβων ή νοερής περιστροφής, καταγράφουμε', 'το τεστ νοημοσύνης ή νοερής περιστροφής, καταγράφουμε'),
'fa': ('آزمون هوش، آزمون الگو یا آزمون چرخش ذهنی را تمام', 'آزمون هوش یا آزمون چرخش ذهنی را تمام'),
'he': ('את מבחן האינטליגנציה, מבחן התבניות או מבחן הסיבוב המנטלי, אנחנו', 'את מבחן האינטליגנציה או מבחן הסיבוב המנטלי, אנחנו'),
'hu': ('az IQ-tesztet, a mintatesztet vagy a mentális forgatás tesztjét, rögzítjük', 'az IQ-tesztet vagy a mentális forgatás tesztjét, rögzítjük'),
'ko': ('지능 검사, 패턴 검사 또는 심적 회전 검사를 마치면', '지능 검사나 심적 회전 검사를 마치면'),
'mk': ('тестот за интелигенција, тестот за обрасци или тестот за ментална ротација, забележуваме', 'тестот за интелигенција или тестот за ментална ротација, забележуваме'),
'sq': ('testin e inteligjencës, atë të modeleve ose atë të rrotullimit mendor, regjistrojmë', 'testin e inteligjencës ose atë të rrotullimit mendor, regjistrojmë'),
'th': ('แบบทดสอบเชาวน์ปัญญา แบบทดสอบรูปแบบ หรือแบบทดสอบการหมุนภาพในใจจนจบ', 'แบบทดสอบเชาวน์ปัญญาหรือแบบทดสอบการหมุนภาพในใจจนจบ'),
}

def rd(p): return io.open(p, encoding='utf-8').read()
def wr(p, s): io.open(p, 'w', encoding='utf-8', newline='\n').write(s)

def links(s, lg):
    s = s.replace('{N}', NAME)
    s = s.replace('[C]', '<a href="/%s/contact/">' % lg).replace('[/C]', '</a>')
    s = s.replace('[P]', '<a href="/%s/privacy/">' % lg).replace('[/P]', '</a>')
    return s

def fix_about(lg):
    p = os.path.join(lg, 'about', 'index.html'); h = rd(p)
    if MARK in h: return 0
    own, app = T[lg]
    h2 = [m.start() for m in re.finditer(r'<h2 class="section-title"', h)]
    assert len(h2) == 3, p
    # owner paragraph after the 2nd paragraph of the first section
    sec1 = h[h2[0]:h2[1]]
    ps = list(re.finditer(r'(\s*)(<p style="([^"]*)">.*?</p>)', sec1, flags=re.S))
    assert len(ps) >= 2, p
    style = ps[1].group(3); ins_at = h2[0] + ps[1].end()
    new_p = '\n    <p style="%s" %s>%s</p>' % (style, MARK, links(own, lg))
    h = h[:ins_at] + new_p + h[ins_at:]
    # replace the last paragraph of the third section (the false "computed on your device" one)
    h2 = [m.start() for m in re.finditer(r'<h2 class="section-title"', h)]
    end = h.index('</section>', h2[2]) if '</section>' in h[h2[2]:] else h.index('<footer', h2[2])
    sec3 = h[h2[2]:end]
    ps = list(re.finditer(r'<p style="([^"]*)">(.*?)</p>', sec3, flags=re.S))
    assert len(ps) >= 2, p
    last = ps[-1]
    a, b = h2[2] + last.start(), h2[2] + last.end()
    h = h[:a] + '<p style="%s">%s</p>' % (last.group(1), links(app, lg)) + h[b:]
    wr(p, h); return 1

def fix_privacy(lg):
    p = os.path.join(lg, 'privacy', 'index.html'); h = rd(p)
    old, new = PRIV[lg]
    if new in h and old not in h: return 0
    assert old in h, 'privacy sentence not found in ' + p
    wr(p, h.replace(old, new, 1)); return 1

if __name__ == '__main__':
    langs = sorted(T); assert len(langs) == 42 and sorted(PRIV) == langs
    a = sum(fix_about(l) for l in langs); b = sum(fix_privacy(l) for l in langs)
    print('about fixed: %d, privacy fixed: %d' % (a, b))
