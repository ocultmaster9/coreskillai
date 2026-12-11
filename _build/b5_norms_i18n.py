# -*- coding: utf-8 -*-
"""2026-12-11. Big Five: percentile comparison (idempotent).
Comparison group: Open-Source Psychometrics Project, IPIP-FFM-data-8Nov2018
(1,015,341 rows; kept IPC == 1 and all 50 answers 1-5 -> n = 603,322).
Raw trait sums use the same keys as js/tests/big-five.js. Percentile = mid-rank
(% below + half of % equal). Only these summary tables are published.
Usage: python3 _build/b5_norms_i18n.py [path/to/b5_norms.json]
"""
import io, os, re, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.join(HERE, '..'))
NORMS_FILE = '_build/data/b5_norms.json'

# lang: (old last sentence of the FAQ paragraph, new sentence, pct line, note)
S = {
'en': ("This free version does not include population norms.",
 "Each trait also shows how your raw score compares with about 600,000 people who answered the same 50 statements online at the Open-Source Psychometrics Project; they are volunteers, not a representative sample of the population.",
 "Higher than {p}% of the comparison group",
 "Percentages compare your raw score with {n} people who answered the same 50 statements online at the Open-Source Psychometrics Project (2016–2018). They are volunteers, not a representative sample of the population."),
'ro': ("Această versiune gratuită nu include norme de populație.",
 "Fiecare trăsătură arată și cum se compară scorul tău brut cu aproximativ 600.000 de persoane care au răspuns online la aceleași 50 de afirmații în cadrul Open-Source Psychometrics Project; sunt voluntari, nu un eșantion reprezentativ al populației.",
 "Peste {p}% din grupul de comparație",
 "Procentele compară scorul tău brut cu {n} de persoane care au răspuns online la aceleași 50 de afirmații în cadrul Open-Source Psychometrics Project (2016–2018). Sunt voluntari, nu un eșantion reprezentativ al populației."),
'de': ("Diese kostenlose Version enthält keine Bevölkerungsnormen.",
 "Zu jedem Merkmal siehst du außerdem, wie dein Rohwert im Vergleich zu etwa 600.000 Menschen liegt, die dieselben 50 Aussagen online beim Open-Source Psychometrics Project beantwortet haben; es sind Freiwillige, keine repräsentative Stichprobe der Bevölkerung.",
 "Höher als {p} % der Vergleichsgruppe",
 "Die Prozentwerte vergleichen deinen Rohwert mit {n} Menschen, die dieselben 50 Aussagen online beim Open-Source Psychometrics Project beantwortet haben (2016–2018). Es sind Freiwillige, keine repräsentative Stichprobe der Bevölkerung."),
'fr': ("Cette version gratuite ne comporte pas de normes de population.",
 "Chaque trait indique aussi comment votre score brut se situe par rapport à environ 600 000 personnes qui ont répondu en ligne aux mêmes 50 affirmations sur l'Open-Source Psychometrics Project ; ce sont des volontaires, pas un échantillon représentatif de la population.",
 "Plus élevé que {p} % du groupe de comparaison",
 "Les pourcentages comparent votre score brut à {n} personnes qui ont répondu en ligne aux mêmes 50 affirmations sur l'Open-Source Psychometrics Project (2016–2018). Ce sont des volontaires, pas un échantillon représentatif de la population."),
'es': ("Esta versión gratuita no incluye baremos de población.",
 "Cada rasgo muestra además cómo se compara tu puntuación bruta con unas 600.000 personas que respondieron en línea a las mismas 50 afirmaciones en el Open-Source Psychometrics Project; son voluntarios, no una muestra representativa de la población.",
 "Más alto que el {p} % del grupo de comparación",
 "Los porcentajes comparan tu puntuación bruta con {n} personas que respondieron en línea a las mismas 50 afirmaciones en el Open-Source Psychometrics Project (2016–2018). Son voluntarios, no una muestra representativa de la población."),
'pt': ("Esta versão gratuita não inclui normas populacionais.",
 "Cada traço mostra também como a sua pontuação bruta se compara com cerca de 600 000 pessoas que responderam online às mesmas 50 afirmações no Open-Source Psychometrics Project; são voluntários, não uma amostra representativa da população.",
 "Acima de {p}% do grupo de comparação",
 "As percentagens comparam a sua pontuação bruta com {n} pessoas que responderam online às mesmas 50 afirmações no Open-Source Psychometrics Project (2016–2018). São voluntários, não uma amostra representativa da população."),
'it': ("Questa versione gratuita non include norme di popolazione.",
 "Ogni tratto mostra anche come il tuo punteggio grezzo si colloca rispetto a circa 600.000 persone che hanno risposto online alle stesse 50 affermazioni sull'Open-Source Psychometrics Project; sono volontari, non un campione rappresentativo della popolazione.",
 "Più alto del {p}% del gruppo di confronto",
 "Le percentuali confrontano il tuo punteggio grezzo con {n} persone che hanno risposto online alle stesse 50 affermazioni sull'Open-Source Psychometrics Project (2016–2018). Sono volontari, non un campione rappresentativo della popolazione."),
'nl': ("Deze gratis versie bevat geen bevolkingsnormen.",
 "Bij elke eigenschap zie je ook hoe je ruwe score zich verhoudt tot zo'n 600.000 mensen die dezelfde 50 uitspraken online beantwoordden bij het Open-Source Psychometrics Project; het zijn vrijwilligers, geen representatieve steekproef van de bevolking.",
 "Hoger dan {p}% van de vergelijkingsgroep",
 "De percentages vergelijken je ruwe score met {n} mensen die dezelfde 50 uitspraken online beantwoordden bij het Open-Source Psychometrics Project (2016–2018). Het zijn vrijwilligers, geen representatieve steekproef van de bevolking."),
'pl': ("Ta bezpłatna wersja nie zawiera norm populacyjnych.",
 "Przy każdej cesze widać też, jak twój wynik surowy wypada na tle około 600 000 osób, które odpowiedziały online na te same 50 stwierdzeń w ramach Open-Source Psychometrics Project; to ochotnicy, a nie reprezentatywna próba populacji.",
 "Wyżej niż {p}% grupy porównawczej",
 "Procenty porównują twój wynik surowy z {n} osobami, które odpowiedziały online na te same 50 stwierdzeń w ramach Open-Source Psychometrics Project (2016–2018). To ochotnicy, a nie reprezentatywna próba populacji."),
'ru': ("В этой бесплатной версии нет популяционных норм.",
 "Для каждой черты также показано, как ваш сырой балл соотносится примерно с 600 000 людей, ответивших онлайн на те же 50 утверждений в Open-Source Psychometrics Project; это добровольцы, а не репрезентативная выборка населения.",
 "Выше, чем у {p}% группы сравнения",
 "Проценты сравнивают ваш сырой балл с {n} людьми, ответившими онлайн на те же 50 утверждений в Open-Source Psychometrics Project (2016–2018). Это добровольцы, а не репрезентативная выборка населения."),
'uk': ("Ця безкоштовна версія не містить популяційних норм.",
 "Для кожної риси також показано, як ваш сирий бал співвідноситься приблизно з 600 000 людей, які відповіли онлайн на ті самі 50 тверджень в Open-Source Psychometrics Project; це добровольці, а не репрезентативна вибірка населення.",
 "Вище, ніж у {p}% групи порівняння",
 "Відсотки порівнюють ваш сирий бал з {n} людьми, які відповіли онлайн на ті самі 50 тверджень в Open-Source Psychometrics Project (2016–2018). Це добровольці, а не репрезентативна вибірка населення."),
'tr': ("Bu ücretsiz sürümde nüfus normları yoktur.",
 "Her özellik, ham puanınızın Open-Source Psychometrics Project'te aynı 50 ifadeyi çevrim içi yanıtlayan yaklaşık 600.000 kişiyle nasıl karşılaştırıldığını da gösterir; bunlar gönüllülerdir, nüfusu temsil eden bir örneklem değildir.",
 "Karşılaştırma grubuna göre yüzdelik dilim: {p}",
 "Yüzdeler ham puanınızı, Open-Source Psychometrics Project'te aynı 50 ifadeyi çevrim içi yanıtlayan {n} kişiyle karşılaştırır (2016–2018). Bunlar gönüllülerdir, nüfusu temsil eden bir örneklem değildir."),
'bg': ("Тази безплатна версия не включва популационни норми.",
 "За всяка черта се показва и как суровият ви резултат се сравнява с около 600 000 души, отговорили онлайн на същите 50 твърдения в Open-Source Psychometrics Project; това са доброволци, а не представителна извадка от населението.",
 "По-високо от {p}% от групата за сравнение",
 "Процентите сравняват суровия ви резултат с {n} души, отговорили онлайн на същите 50 твърдения в Open-Source Psychometrics Project (2016–2018). Това са доброволци, а не представителна извадка от населението."),
'cs': ("Tato bezplatná verze populační normy neobsahuje.",
 "U každého rysu se také ukáže, jak si váš hrubý skór stojí ve srovnání s asi 600 000 lidmi, kteří online odpověděli na stejných 50 výroků v rámci Open-Source Psychometrics Project; jsou to dobrovolníci, ne reprezentativní vzorek populace.",
 "Výš než {p} % srovnávací skupiny",
 "Procenta srovnávají váš hrubý skór s {n} lidmi, kteří online odpověděli na stejných 50 výroků v rámci Open-Source Psychometrics Project (2016–2018). Jsou to dobrovolníci, ne reprezentativní vzorek populace."),
'sk': ("Táto bezplatná verzia populačné normy neobsahuje.",
 "Pri každej črte sa tiež ukáže, ako si váš hrubý skór stojí v porovnaní s asi 600 000 ľuďmi, ktorí online odpovedali na rovnakých 50 výrokov v rámci Open-Source Psychometrics Project; sú to dobrovoľníci, nie reprezentatívna vzorka populácie.",
 "Vyššie ako {p} % porovnávacej skupiny",
 "Percentá porovnávajú váš hrubý skór s {n} ľuďmi, ktorí online odpovedali na rovnakých 50 výrokov v rámci Open-Source Psychometrics Project (2016–2018). Sú to dobrovoľníci, nie reprezentatívna vzorka populácie."),
'hr': ("Ova besplatna inačica ne uključuje populacijske norme.",
 "Uz svaku osobinu vidi se i kako se vaš sirovi rezultat uspoređuje s oko 600 000 ljudi koji su online odgovorili na istih 50 tvrdnji u sklopu Open-Source Psychometrics Projecta; to su dobrovoljci, a ne reprezentativni uzorak populacije.",
 "Više od {p} % usporedne skupine",
 "Postoci uspoređuju vaš sirovi rezultat s {n} ljudi koji su online odgovorili na istih 50 tvrdnji u sklopu Open-Source Psychometrics Projecta (2016.–2018.). To su dobrovoljci, a ne reprezentativni uzorak populacije."),
'sr': ("Ова бесплатна верзија не садржи популационе норме.",
 "Уз сваку особину види се и како се ваш сирови резултат пореди са око 600.000 људи који су онлајн одговорили на истих 50 тврдњи у оквиру Open-Source Psychometrics Project; то су добровољци, а не репрезентативни узорак популације.",
 "Више од {p}% групе за поређење",
 "Проценти пореде ваш сирови резултат са {n} људи који су онлајн одговорили на истих 50 тврдњи у оквиру Open-Source Psychometrics Project (2016–2018). То су добровољци, а не репрезентативни узорак популације."),
'sl': ("Ta brezplačna različica ne vsebuje populacijskih norm.",
 "Pri vsaki lastnosti je prikazano tudi, kako se vaš surovi rezultat primerja s približno 600.000 ljudmi, ki so na spletu odgovorili na istih 50 trditev v okviru Open-Source Psychometrics Project; to so prostovoljci, ne reprezentativni vzorec prebivalstva.",
 "Višje od {p} % primerjalne skupine",
 "Odstotki primerjajo vaš surovi rezultat z {n} ljudmi, ki so na spletu odgovorili na istih 50 trditev v okviru Open-Source Psychometrics Project (2016–2018). To so prostovoljci, ne reprezentativni vzorec prebivalstva."),
'mk': ("Оваа бесплатна верзија не содржи популациски норми.",
 "Кај секоја особина се гледа и како вашиот суров резултат се споредува со околу 600.000 луѓе што онлајн одговориле на истите 50 тврдења во Open-Source Psychometrics Project; тоа се доброволци, а не репрезентативен примерок од населението.",
 "Повисоко од {p}% од групата за споредба",
 "Процентите го споредуваат вашиот суров резултат со {n} луѓе што онлајн одговориле на истите 50 тврдења во Open-Source Psychometrics Project (2016–2018). Тоа се доброволци, а не репрезентативен примерок од населението."),
'el': ("Αυτή η δωρεάν έκδοση δεν περιλαμβάνει πληθυσμιακές νόρμες.",
 "Κάθε χαρακτηριστικό δείχνει επίσης πώς συγκρίνεται η ακατέργαστη βαθμολογία σας με περίπου 600.000 άτομα που απάντησαν διαδικτυακά στις ίδιες 50 δηλώσεις στο Open-Source Psychometrics Project· είναι εθελοντές, όχι αντιπροσωπευτικό δείγμα του πληθυσμού.",
 "Υψηλότερα από το {p}% της ομάδας σύγκρισης",
 "Τα ποσοστά συγκρίνουν την ακατέργαστη βαθμολογία σας με {n} άτομα που απάντησαν διαδικτυακά στις ίδιες 50 δηλώσεις στο Open-Source Psychometrics Project (2016–2018). Είναι εθελοντές, όχι αντιπροσωπευτικό δείγμα του πληθυσμού."),
'hu': ("Ez az ingyenes változat nem tartalmaz népességi normákat.",
 "Minden vonásnál az is látható, hogyan viszonyul a nyers pontszáma ahhoz a nagyjából 600 000 emberhez, akik online ugyanarra az 50 állításra válaszoltak az Open-Source Psychometrics Project oldalán; ők önkéntesek, nem a népesség reprezentatív mintája.",
 "Az összehasonlító csoport {p}%-ánál magasabb",
 "A százalékok a nyers pontszámát {n} emberrel vetik össze, akik online ugyanarra az 50 állításra válaszoltak az Open-Source Psychometrics Project oldalán (2016–2018). Ők önkéntesek, nem a népesség reprezentatív mintája."),
'lt': ("Šioje nemokamoje versijoje populiacijos normų nėra.",
 "Prie kiekvieno bruožo taip pat matyti, kaip jūsų neapdorotas balas atrodo palyginti su maždaug 600 000 žmonių, internetu atsakiusių į tuos pačius 50 teiginių Open-Source Psychometrics Project svetainėje; tai savanoriai, o ne reprezentatyvi gyventojų imtis.",
 "Daugiau nei {p} % palyginamosios grupės",
 "Procentai lygina jūsų neapdorotą balą su {n} žmonių, internetu atsakiusių į tuos pačius 50 teiginių Open-Source Psychometrics Project svetainėje (2016–2018). Tai savanoriai, o ne reprezentatyvi gyventojų imtis."),
'lv': ("Šajā bezmaksas versijā populācijas normu nav.",
 "Pie katras iezīmes redzams arī, kā jūsu neapstrādātais rezultāts izskatās salīdzinājumā ar aptuveni 600 000 cilvēku, kas tiešsaistē atbildēja uz tiem pašiem 50 apgalvojumiem Open-Source Psychometrics Project vietnē; tie ir brīvprātīgie, nevis reprezentatīva iedzīvotāju izlase.",
 "Augstāk nekā {p}% salīdzinājuma grupas",
 "Procenti salīdzina jūsu neapstrādāto rezultātu ar {n} cilvēkiem, kas tiešsaistē atbildēja uz tiem pašiem 50 apgalvojumiem Open-Source Psychometrics Project vietnē (2016–2018). Tie ir brīvprātīgie, nevis reprezentatīva iedzīvotāju izlase."),
'et': ("See tasuta versioon rahvastikunorme ei sisalda.",
 "Iga omaduse juures on näha ka, kuidas sinu toorskoor võrdub umbes 600 000 inimesega, kes vastasid samadele 50 väitele veebis Open-Source Psychometrics Projecti lehel; nad on vabatahtlikud, mitte rahvastiku esinduslik valim.",
 "Kõrgem kui {p}% võrdlusrühmast",
 "Protsendid võrdlevad sinu toorskoori {n} inimesega, kes vastasid samadele 50 väitele veebis Open-Source Psychometrics Projecti lehel (2016–2018). Nad on vabatahtlikud, mitte rahvastiku esinduslik valim."),
'fi': ("Tähän maksuttomaan versioon ei sisälly väestönormeja.",
 "Jokaisen piirteen kohdalla näet myös, miten raakapistemääräsi vertautuu noin 600 000 ihmiseen, jotka vastasivat samoihin 50 väittämään verkossa Open-Source Psychometrics Projectissa; he ovat vapaaehtoisia, eivät väestöä edustava otos.",
 "Korkeampi kuin {p} % vertailuryhmästä",
 "Prosentit vertaavat raakapistemäärääsi {n} ihmiseen, jotka vastasivat samoihin 50 väittämään verkossa Open-Source Psychometrics Projectissa (2016–2018). He ovat vapaaehtoisia, eivät väestöä edustava otos."),
'sv': ("Den här kostnadsfria versionen har inga befolkningsnormer.",
 "Varje drag visar också hur din råpoäng står sig mot omkring 600 000 personer som besvarade samma 50 påståenden online hos Open-Source Psychometrics Project; de är frivilliga, inte ett representativt urval av befolkningen.",
 "Högre än {p} % av jämförelsegruppen",
 "Procenten jämför din råpoäng med {n} personer som besvarade samma 50 påståenden online hos Open-Source Psychometrics Project (2016–2018). De är frivilliga, inte ett representativt urval av befolkningen."),
'da': ("Denne gratis version har ingen befolkningsnormer.",
 "Hvert træk viser også, hvordan din råscore ligger i forhold til omkring 600.000 mennesker, der besvarede de samme 50 udsagn online hos Open-Source Psychometrics Project; de er frivillige, ikke en repræsentativ stikprøve af befolkningen.",
 "Højere end {p} % af sammenligningsgruppen",
 "Procenterne sammenligner din råscore med {n} mennesker, der besvarede de samme 50 udsagn online hos Open-Source Psychometrics Project (2016–2018). De er frivillige, ikke en repræsentativ stikprøve af befolkningen."),
'no': ("Denne gratisversjonen har ingen befolkningsnormer.",
 "Hvert trekk viser også hvordan råskåren din ligger sammenlignet med omtrent 600 000 personer som besvarte de samme 50 påstandene på nett hos Open-Source Psychometrics Project; de er frivillige, ikke et representativt utvalg av befolkningen.",
 "Høyere enn {p} % av sammenligningsgruppen",
 "Prosentene sammenligner råskåren din med {n} personer som besvarte de samme 50 påstandene på nett hos Open-Source Psychometrics Project (2016–2018). De er frivillige, ikke et representativt utvalg av befolkningen."),
'id': ("Versi gratis ini tidak menyertakan norma populasi.",
 "Setiap sifat juga menunjukkan bagaimana skor mentah Anda dibandingkan dengan sekitar 600.000 orang yang menjawab 50 pernyataan yang sama secara daring di Open-Source Psychometrics Project; mereka sukarelawan, bukan sampel representatif dari populasi.",
 "Lebih tinggi dari {p}% kelompok pembanding",
 "Persentase membandingkan skor mentah Anda dengan {n} orang yang menjawab 50 pernyataan yang sama secara daring di Open-Source Psychometrics Project (2016–2018). Mereka sukarelawan, bukan sampel representatif dari populasi."),
'ms': ("Versi percuma ini tidak termasuk norma populasi.",
 "Setiap sifat juga menunjukkan bagaimana skor mentah anda berbanding dengan kira-kira 600,000 orang yang menjawab 50 pernyataan yang sama dalam talian di Open-Source Psychometrics Project; mereka sukarelawan, bukan sampel yang mewakili populasi.",
 "Lebih tinggi daripada {p}% kumpulan perbandingan",
 "Peratusan membandingkan skor mentah anda dengan {n} orang yang menjawab 50 pernyataan yang sama dalam talian di Open-Source Psychometrics Project (2016–2018). Mereka sukarelawan, bukan sampel yang mewakili populasi."),
'tl': ("Walang kasamang norm ng populasyon ang libreng bersiyong ito.",
 "Ipinapakita rin ng bawat katangian kung paano maihahambing ang raw score mo sa humigit-kumulang 600,000 taong sumagot online sa parehong 50 pahayag sa Open-Source Psychometrics Project; mga boluntaryo sila, hindi kinatawang sample ng populasyon.",
 "Mas mataas kaysa {p}% ng pangkat ng paghahambing",
 "Inihahambing ng mga porsiyento ang raw score mo sa {n} taong sumagot online sa parehong 50 pahayag sa Open-Source Psychometrics Project (2016–2018). Mga boluntaryo sila, hindi kinatawang sample ng populasyon."),
'vi': ("Phiên bản miễn phí này không bao gồm chuẩn dân số.",
 "Mỗi đặc điểm cũng cho thấy điểm thô của bạn so với khoảng 600.000 người đã trả lời trực tuyến cùng 50 câu này tại Open-Source Psychometrics Project; họ là tình nguyện viên, không phải mẫu đại diện cho dân số.",
 "Cao hơn {p}% nhóm so sánh",
 "Tỷ lệ phần trăm so sánh điểm thô của bạn với {n} người đã trả lời trực tuyến cùng 50 câu này tại Open-Source Psychometrics Project (2016–2018). Họ là tình nguyện viên, không phải mẫu đại diện cho dân số."),
'af': ("Hierdie gratis weergawe sluit nie bevolkingsnorme in nie.",
 "Elke eienskap wys ook hoe jou rou telling vergelyk met sowat 600 000 mense wat dieselfde 50 stellings aanlyn by die Open-Source Psychometrics Project beantwoord het; hulle is vrywilligers, nie 'n verteenwoordigende steekproef van die bevolking nie.",
 "Hoër as {p}% van die vergelykingsgroep",
 "Die persentasies vergelyk jou rou telling met {n} mense wat dieselfde 50 stellings aanlyn by die Open-Source Psychometrics Project beantwoord het (2016–2018). Hulle is vrywilligers, nie 'n verteenwoordigende steekproef van die bevolking nie."),
'sq': ("Ky version falas nuk përfshin norma të popullsisë.",
 "Çdo tipar tregon gjithashtu si krahasohet rezultati juaj i papërpunuar me rreth 600 000 njerëz që iu përgjigjën online të njëjtave 50 pohime në Open-Source Psychometrics Project; janë vullnetarë, jo një kampion përfaqësues i popullsisë.",
 "Më lart se {p}% e grupit krahasues",
 "Përqindjet krahasojnë rezultatin tuaj të papërpunuar me {n} njerëz që iu përgjigjën online të njëjtave 50 pohime në Open-Source Psychometrics Project (2016–2018). Janë vullnetarë, jo një kampion përfaqësues i popullsisë."),
'sw': ("Toleo hili la bure halina viwango vya idadi ya watu.",
 "Kila sifa pia inaonyesha jinsi alama yako ghafi inavyolinganishwa na takriban watu 600,000 waliojibu mtandaoni kauli zilezile 50 katika Open-Source Psychometrics Project; ni watu wa kujitolea, si sampuli inayowakilisha idadi ya watu.",
 "Juu kuliko {p}% ya kundi la ulinganisho",
 "Asilimia zinalinganisha alama yako ghafi na watu {n} waliojibu mtandaoni kauli zilezile 50 katika Open-Source Psychometrics Project (2016–2018). Ni watu wa kujitolea, si sampuli inayowakilisha idadi ya watu."),
'ar': ("وهذه النسخة المجانية لا تتضمن معايير سكانية.",
 "وتُظهر كل سمة أيضًا كيف تقارن درجتك الخام بنحو 600,000 شخص أجابوا عبر الإنترنت عن العبارات الخمسين نفسها في مشروع Open-Source Psychometrics Project؛ وهم متطوعون، لا عيّنة ممثِّلة للسكان.",
 "أعلى من {p}% من مجموعة المقارنة",
 "تقارن النسب المئوية درجتك الخام بـ{n} شخصًا أجابوا عبر الإنترنت عن العبارات الخمسين نفسها في مشروع Open-Source Psychometrics Project (2016–2018). وهم متطوعون، لا عيّنة ممثِّلة للسكان."),
'he': ("הגרסה החינמית הזאת אינה כוללת נורמות אוכלוסייה.",
 "לכל תכונה מוצג גם כיצד הציון הגולמי שלך משתווה לכ-600,000 אנשים שענו באינטרנט על אותן 50 הצהרות ב-Open-Source Psychometrics Project; הם מתנדבים, לא מדגם מייצג של האוכלוסייה.",
 "גבוה מ-{p}% מקבוצת ההשוואה",
 "האחוזים משווים את הציון הגולמי שלך ל-{n} אנשים שענו באינטרנט על אותן 50 הצהרות ב-Open-Source Psychometrics Project (2016–2018). הם מתנדבים, לא מדגם מייצג של האוכלוסייה."),
'fa': ("این نسخهٔ رایگان هنجارهای جمعیتی ندارد.",
 "هر ویژگی همچنین نشان می‌دهد نمرهٔ خام شما در مقایسه با حدود ۶۰۰٬۰۰۰ نفر که به همین ۵۰ گزاره به‌صورت آنلاین در Open-Source Psychometrics Project پاسخ داده‌اند، کجا قرار می‌گیرد؛ آن‌ها داوطلب‌اند، نه نمونه‌ای معرف جمعیت.",
 "بالاتر از {p}٪ گروه مقایسه",
 "این درصدها نمرهٔ خام شما را با {n} نفر مقایسه می‌کنند که به همین ۵۰ گزاره به‌صورت آنلاین در Open-Source Psychometrics Project پاسخ داده‌اند (۲۰۱۶–۲۰۱۸). آن‌ها داوطلب‌اند، نه نمونه‌ای معرف جمعیت."),
'hi': ("इस निःशुल्क संस्करण में जनसंख्या मानक शामिल नहीं हैं।",
 "हर गुण यह भी दिखाता है कि आपका कच्चा स्कोर उन लगभग 6,00,000 लोगों की तुलना में कहाँ है, जिन्होंने Open-Source Psychometrics Project पर यही 50 कथन ऑनलाइन भरे; वे स्वयंसेवक हैं, जनसंख्या का प्रतिनिधि नमूना नहीं।",
 "तुलना समूह के {p}% से अधिक",
 "प्रतिशत आपके कच्चे स्कोर की तुलना उन {n} लोगों से करते हैं, जिन्होंने Open-Source Psychometrics Project पर यही 50 कथन ऑनलाइन भरे (2016–2018)। वे स्वयंसेवक हैं, जनसंख्या का प्रतिनिधि नमूना नहीं।"),
'ja': ("この無料版には母集団の規準は含まれていません。",
 "各特性では、Open-Source Psychometrics Projectで同じ50の文章にオンラインで回答した約60万人と比べて、あなたの素点がどの位置にあるかも表示します。回答者は自発的な参加者で、母集団を代表する標本ではありません。",
 "比較グループの{p}%より高い",
 "パーセントは、Open-Source Psychometrics Projectで同じ50の文章にオンラインで回答した{n}人とあなたの素点を比べたものです（2016〜2018年）。回答者は自発的な参加者で、母集団を代表する標本ではありません。"),
'ko': ("이 무료 버전에는 인구 규준이 들어 있지 않습니다.",
 "각 특성에는 Open-Source Psychometrics Project에서 같은 50개 문항에 온라인으로 응답한 약 60만 명과 비교해 원점수가 어디쯤인지도 표시됩니다. 응답자는 자원 참여자이며 인구를 대표하는 표본이 아닙니다.",
 "비교 집단의 {p}%보다 높음",
 "백분율은 Open-Source Psychometrics Project에서 같은 50개 문항에 온라인으로 응답한 {n}명과 원점수를 비교한 것입니다(2016–2018년). 응답자는 자원 참여자이며 인구를 대표하는 표본이 아닙니다."),
'zh': ("这个免费版本不包含人群常模。",
 "每项特质还会显示你的原始分与在 Open-Source Psychometrics Project 网站上在线回答同样 50 道题的约 60 万人相比处于什么位置；他们是自愿参与者，并非人群的代表性样本。",
 "高于比较组中 {p}% 的人",
 "百分比将你的原始分与在 Open-Source Psychometrics Project 网站上在线回答同样 50 道题的 {n} 人进行比较（2016–2018 年）。他们是自愿参与者，并非人群的代表性样本。"),
'th': ("ฉบับฟรีนี้ไม่มีเกณฑ์ปกติของประชากร",
 "แต่ละลักษณะยังแสดงว่าคะแนนดิบของคุณอยู่ตรงไหนเมื่อเทียบกับผู้คนราว 600,000 คนที่ตอบข้อความ 50 ข้อเดียวกันทางออนไลน์ใน Open-Source Psychometrics Project พวกเขาเป็นอาสาสมัคร ไม่ใช่กลุ่มตัวอย่างที่เป็นตัวแทนประชากร",
 "สูงกว่า {p}% ของกลุ่มเปรียบเทียบ",
 "เปอร์เซ็นต์เปรียบเทียบคะแนนดิบของคุณกับผู้คน {n} คนที่ตอบข้อความ 50 ข้อเดียวกันทางออนไลน์ใน Open-Source Psychometrics Project (2016–2018) พวกเขาเป็นอาสาสมัคร ไม่ใช่กลุ่มตัวอย่างที่เป็นตัวแทนประชากร"),
}
SRC = ('<li>Open-Source Psychometrics Project (2018). <em>Answers to the IPIP Big Five Factor Markers</em> '
       '[data set, IPIP-FFM-data-8Nov2018]. https://openpsychometrics.org/_rawdata/</li>')

def js_str(s): return '"%s"' % s.replace('\\', '\\\\').replace('"', '\\"')

def set_keys(lang, kv):
    f = 'js/i18n/%s.js' % lang; s = io.open(f, encoding='utf-8').read(); o = s
    for k, v in kv:
        line = '    %s:%s,' % (k, js_str(v))
        pat = re.compile(r'(?m)^\s*%s\s*:\s*"(?:[^"\\]|\\.)*"\s*,?\s*$' % k)
        if pat.search(s): s = pat.sub(lambda m: line, s, count=1)
        else: i = s.rindex('\n};'); s = s[:i] + '\n' + line + s[i:]
    if s != o: io.open(f, 'w', encoding='utf-8', newline='\n').write(s)

def fix_article(lang, old, new):
    f = '_build/content/%s/big-five.html' % lang; s = io.open(f, encoding='utf-8').read(); o = s
    if new.strip() not in s:
        assert s.count(old) == 1, (lang, s.count(old))
        s = s.replace(old, new.strip(), 1)
    if SRC not in s:
        i = s.rindex('</ul>'); s = s[:i] + SRC + '\n' + s[i:]
    if s != o: io.open(f, 'w', encoding='utf-8', newline='\n').write(s)

JS_OLD = """      <p style="font-size:.78rem;color:var(--text-2);margin-top:6px;line-height:1.5">${desc}</p>
    </div>`;
  }).join('');"""
JS_NEW = """      <p style="font-size:.78rem;color:var(--text-2);margin-top:6px;line-height:1.5">${desc}</p>
      <p style="font-size:.85rem;color:var(--text-1);margin-top:4px;font-weight:600">${_t('b5_pct_line','Higher than {p}% of the comparison group').replace('{p}',normPct(t,raw[t]))}</p>
    </div>`;
  }).join('');"""
JS_OLD2 = """  <div class="trait-bars">${bars}</div>"""
JS_NEW2 = """  <div class="trait-bars">${bars}</div>
  <p style="font-size:.78rem;color:var(--text-2);margin-top:12px;line-height:1.5">${_t('b5_norm_note','Percentages compare your raw score with {n} people who answered the same 50 statements online at the Open-Source Psychometrics Project (2016–2018). They are volunteers, not a representative sample of the population.').replace('{n}',B5_NORMS.n.toLocaleString(window.I18n?.lang||'en'))}</p>"""

def patch_js(norms):
    f = 'js/tests/big-five.js'; s = io.open(f, encoding='utf-8').read(); o = s
    tab = {t: [norms[t]['pct'][str(r)] for r in range(10, 51)] for t in 'EACNO'}
    block = ('// Comparison group: Open-Source Psychometrics Project, IPIP-FFM-data-8Nov2018,\n'
             '// IPC==1 and all 50 answers present. Mid-rank percentile per raw sum 10..50.\n'
             '// Built by _build/b5_norms_i18n.py from _build/data/b5_norms.json.\n'
             'const B5_NORMS=%s;\n'
             'function normPct(t,raw){const p=B5_NORMS[t][raw-10];return Math.max(1,Math.min(99,Math.round(p)));}\n'
             % json.dumps({'n': norms['n'], **tab}, separators=(',', ':')))
    s = re.sub(r'// Comparison group: Open-Source.*?function normPct\(t,raw\)\{[^\n]*\n', '', s, flags=re.S)
    anchor = 'function pct(raw){'
    assert s.count(anchor) == 1
    s = s.replace(anchor, block + anchor, 1)
    if JS_NEW not in s: assert s.count(JS_OLD) == 1; s = s.replace(JS_OLD, JS_NEW, 1)
    if JS_NEW2 not in s: assert s.count(JS_OLD2) == 1; s = s.replace(JS_OLD2, JS_NEW2, 1)
    if s != o: io.open(f, 'w', encoding='utf-8', newline='\n').write(s)

if __name__ == '__main__':
    os.makedirs('_build/data', exist_ok=True)
    if len(sys.argv) > 1:
        io.open(NORMS_FILE, 'w', encoding='utf-8').write(io.open(sys.argv[1], encoding='utf-8').read())
    norms = json.load(io.open(NORMS_FILE, encoding='utf-8'))
    langs = sorted(f[:-3] for f in os.listdir('js/i18n') if f.endswith('.js'))
    assert sorted(S) == langs, set(langs) ^ set(S)
    patch_js(norms)
    for l in langs:
        old, new, line, note = S[l]
        set_keys(l, [('b5_pct_line', line), ('b5_norm_note', note)])
        fix_article(l, old, new)
    print('done, n =', norms['n'])
