# -*- coding: utf-8 -*-
# Adds the AdSense third-party-cookie disclosure and the 'health tests stay in your browser' line
# to the 42 translated privacy pages (2026-12-03). Idempotent.
import io,re,os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
G='<a href="https://adssettings.google.com/" target="_blank" rel="noopener">adssettings.google.com</a>'
A='<a href="https://optout.aboutads.info/" target="_blank" rel="noopener">aboutads.info</a>'
E='<a href="https://www.youronlinechoices.eu/" target="_blank" rel="noopener">youronlinechoices.eu</a>'
T={
'af':("Derdeparty-verskaffers, insluitend Google, gebruik koekies om advertensies te wys op grond van jou vorige besoeke aan hierdie webwerf of ander webwerwe. Jy kan gepersonaliseerde advertensies by {G} afskakel, en ander verskaffers by {A} of {E} uitsluit.",
      "Al die ander toetse, insluitend die angs-, depressie-, gehoor- en sigtoetse, word slegs in jou blaaier bereken: hul antwoorde word nooit na ons gestuur nie."),
'ar':("يستخدم موردون خارجيون، ومنهم Google، ملفات تعريف الارتباط لعرض إعلانات بناءً على زياراتك السابقة لهذا الموقع أو لمواقع أخرى. يمكنك إيقاف الإعلانات المخصّصة من {G}، ورفض إعلانات الموردين الآخرين من {A} أو {E}.",
      "أما سائر الاختبارات، ومنها اختبارات القلق والاكتئاب والسمع والبصر، فتُحسب في متصفحك فقط، ولا تُرسَل إجاباتها إلينا أبدًا."),
'bg':("Външни доставчици, включително Google, използват бисквитки, за да показват реклами въз основа на предишните ви посещения на този или други сайтове. Можете да изключите персонализираните реклами на {G}, а за другите доставчици – на {A} или {E}.",
      "Всички останали тестове, включително тестовете за тревожност, депресия, слух и зрение, се изчисляват само във вашия браузър: отговорите им никога не ни се изпращат."),
'cs':("Externí dodavatelé včetně Googlu používají soubory cookie k zobrazování reklam na základě vašich předchozích návštěv tohoto nebo jiných webů. Personalizované reklamy můžete vypnout na {G} a odmítnout ostatní dodavatele na {A} nebo {E}.",
      "Všechny ostatní testy, včetně testů úzkosti, deprese, sluchu a zraku, se vyhodnocují jen ve vašem prohlížeči: jejich odpovědi se nám nikdy neodesílají."),
'da':("Tredjepartsleverandører, herunder Google, bruger cookies til at vise annoncer baseret på dine tidligere besøg på dette eller andre websteder. Du kan slå personlige annoncer fra på {G} og fravælge andre leverandører på {A} eller {E}.",
      "Alle de øvrige tests, også angst-, depressions-, høre- og synstestene, beregnes kun i din browser: svarene sendes aldrig til os."),
'de':("Drittanbieter, einschließlich Google, verwenden Cookies, um Anzeigen auf Grundlage Ihrer früheren Besuche dieser oder anderer Websites auszuliefern. Personalisierte Werbung können Sie unter {G} deaktivieren, andere Anbieter unter {A} oder {E} ablehnen.",
      "Alle übrigen Tests, auch die Tests zu Angst, Depression, Hören und Sehen, werden nur in Ihrem Browser ausgewertet: Ihre Antworten werden nie an uns gesendet."),
'el':("Τρίτοι προμηθευτές, μεταξύ των οποίων η Google, χρησιμοποιούν cookies για να προβάλλουν διαφημίσεις με βάση τις προηγούμενες επισκέψεις σας σε αυτόν ή σε άλλους ιστότοπους. Μπορείτε να απενεργοποιήσετε τις εξατομικευμένες διαφημίσεις στο {G} και να εξαιρεθείτε από άλλους προμηθευτές στο {A} ή στο {E}.",
      "Όλα τα υπόλοιπα τεστ, μαζί με τα τεστ άγχους, κατάθλιψης, ακοής και όρασης, υπολογίζονται μόνο στον περιηγητή σας: οι απαντήσεις τους δεν μας αποστέλλονται ποτέ."),
'es':("Proveedores externos, incluido Google, usan cookies para mostrar anuncios basados en tus visitas anteriores a este u otros sitios web. Puedes desactivar los anuncios personalizados en {G} y rechazar a otros proveedores en {A} o {E}.",
      "Todos los demás tests, incluidos los de ansiedad, depresión, audición y visión, se calculan solo en tu navegador: sus respuestas nunca se nos envían."),
'et':("Kolmandatest osapooltest tarnijad, sealhulgas Google, kasutavad küpsiseid, et näidata reklaame sinu varasemate külastuste põhjal sellel või teistel saitidel. Isikupärastatud reklaamid saad välja lülitada lehel {G} ja teistest tarnijatest loobuda lehel {A} või {E}.",
      "Kõik ülejäänud testid, sealhulgas ärevuse, depressiooni, kuulmise ja nägemise testid, arvutatakse ainult sinu brauseris: nende vastuseid ei saadeta meile kunagi."),
'fa':("فروشندگان شخص ثالث، از جمله Google، از کوکی‌ها استفاده می‌کنند تا بر پایهٔ بازدیدهای قبلی شما از این وب‌سایت یا وب‌سایت‌های دیگر تبلیغ نشان دهند. می‌توانید تبلیغات شخصی‌سازی‌شده را در {G} خاموش کنید و تبلیغات فروشندگان دیگر را در {A} یا {E} رد کنید.",
      "همهٔ آزمون‌های دیگر، از جمله آزمون‌های اضطراب، افسردگی، شنوایی و بینایی، فقط در مرورگر شما محاسبه می‌شوند و پاسخ‌هایشان هرگز برای ما فرستاده نمی‌شود."),
'fi':("Kolmannen osapuolen toimittajat, Google mukaan lukien, käyttävät evästeitä näyttääkseen mainoksia aiempien käyntiesi perusteella tällä tai muilla sivustoilla. Voit poistaa personoidut mainokset käytöstä osoitteessa {G} ja kieltäytyä muiden toimittajien mainoksista osoitteessa {A} tai {E}.",
      "Kaikki muut testit, myös ahdistus-, masennus-, kuulo- ja näkötestit, lasketaan vain selaimessasi: niiden vastauksia ei koskaan lähetetä meille."),
'fr':("Des fournisseurs tiers, dont Google, utilisent des cookies pour diffuser des annonces en fonction de vos visites précédentes sur ce site ou sur d'autres sites. Vous pouvez désactiver les annonces personnalisées sur {G} et refuser celles des autres fournisseurs sur {A} ou {E}.",
      "Tous les autres tests, y compris ceux d'anxiété, de dépression, d'audition et de vision, sont calculés uniquement dans votre navigateur : leurs réponses ne nous sont jamais envoyées."),
'he':("ספקים צד שלישי, ובהם Google, משתמשים בקובצי Cookie כדי להציג מודעות על סמך ביקוריך הקודמים באתר זה או באתרים אחרים. אפשר לכבות מודעות מותאמות אישית ב-{G}, ולבטל הסכמה לספקים אחרים ב-{A} או ב-{E}.",
      "כל שאר המבחנים, כולל מבחני החרדה, הדיכאון, השמיעה והראייה, מחושבים רק בדפדפן שלך: התשובות בהם לעולם אינן נשלחות אלינו."),
'hi':("Google सहित तृतीय-पक्ष विक्रेता इस साइट या दूसरी वेबसाइटों पर आपकी पिछली विज़िट के आधार पर विज्ञापन दिखाने के लिए कुकीज़ का उपयोग करते हैं। आप {G} पर निजीकृत विज्ञापन बंद कर सकते हैं, और दूसरे विक्रेताओं से {A} या {E} पर ऑप्ट-आउट कर सकते हैं।",
      "बाकी सभी परीक्षण, जिनमें चिंता, अवसाद, सुनने और देखने के परीक्षण शामिल हैं, केवल आपके ब्राउज़र में गिने जाते हैं: उनके उत्तर कभी हमें नहीं भेजे जाते।"),
'hr':("Vanjski dobavljači, uključujući Google, koriste kolačiće za prikaz oglasa na temelju vaših prethodnih posjeta ovoj ili drugim web-stranicama. Personalizirane oglase možete isključiti na {G}, a ostale dobavljače odbiti na {A} ili {E}.",
      "Svi ostali testovi, uključujući testove anksioznosti, depresije, sluha i vida, računaju se samo u vašem pregledniku: njihovi odgovori nikada nam se ne šalju."),
'hu':("Harmadik fél szolgáltatók, köztük a Google, sütiket használnak, hogy a weboldalon vagy más oldalakon tett korábbi látogatásaid alapján jelenítsenek meg hirdetéseket. A személyre szabott hirdetéseket a {G} oldalon kapcsolhatod ki, a többi szolgáltatót pedig a {A} vagy a {E} oldalon utasíthatod el.",
      "Az összes többi teszt, köztük a szorongás-, depresszió-, hallás- és látásteszt, csak a böngésződben értékelődik ki: a válaszokat soha nem küldjük el magunknak."),
'id':("Vendor pihak ketiga, termasuk Google, menggunakan cookie untuk menayangkan iklan berdasarkan kunjungan Anda sebelumnya ke situs ini atau situs lain. Anda dapat menonaktifkan iklan yang dipersonalisasi di {G}, dan menolak vendor lain di {A} atau {E}.",
      "Semua tes lainnya, termasuk tes kecemasan, depresi, pendengaran, dan penglihatan, dihitung hanya di peramban Anda: jawabannya tidak pernah dikirim kepada kami."),
'it':("Fornitori terzi, tra cui Google, usano cookie per mostrare annunci in base alle tue visite precedenti a questo o ad altri siti. Puoi disattivare gli annunci personalizzati su {G} e rifiutare gli altri fornitori su {A} o {E}.",
      "Tutti gli altri test, compresi quelli su ansia, depressione, udito e vista, vengono calcolati solo nel tuo browser: le risposte non ci vengono mai inviate."),
'ja':("Googleを含む第三者配信事業者は、Cookieを使用して、このサイトや他のサイトへの過去のアクセス情報に基づいて広告を配信します。パーソナライズ広告は{G}で無効にでき、他の事業者の広告は{A}または{E}で無効にできます。",
      "そのほかのテストは、不安・うつ・聴力・視力のテストも含め、すべてお使いのブラウザの中だけで計算され、回答が私たちに送られることはありません。"),
'ko':("Google을 포함한 제3자 공급업체는 쿠키를 사용하여 이 사이트나 다른 웹사이트를 이전에 방문한 기록을 바탕으로 광고를 게재합니다. 맞춤 광고는 {G}에서 끌 수 있으며, 다른 업체의 광고는 {A} 또는 {E}에서 거부할 수 있습니다.",
      "불안, 우울, 청력, 시력 검사를 포함한 나머지 모든 검사는 브라우저 안에서만 계산되며, 응답이 저희에게 전송되는 일은 없습니다."),
'lt':("Trečiųjų šalių tiekėjai, įskaitant „Google“, naudoja slapukus, kad rodytų reklamas pagal jūsų ankstesnius apsilankymus šioje ar kitose svetainėse. Suasmenintas reklamas galite išjungti {G}, o kitų tiekėjų atsisakyti {A} arba {E}.",
      "Visi kiti testai, įskaitant nerimo, depresijos, klausos ir regos testus, apskaičiuojami tik jūsų naršyklėje: jų atsakymai mums niekada nesiunčiami."),
'lv':("Trešo pušu piegādātāji, tostarp Google, izmanto sīkdatnes, lai rādītu reklāmas, pamatojoties uz jūsu iepriekšējiem apmeklējumiem šajā vai citās vietnēs. Personalizētās reklāmas varat izslēgt vietnē {G}, bet citus piegādātājus atteikt vietnē {A} vai {E}.",
      "Visi pārējie testi, arī trauksmes, depresijas, dzirdes un redzes testi, tiek aprēķināti tikai jūsu pārlūkā: to atbildes mums nekad netiek sūtītas."),
'mk':("Надворешни продавачи, вклучувајќи го Google, користат колачиња за да прикажуваат реклами врз основа на вашите претходни посети на оваа или на други веб-локации. Персонализираните реклами можете да ги исклучите на {G}, а другите продавачи да ги одбиете на {A} или {E}.",
      "Сите останати тестови, вклучувајќи ги тестовите за анксиозност, депресија, слух и вид, се пресметуваат само во вашиот прелистувач: нивните одговори никогаш не ни се испраќаат."),
'ms':("Vendor pihak ketiga, termasuk Google, menggunakan kuki untuk memaparkan iklan berdasarkan lawatan anda sebelum ini ke laman ini atau laman web lain. Anda boleh mematikan iklan diperibadikan di {G}, dan menolak vendor lain di {A} atau {E}.",
      "Semua ujian lain, termasuk ujian kebimbangan, kemurungan, pendengaran dan penglihatan, dikira hanya dalam pelayar anda: jawapannya tidak pernah dihantar kepada kami."),
'nl':("Externe leveranciers, waaronder Google, gebruiken cookies om advertenties te tonen op basis van je eerdere bezoeken aan deze of andere websites. Je kunt gepersonaliseerde advertenties uitzetten via {G} en andere leveranciers weigeren via {A} of {E}.",
      "Alle andere tests, ook de tests voor angst, depressie, gehoor en zicht, worden alleen in je browser berekend: de antwoorden worden nooit naar ons gestuurd."),
'no':("Tredjepartsleverandører, inkludert Google, bruker informasjonskapsler til å vise annonser basert på dine tidligere besøk på dette eller andre nettsteder. Du kan slå av tilpassede annonser på {G} og reservere deg mot andre leverandører på {A} eller {E}.",
      "Alle de andre testene, også angst-, depresjons-, hørsels- og synstestene, beregnes bare i nettleseren din: svarene sendes aldri til oss."),
'pl':("Zewnętrzni dostawcy, w tym Google, używają plików cookie do wyświetlania reklam na podstawie Twoich wcześniejszych wizyt w tej lub innych witrynach. Reklamy spersonalizowane możesz wyłączyć na {G}, a reklamy innych dostawców odrzucić na {A} lub {E}.",
      "Wszystkie pozostałe testy, w tym testy lęku, depresji, słuchu i wzroku, są obliczane wyłącznie w Twojej przeglądarce: odpowiedzi nigdy nie są do nas wysyłane."),
'pt':("Fornecedores terceiros, incluindo a Google, usam cookies para mostrar anúncios com base nas suas visitas anteriores a este ou a outros sites. Pode desativar os anúncios personalizados em {G} e recusar outros fornecedores em {A} ou {E}.",
      "Todos os outros testes, incluindo os de ansiedade, depressão, audição e visão, são calculados apenas no seu navegador: as respostas nunca nos são enviadas."),
'ro':("Furnizori terți, inclusiv Google, folosesc cookie-uri pentru a afișa reclame pe baza vizitelor tale anterioare pe acest site sau pe alte site-uri. Poți dezactiva reclamele personalizate pe {G} și poți refuza alți furnizori pe {A} sau {E}.",
      "Toate celelalte teste, inclusiv cele de anxietate, depresie, auz și vedere, sunt calculate doar în browserul tău: răspunsurile nu ne sunt trimise niciodată."),
'ru':("Сторонние поставщики, в том числе Google, используют файлы cookie, чтобы показывать рекламу с учётом ваших прошлых посещений этого и других сайтов. Персонализированную рекламу можно отключить на {G}, а от рекламы других поставщиков отказаться на {A} или {E}.",
      "Все остальные тесты, включая тесты на тревожность, депрессию, слух и зрение, обрабатываются только в вашем браузере: ответы никогда не отправляются нам."),
'sk':("Externí dodávatelia vrátane Googlu používajú súbory cookie na zobrazovanie reklám na základe vašich predchádzajúcich návštev tohto alebo iných webov. Personalizované reklamy môžete vypnúť na {G} a ostatných dodávateľov odmietnuť na {A} alebo {E}.",
      "Všetky ostatné testy vrátane testov úzkosti, depresie, sluchu a zraku sa vyhodnocujú iba vo vašom prehliadači: ich odpovede sa nám nikdy neposielajú."),
'sl':("Zunanji ponudniki, vključno z Googlom, uporabljajo piškotke za prikaz oglasov na podlagi vaših prejšnjih obiskov tega ali drugih spletnih mest. Prilagojene oglase lahko izklopite na {G}, druge ponudnike pa zavrnete na {A} ali {E}.",
      "Vsi drugi testi, tudi testi tesnobe, depresije, sluha in vida, se izračunajo samo v vašem brskalniku: njihovi odgovori nam niso nikoli poslani."),
'sq':("Shitës të palëve të treta, përfshirë Google, përdorin cookies për të shfaqur reklama bazuar në vizitat e tua të mëparshme në këtë faqe ose në faqe të tjera. Mund t'i çaktivizosh reklamat e personalizuara te {G} dhe të refuzosh shitësit e tjerë te {A} ose {E}.",
      "Të gjitha testet e tjera, përfshirë ato të ankthit, depresionit, dëgjimit dhe shikimit, llogariten vetëm në shfletuesin tënd: përgjigjet nuk na dërgohen kurrë."),
'sr':("Спољни добављачи, укључујући Google, користе колачиће да приказују огласе на основу ваших претходних посета овом или другим сајтовима. Персонализоване огласе можете искључити на {G}, а остале добављаче одбити на {A} или {E}.",
      "Сви остали тестови, укључујући тестове анксиозности, депресије, слуха и вида, рачунају се само у вашем прегледачу: њихови одговори нам се никада не шаљу."),
'sv':("Tredjepartsleverantörer, däribland Google, använder cookies för att visa annonser baserat på dina tidigare besök på den här eller andra webbplatser. Du kan stänga av anpassade annonser på {G} och tacka nej till andra leverantörer på {A} eller {E}.",
      "Alla andra test, även testerna för ångest, depression, hörsel och syn, beräknas bara i din webbläsare: svaren skickas aldrig till oss."),
'sw':("Wauzaji wengine, ikiwa ni pamoja na Google, hutumia vidakuzi kuonyesha matangazo kulingana na ziara zako za awali kwenye tovuti hii au tovuti nyingine. Unaweza kuzima matangazo yaliyobinafsishwa kwenye {G}, na kukataa wauzaji wengine kwenye {A} au {E}.",
      "Majaribio mengine yote, yakiwemo ya wasiwasi, msongo wa mawazo, usikivu na uoni, hukokotolewa ndani ya kivinjari chako pekee: majibu yake hayatumwi kwetu kamwe."),
'th':("ผู้ให้บริการบุคคลที่สาม รวมถึง Google ใช้คุกกี้เพื่อแสดงโฆษณาตามการเข้าชมเว็บไซต์นี้หรือเว็บไซต์อื่นก่อนหน้านี้ของคุณ คุณปิดโฆษณาที่ปรับตามบุคคลได้ที่ {G} และเลือกไม่รับโฆษณาจากผู้ให้บริการรายอื่นได้ที่ {A} หรือ {E}",
      "แบบทดสอบอื่นทั้งหมด รวมถึงแบบทดสอบความวิตกกังวล ภาวะซึมเศร้า การได้ยิน และการมองเห็น ประมวลผลในเบราว์เซอร์ของคุณเท่านั้น คำตอบจะไม่ถูกส่งมาถึงเราเลย"),
'tl':("Gumagamit ang mga third-party na vendor, kabilang ang Google, ng cookies para magpakita ng mga ad batay sa mga nauna mong pagbisita sa site na ito o sa ibang mga website. Maaari mong i-off ang mga personalized na ad sa {G}, at tumanggi sa ibang vendor sa {A} o {E}.",
      "Ang lahat ng iba pang pagsusulit, kasama ang mga pagsusulit sa pagkabalisa, depresyon, pandinig at paningin, ay kinakalkula lamang sa iyong browser: hindi kailanman ipinapadala sa amin ang mga sagot."),
'tr':("Google dahil üçüncü taraf sağlayıcılar, bu siteye veya diğer sitelere önceki ziyaretlerinize dayalı reklamlar göstermek için çerez kullanır. Kişiselleştirilmiş reklamları {G} adresinden kapatabilir, diğer sağlayıcıları {A} veya {E} adresinden reddedebilirsiniz.",
      "Kaygı, depresyon, işitme ve görme testleri dahil diğer tüm testler yalnızca tarayıcınızda hesaplanır: yanıtları bize asla gönderilmez."),
'uk':("Сторонні постачальники, зокрема Google, використовують файли cookie, щоб показувати рекламу з урахуванням ваших попередніх відвідувань цього та інших сайтів. Персоналізовану рекламу можна вимкнути на {G}, а від реклами інших постачальників відмовитися на {A} або {E}.",
      "Усі інші тести, зокрема тести на тривожність, депресію, слух і зір, обчислюються лише у вашому браузері: відповіді ніколи не надсилаються нам."),
'vi':("Các nhà cung cấp bên thứ ba, bao gồm Google, dùng cookie để hiển thị quảng cáo dựa trên những lần bạn đã truy cập trang này hoặc các trang web khác. Bạn có thể tắt quảng cáo được cá nhân hóa tại {G}, và từ chối các nhà cung cấp khác tại {A} hoặc {E}.",
      "Tất cả các bài kiểm tra khác, kể cả bài kiểm tra lo âu, trầm cảm, thính lực và thị lực, chỉ được tính trong trình duyệt của bạn: câu trả lời không bao giờ được gửi cho chúng tôi."),
'zh':("包括 Google 在内的第三方供应商会使用 Cookie，根据您以往访问本网站或其他网站的情况投放广告。您可以在 {G} 关闭个性化广告，并在 {A} 或 {E} 拒绝其他供应商的广告。",
      "其余所有测验，包括焦虑、抑郁、听力和视力测验，都只在您的浏览器中计算，答案绝不会发送给我们。"),
}
n=0
for l in sorted(os.listdir('.')):
    p=os.path.join(l,'privacy','index.html')
    if not re.fullmatch('[a-z]{2}',l) or not os.path.isfile(p): continue
    ads,loc=T[l]; ads=ads.format(G=G,A=A,E=E)
    s=io.open(p,encoding='utf8').read()
    if 'adssettings.google.com' in s: continue
    m=re.search(r'(<div class="instruction-card">\s*<p[^>]*>)(.*?)(</p>\s*</div>)',s,re.S)
    parts=re.split(r'(<br><br>\s*)',m.group(2))  # blocks at even idx
    blocks=parts[0::2]; seps=parts[1::2]
    assert len(blocks)==7 and 'AdSense' in blocks[3],l
    blocks[0]=blocks[0].rstrip()+' '+loc
    blocks[3]=blocks[3].rstrip()+' '+ads
    new=''.join(b+(seps[i] if i<len(seps) else '') for i,b in enumerate(blocks))
    s=s[:m.start(2)]+new+s[m.end(2):]
    io.open(p,'w',encoding='utf8',newline='\n').write(s); n+=1
print('patched',n, 'of', len(T))
