# -*- coding: utf-8 -*-
"""2026-12-11. Working memory: backward digit span + honest result (idempotent).
* The result printed 'Better than X% of people' from a table the code called
  'WAIS-IV normative data'. WAIS norms are not public, the presentation differs
  (all digits shown for 3 s vs read aloud at 1/s) and our own guide page says the
  bands 'are not norms'. The percentile pill, percentile tile, bell curve and
  'Global Avg 7' tile are removed; bands are labelled as approximate.
* New backward mode (repeat in reverse): typical adult backward span is about
  4-5 (guide page /digit-span-norms/), so it gets its own bands.
"""
import io, os, re
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
K = ['mem_mode_fwd','mem_mode_bwd','mem_type_bwd','mem_res_b_high','mem_res_b_mid','mem_res_b_low','mem_band_note','mem_typical']
S = {
'en': ["Forward: repeat in the same order","Backward: repeat in reverse order","Type the sequence in reverse order:",
 "A backward span of {n} digits is well above the typical adult range of about 4 to 5.",
 "A backward span of {n} digits is within the typical adult range of about 4 to 5.",
 "A backward span of {n} is below the typical adult range of about 4 to 5. Reversing digits is harder when you are tired or distracted, so try again when rested.",
 "These bands are approximate ranges from published research, not norms collected from this test.","Typical adult range"],
'ro': ["Înainte: repetă în aceeași ordine","Invers: repetă în ordine inversă","Scrie secvența în ordine inversă:",
 "O capacitate inversă de {n} cifre este mult peste intervalul tipic al adulților, de aproximativ 4–5.",
 "O capacitate inversă de {n} cifre se încadrează în intervalul tipic al adulților, de aproximativ 4–5.",
 "O capacitate inversă de {n} este sub intervalul tipic al adulților, de aproximativ 4–5. Inversarea cifrelor e mai grea când ești obosit sau distras, așa că reîncearcă odihnit.",
 "Aceste intervale sunt aproximative, preluate din cercetări publicate, nu norme culese cu acest test.","Interval tipic la adulți"],
'de': ["Vorwärts: in derselben Reihenfolge wiederholen","Rückwärts: in umgekehrter Reihenfolge wiederholen","Gib die Folge in umgekehrter Reihenfolge ein:",
 "Eine Rückwärtsspanne von {n} Ziffern liegt deutlich über dem typischen Bereich Erwachsener von etwa 4 bis 5.",
 "Eine Rückwärtsspanne von {n} Ziffern liegt im typischen Bereich Erwachsener von etwa 4 bis 5.",
 "Eine Rückwärtsspanne von {n} liegt unter dem typischen Bereich Erwachsener von etwa 4 bis 5. Ziffern umzukehren fällt bei Müdigkeit oder Ablenkung schwerer, versuch es ausgeruht noch einmal.",
 "Diese Bereiche sind ungefähre Werte aus veröffentlichter Forschung, keine mit diesem Test erhobenen Normen.","Typischer Bereich bei Erwachsenen"],
'fr': ["Endroit : répéter dans le même ordre","Envers : répéter dans l'ordre inverse","Tapez la séquence dans l'ordre inverse :",
 "Un empan envers de {n} chiffres est nettement au-dessus de la fourchette habituelle chez l'adulte, d'environ 4 à 5.",
 "Un empan envers de {n} chiffres se situe dans la fourchette habituelle chez l'adulte, d'environ 4 à 5.",
 "Un empan envers de {n} est en dessous de la fourchette habituelle chez l'adulte, d'environ 4 à 5. Inverser des chiffres est plus difficile quand on est fatigué ou distrait ; réessayez reposé.",
 "Ces fourchettes sont des repères approximatifs tirés de recherches publiées, pas des normes établies avec ce test.","Fourchette habituelle chez l'adulte"],
'es': ["Directo: repite en el mismo orden","Inverso: repite en orden inverso","Escribe la secuencia en orden inverso:",
 "Un span inverso de {n} dígitos está muy por encima del rango típico en adultos, de unos 4 a 5.",
 "Un span inverso de {n} dígitos está dentro del rango típico en adultos, de unos 4 a 5.",
 "Un span inverso de {n} está por debajo del rango típico en adultos, de unos 4 a 5. Invertir dígitos cuesta más con cansancio o distracción; vuelve a intentarlo descansado.",
 "Estos rangos son aproximados, tomados de investigaciones publicadas, no normas obtenidas con este test.","Rango típico en adultos"],
'pt': ["Direto: repita na mesma ordem","Inverso: repita na ordem inversa","Escreva a sequência na ordem inversa:",
 "Uma amplitude inversa de {n} dígitos está bem acima da faixa típica em adultos, de cerca de 4 a 5.",
 "Uma amplitude inversa de {n} dígitos está dentro da faixa típica em adultos, de cerca de 4 a 5.",
 "Uma amplitude inversa de {n} está abaixo da faixa típica em adultos, de cerca de 4 a 5. Inverter dígitos custa mais com cansaço ou distração; tente de novo descansado.",
 "Estas faixas são aproximadas, retiradas de investigação publicada, não normas recolhidas com este teste.","Faixa típica em adultos"],
'it': ["In avanti: ripeti nello stesso ordine","All'indietro: ripeti in ordine inverso","Scrivi la sequenza in ordine inverso:",
 "Uno span all'indietro di {n} cifre è ben sopra l'intervallo tipico degli adulti, di circa 4–5.",
 "Uno span all'indietro di {n} cifre rientra nell'intervallo tipico degli adulti, di circa 4–5.",
 "Uno span all'indietro di {n} è sotto l'intervallo tipico degli adulti, di circa 4–5. Invertire le cifre è più difficile se sei stanco o distratto; riprova riposato.",
 "Questi intervalli sono indicativi, tratti da ricerche pubblicate, non norme raccolte con questo test.","Intervallo tipico negli adulti"],
'nl': ["Voorwaarts: herhaal in dezelfde volgorde","Achterwaarts: herhaal in omgekeerde volgorde","Typ de reeks in omgekeerde volgorde:",
 "Een achterwaartse span van {n} cijfers ligt ruim boven het gebruikelijke bereik bij volwassenen van ongeveer 4 tot 5.",
 "Een achterwaartse span van {n} cijfers valt binnen het gebruikelijke bereik bij volwassenen van ongeveer 4 tot 5.",
 "Een achterwaartse span van {n} ligt onder het gebruikelijke bereik bij volwassenen van ongeveer 4 tot 5. Cijfers omdraaien is lastiger als je moe of afgeleid bent; probeer het uitgerust opnieuw.",
 "Deze bereiken zijn bij benadering, ontleend aan gepubliceerd onderzoek, geen normen verzameld met deze test.","Gebruikelijk bereik bij volwassenen"],
'pl': ["Wprost: powtórz w tej samej kolejności","Wspak: powtórz w odwrotnej kolejności","Wpisz ciąg w odwrotnej kolejności:",
 "Zakres wspak {n} cyfr jest wyraźnie powyżej typowego zakresu u dorosłych, około 4–5.",
 "Zakres wspak {n} cyfr mieści się w typowym zakresie u dorosłych, około 4–5.",
 "Zakres wspak {n} jest poniżej typowego zakresu u dorosłych, około 4–5. Odwracanie cyfr jest trudniejsze w zmęczeniu lub rozproszeniu; spróbuj ponownie wypoczęty.",
 "Te przedziały są przybliżone, zaczerpnięte z opublikowanych badań, a nie normy zebrane tym testem.","Typowy zakres u dorosłych"],
'ru': ["Прямой: повторите в том же порядке","Обратный: повторите в обратном порядке","Введите последовательность в обратном порядке:",
 "Обратный объём {n} цифр заметно выше типичного для взрослых диапазона — около 4–5.",
 "Обратный объём {n} цифр в пределах типичного для взрослых диапазона — около 4–5.",
 "Обратный объём {n} ниже типичного для взрослых диапазона — около 4–5. Переставлять цифры труднее при усталости или отвлечении; попробуйте снова, отдохнув.",
 "Эти диапазоны приблизительные, взяты из опубликованных исследований, а не нормы, собранные этим тестом.","Типичный диапазон у взрослых"],
'uk': ["Прямий: повторіть у тому самому порядку","Зворотний: повторіть у зворотному порядку","Введіть послідовність у зворотному порядку:",
 "Зворотний обсяг {n} цифр помітно вищий за типовий для дорослих діапазон — близько 4–5.",
 "Зворотний обсяг {n} цифр у межах типового для дорослих діапазону — близько 4–5.",
 "Зворотний обсяг {n} нижчий за типовий для дорослих діапазон — близько 4–5. Перевертати цифри важче, коли ви втомлені чи відволікаєтеся; спробуйте знову, відпочивши.",
 "Ці діапазони приблизні, взяті з опублікованих досліджень, а не норми, зібрані цим тестом.","Типовий діапазон у дорослих"],
'tr': ["İleri: aynı sırayla tekrarla","Geri: ters sırayla tekrarla","Diziyi ters sırayla yaz:",
 "{n} rakamlık geri sayı uzamı, yetişkinlerdeki yaklaşık 4–5'lik tipik aralığın belirgin şekilde üzerinde.",
 "{n} rakamlık geri sayı uzamı, yetişkinlerdeki yaklaşık 4–5'lik tipik aralığın içinde.",
 "{n} rakamlık geri sayı uzamı, yetişkinlerdeki yaklaşık 4–5'lik tipik aralığın altında. Yorgun ya da dalgınken rakamları ters çevirmek zorlaşır; dinlenince yeniden dene.",
 "Bu aralıklar yayımlanmış araştırmalardan alınan yaklaşık değerlerdir, bu testle toplanmış normlar değildir.","Yetişkinlerde tipik aralık"],
'bg': ["Напред: повторете в същия ред","Назад: повторете в обратен ред","Въведете поредицата в обратен ред:",
 "Обратен обхват от {n} цифри е доста над типичния за възрастни диапазон от около 4–5.",
 "Обратен обхват от {n} цифри е в типичния за възрастни диапазон от около 4–5.",
 "Обратен обхват от {n} е под типичния за възрастни диапазон от около 4–5. Обръщането на цифри е по-трудно при умора или разсейване; опитайте отново отпочинали.",
 "Тези диапазони са приблизителни, взети от публикувани изследвания, а не норми, събрани с този тест.","Типичен диапазон при възрастни"],
'cs': ["Dopředu: zopakujte ve stejném pořadí","Pozpátku: zopakujte v obráceném pořadí","Napište řadu v obráceném pořadí:",
 "Rozsah pozpátku {n} číslic je výrazně nad typickým rozmezím dospělých, asi 4–5.",
 "Rozsah pozpátku {n} číslic je v typickém rozmezí dospělých, asi 4–5.",
 "Rozsah pozpátku {n} je pod typickým rozmezím dospělých, asi 4–5. Obracet číslice je těžší při únavě či rozptýlení; zkuste to znovu odpočatí.",
 "Tato pásma jsou přibližná, převzatá z publikovaného výzkumu, nejde o normy získané tímto testem.","Typické rozmezí u dospělých"],
'sk': ["Dopredu: zopakujte v rovnakom poradí","Odzadu: zopakujte v obrátenom poradí","Napíšte rad v obrátenom poradí:",
 "Rozsah odzadu {n} číslic je výrazne nad typickým rozpätím dospelých, asi 4–5.",
 "Rozsah odzadu {n} číslic je v typickom rozpätí dospelých, asi 4–5.",
 "Rozsah odzadu {n} je pod typickým rozpätím dospelých, asi 4–5. Obracať číslice je ťažšie pri únave či rozptýlení; skúste to znova oddýchnutí.",
 "Tieto pásma sú približné, prevzaté z publikovaného výskumu, nie normy získané týmto testom.","Typické rozpätie u dospelých"],
'hr': ["Unaprijed: ponovite istim redom","Unatrag: ponovite obrnutim redom","Upišite niz obrnutim redom:",
 "Raspon unatrag od {n} znamenki znatno je iznad uobičajenog raspona odraslih, oko 4–5.",
 "Raspon unatrag od {n} znamenki unutar je uobičajenog raspona odraslih, oko 4–5.",
 "Raspon unatrag od {n} ispod je uobičajenog raspona odraslih, oko 4–5. Obrtanje znamenki teže je kad ste umorni ili rastreseni; pokušajte ponovno odmorni.",
 "Ovi su rasponi približni, preuzeti iz objavljenih istraživanja, a ne norme prikupljene ovim testom.","Uobičajeni raspon kod odraslih"],
'sr': ["Унапред: поновите истим редом","Уназад: поновите обрнутим редом","Унесите низ обрнутим редом:",
 "Распон уназад од {n} цифара знатно је изнад уобичајеног распона одраслих, око 4–5.",
 "Распон уназад од {n} цифара у оквиру је уобичајеног распона одраслих, око 4–5.",
 "Распон уназад од {n} испод је уобичајеног распона одраслих, око 4–5. Обртање цифара теже је кад сте уморни или расејани; покушајте поново одморни.",
 "Ови распони су приближни, преузети из објављених истраживања, а не норме прикупљене овим тестом.","Уобичајени распон код одраслих"],
'sl': ["Naprej: ponovite v istem vrstnem redu","Nazaj: ponovite v obratnem vrstnem redu","Vpišite niz v obratnem vrstnem redu:",
 "Obseg nazaj {n} števk je precej nad običajnim razponom odraslih, okoli 4–5.",
 "Obseg nazaj {n} števk je v običajnem razponu odraslih, okoli 4–5.",
 "Obseg nazaj {n} je pod običajnim razponom odraslih, okoli 4–5. Obračanje števk je težje, ko ste utrujeni ali raztreseni; poskusite znova spočiti.",
 "Ti razponi so približni, povzeti po objavljenih raziskavah, ne norme, zbrane s tem testom.","Običajni razpon pri odraslih"],
'mk': ["Нанапред: повторете по истиот редослед","Наназад: повторете по обратен редослед","Внесете ја низата по обратен редослед:",
 "Опсег наназад од {n} цифри е значително над вообичаениот опсег кај возрасните, околу 4–5.",
 "Опсег наназад од {n} цифри е во вообичаениот опсег кај возрасните, околу 4–5.",
 "Опсег наназад од {n} е под вообичаениот опсег кај возрасните, околу 4–5. Превртувањето цифри е потешко кога сте уморни или расеани; обидете се повторно одморени.",
 "Овие опсези се приближни, преземени од објавени истражувања, а не норми собрани со овој тест.","Вообичаен опсег кај возрасните"],
'el': ["Προς τα εμπρός: επαναλάβετε με την ίδια σειρά","Προς τα πίσω: επαναλάβετε με αντίστροφη σειρά","Πληκτρολογήστε την ακολουθία με αντίστροφη σειρά:",
 "Ένα εύρος προς τα πίσω {n} ψηφίων είναι αρκετά πάνω από το συνηθισμένο εύρος ενηλίκων, περίπου 4–5.",
 "Ένα εύρος προς τα πίσω {n} ψηφίων βρίσκεται μέσα στο συνηθισμένο εύρος ενηλίκων, περίπου 4–5.",
 "Ένα εύρος προς τα πίσω {n} είναι κάτω από το συνηθισμένο εύρος ενηλίκων, περίπου 4–5. Η αντιστροφή ψηφίων δυσκολεύει με κούραση ή απόσπαση· δοκιμάστε ξανά ξεκούραστοι.",
 "Τα εύρη αυτά είναι κατά προσέγγιση, από δημοσιευμένη έρευνα, όχι νόρμες που συλλέχθηκαν με αυτό το τεστ.","Συνηθισμένο εύρος ενηλίκων"],
'hu': ["Előre: ismételje ugyanabban a sorrendben","Visszafelé: ismételje fordított sorrendben","Írja be a sort fordított sorrendben:",
 "A {n} számjegyes visszafelé terjedelem jóval a felnőttekre jellemző, körülbelül 4–5-ös tartomány felett van.",
 "A {n} számjegyes visszafelé terjedelem a felnőttekre jellemző, körülbelül 4–5-ös tartományba esik.",
 "A {n} számjegyes visszafelé terjedelem a felnőttekre jellemző, körülbelül 4–5-ös tartomány alatt van. Fáradtan vagy szétszórtan nehezebb megfordítani a számjegyeket; próbálja újra kipihenten.",
 "Ezek a tartományok publikált kutatásokból vett közelítő értékek, nem ezzel a teszttel gyűjtött normák.","Felnőttekre jellemző tartomány"],
'lt': ["Pirmyn: pakartokite ta pačia tvarka","Atgal: pakartokite atvirkštine tvarka","Įveskite seką atvirkštine tvarka:",
 "{n} skaitmenų atgalinė apimtis gerokai viršija įprastą suaugusiųjų intervalą – apie 4–5.",
 "{n} skaitmenų atgalinė apimtis atitinka įprastą suaugusiųjų intervalą – apie 4–5.",
 "{n} skaitmenų atgalinė apimtis žemesnė už įprastą suaugusiųjų intervalą – apie 4–5. Apversti skaitmenis sunkiau esant pavargusiam ar išsiblaškiusiam; bandykite dar kartą pailsėję.",
 "Šie intervalai apytiksliai, paimti iš paskelbtų tyrimų, o ne šiuo testu surinktos normos.","Įprastas suaugusiųjų intervalas"],
'lv': ["Uz priekšu: atkārtojiet tādā pašā secībā","Atpakaļ: atkārtojiet apgrieztā secībā","Ievadiet virkni apgrieztā secībā:",
 "Atpakaļējs apjoms {n} cipari ir krietni virs pieaugušajiem tipiskā diapazona – aptuveni 4–5.",
 "Atpakaļējs apjoms {n} cipari ir pieaugušajiem tipiskajā diapazonā – aptuveni 4–5.",
 "Atpakaļējs apjoms {n} ir zem pieaugušajiem tipiskā diapazona – aptuveni 4–5. Apgriezt ciparus ir grūtāk nogurumā vai izklaidībā; mēģiniet vēlreiz atpūtušies.",
 "Šie diapazoni ir aptuveni, ņemti no publicētiem pētījumiem, nevis ar šo testu savāktas normas.","Pieaugušajiem tipisks diapazons"],
'et': ["Edasi: korda samas järjekorras","Tagasi: korda vastupidises järjekorras","Sisesta jada vastupidises järjekorras:",
 "{n}-numbriline tagurpidi maht on selgelt üle täiskasvanute tüüpilise vahemiku, mis on umbes 4–5.",
 "{n}-numbriline tagurpidi maht jääb täiskasvanute tüüpilisse vahemikku, mis on umbes 4–5.",
 "{n}-numbriline tagurpidi maht jääb alla täiskasvanute tüüpilise vahemiku, mis on umbes 4–5. Numbrite ümberpööramine on väsinuna või hajevil raskem; proovi puhanuna uuesti.",
 "Need vahemikud on ligikaudsed, võetud avaldatud uuringutest, mitte selle testiga kogutud normid.","Täiskasvanute tüüpiline vahemik"],
'fi': ["Eteenpäin: toista samassa järjestyksessä","Taaksepäin: toista käänteisessä järjestyksessä","Kirjoita jono käänteisessä järjestyksessä:",
 "{n} numeron takaperoinen muistijänne on selvästi aikuisten tyypillisen vaihteluvälin, noin 4–5, yläpuolella.",
 "{n} numeron takaperoinen muistijänne on aikuisten tyypillisellä vaihteluvälillä, noin 4–5.",
 "{n} numeron takaperoinen muistijänne on aikuisten tyypillisen vaihteluvälin, noin 4–5, alapuolella. Numeroiden kääntäminen on vaikeampaa väsyneenä tai hajamielisenä; yritä uudelleen levänneenä.",
 "Nämä vaihteluvälit ovat julkaistusta tutkimuksesta otettuja likiarvoja, eivät tällä testillä kerättyjä normeja.","Aikuisten tyypillinen vaihteluväli"],
'sv': ["Framåt: upprepa i samma ordning","Bakåt: upprepa i omvänd ordning","Skriv sekvensen i omvänd ordning:",
 "Ett bakåtspann på {n} siffror ligger klart över det typiska intervallet för vuxna, ungefär 4–5.",
 "Ett bakåtspann på {n} siffror ligger inom det typiska intervallet för vuxna, ungefär 4–5.",
 "Ett bakåtspann på {n} ligger under det typiska intervallet för vuxna, ungefär 4–5. Det är svårare att vända siffror när man är trött eller distraherad; försök igen utvilad.",
 "Intervallen är ungefärliga och kommer från publicerad forskning, inte normer insamlade med detta test.","Typiskt intervall för vuxna"],
'da': ["Fremad: gentag i samme rækkefølge","Baglæns: gentag i omvendt rækkefølge","Skriv rækken i omvendt rækkefølge:",
 "Et baglæns spænd på {n} cifre ligger klart over det typiske interval for voksne på omkring 4–5.",
 "Et baglæns spænd på {n} cifre ligger inden for det typiske interval for voksne på omkring 4–5.",
 "Et baglæns spænd på {n} ligger under det typiske interval for voksne på omkring 4–5. Det er sværere at vende cifre, når man er træt eller distraheret; prøv igen udhvilet.",
 "Disse intervaller er omtrentlige og stammer fra publiceret forskning, ikke normer indsamlet med denne test.","Typisk interval for voksne"],
'no': ["Forlengs: gjenta i samme rekkefølge","Baklengs: gjenta i omvendt rekkefølge","Skriv rekken i omvendt rekkefølge:",
 "Et baklengs spenn på {n} sifre ligger klart over det typiske intervallet for voksne på rundt 4–5.",
 "Et baklengs spenn på {n} sifre ligger innenfor det typiske intervallet for voksne på rundt 4–5.",
 "Et baklengs spenn på {n} ligger under det typiske intervallet for voksne på rundt 4–5. Det er vanskeligere å snu sifre når man er sliten eller distrahert; prøv igjen uthvilt.",
 "Disse intervallene er omtrentlige og kommer fra publisert forskning, ikke normer samlet inn med denne testen.","Typisk intervall for voksne"],
'id': ["Maju: ulangi dengan urutan yang sama","Mundur: ulangi dengan urutan terbalik","Ketik urutan secara terbalik:",
 "Rentang mundur {n} digit jauh di atas kisaran khas orang dewasa, sekitar 4–5.",
 "Rentang mundur {n} digit berada dalam kisaran khas orang dewasa, sekitar 4–5.",
 "Rentang mundur {n} berada di bawah kisaran khas orang dewasa, sekitar 4–5. Membalik digit lebih sulit saat lelah atau terganggu; coba lagi setelah beristirahat.",
 "Kisaran ini perkiraan dari penelitian yang dipublikasikan, bukan norma yang dikumpulkan dengan tes ini.","Kisaran khas orang dewasa"],
'ms': ["Ke depan: ulang mengikut urutan yang sama","Ke belakang: ulang mengikut urutan terbalik","Taip jujukan mengikut urutan terbalik:",
 "Rentang ke belakang {n} digit jauh melebihi julat biasa orang dewasa, kira-kira 4–5.",
 "Rentang ke belakang {n} digit berada dalam julat biasa orang dewasa, kira-kira 4–5.",
 "Rentang ke belakang {n} di bawah julat biasa orang dewasa, kira-kira 4–5. Menterbalikkan digit lebih sukar ketika letih atau terganggu; cuba lagi selepas berehat.",
 "Julat ini anggaran daripada penyelidikan yang diterbitkan, bukan norma yang dikumpul dengan ujian ini.","Julat biasa orang dewasa"],
'tl': ["Pasulong: ulitin sa parehong pagkakasunod","Paurong: ulitin sa baligtad na pagkakasunod","I-type ang serye nang baligtad:",
 "Ang paurong na span na {n} digit ay malayong lampas sa karaniwang saklaw ng adulto na mga 4–5.",
 "Ang paurong na span na {n} digit ay pasok sa karaniwang saklaw ng adulto na mga 4–5.",
 "Ang paurong na span na {n} ay mas mababa sa karaniwang saklaw ng adulto na mga 4–5. Mas mahirap baligtarin ang mga digit kapag pagod o naaabala; subukan muli kapag nakapagpahinga.",
 "Tinatayang saklaw lamang ang mga ito mula sa nailathalang pananaliksik, hindi mga norm na kinolekta sa test na ito.","Karaniwang saklaw ng adulto"],
'vi': ["Xuôi: lặp lại theo đúng thứ tự","Ngược: lặp lại theo thứ tự đảo ngược","Nhập dãy số theo thứ tự đảo ngược:",
 "Độ dài ghi nhớ ngược {n} chữ số cao hơn hẳn khoảng thường gặp ở người lớn, khoảng 4–5.",
 "Độ dài ghi nhớ ngược {n} chữ số nằm trong khoảng thường gặp ở người lớn, khoảng 4–5.",
 "Độ dài ghi nhớ ngược {n} thấp hơn khoảng thường gặp ở người lớn, khoảng 4–5. Đảo ngược chữ số khó hơn khi mệt hoặc mất tập trung; hãy thử lại khi đã nghỉ ngơi.",
 "Các khoảng này là ước lượng từ nghiên cứu đã công bố, không phải chuẩn thu thập bằng bài kiểm tra này.","Khoảng thường gặp ở người lớn"],
'af': ["Vorentoe: herhaal in dieselfde volgorde","Agtertoe: herhaal in omgekeerde volgorde","Tik die reeks in omgekeerde volgorde:",
 "'n Agtertoe-span van {n} syfers is ver bo die tipiese reeks vir volwassenes van sowat 4–5.",
 "'n Agtertoe-span van {n} syfers val binne die tipiese reeks vir volwassenes van sowat 4–5.",
 "'n Agtertoe-span van {n} is onder die tipiese reeks vir volwassenes van sowat 4–5. Om syfers om te keer is moeiliker as jy moeg of afgelei is; probeer weer as jy uitgerus is.",
 "Hierdie reekse is benaderd, uit gepubliseerde navorsing, nie norme wat met hierdie toets ingesamel is nie.","Tipiese reeks vir volwassenes"],
'sq': ["Përpara: përsërite në të njëjtën renditje","Mbrapsht: përsërite në renditje të kundërt","Shkruaje vargun në renditje të kundërt:",
 "Një shtrirje mbrapsht prej {n} shifrash është shumë mbi intervalin tipik të të rriturve, rreth 4–5.",
 "Një shtrirje mbrapsht prej {n} shifrash është brenda intervalit tipik të të rriturve, rreth 4–5.",
 "Një shtrirje mbrapsht prej {n} është nën intervalin tipik të të rriturve, rreth 4–5. Kthimi mbrapsht i shifrave është më i vështirë kur je i lodhur ose i shpërqendruar; provo sërish i çlodhur.",
 "Këto intervale janë të përafërta, nga kërkime të botuara, jo norma të mbledhura me këtë test.","Intervali tipik te të rriturit"],
'sw': ["Mbele: rudia kwa mpangilio uleule","Nyuma: rudia kwa mpangilio wa kinyume","Andika mfuatano kwa mpangilio wa kinyume:",
 "Uwezo wa kurudia kinyume wa tarakimu {n} uko juu sana ya kiwango cha kawaida kwa watu wazima, takriban 4–5.",
 "Uwezo wa kurudia kinyume wa tarakimu {n} uko ndani ya kiwango cha kawaida kwa watu wazima, takriban 4–5.",
 "Uwezo wa kurudia kinyume wa {n} uko chini ya kiwango cha kawaida kwa watu wazima, takriban 4–5. Kugeuza tarakimu ni kugumu zaidi ukiwa umechoka au umevurugika; jaribu tena ukiwa umepumzika.",
 "Viwango hivi ni makadirio kutoka kwa tafiti zilizochapishwa, si viwango vilivyokusanywa kwa kipimo hiki.","Kiwango cha kawaida kwa watu wazima"],
'ar': ["أمامي: كرّر بالترتيب نفسه","عكسي: كرّر بالترتيب المعكوس","اكتب السلسلة بالترتيب المعكوس:",
 "مدى عكسي من {n} أرقام أعلى بوضوح من المدى المعتاد لدى البالغين، وهو نحو 4–5.",
 "مدى عكسي من {n} أرقام يقع ضمن المدى المعتاد لدى البالغين، وهو نحو 4–5.",
 "مدى عكسي من {n} أقل من المدى المعتاد لدى البالغين، وهو نحو 4–5. عكس الأرقام أصعب مع التعب أو التشتت؛ أعد المحاولة بعد الراحة.",
 "هذه النطاقات تقريبية مأخوذة من أبحاث منشورة، وليست معايير جُمعت بهذا الاختبار.","المدى المعتاد لدى البالغين"],
'he': ["קדימה: חזרו באותו סדר","אחורה: חזרו בסדר הפוך","הקלידו את הרצף בסדר הפוך:",
 "טווח לאחור של {n} ספרות גבוה בבירור מהטווח האופייני למבוגרים, כ-4–5.",
 "טווח לאחור של {n} ספרות נמצא בטווח האופייני למבוגרים, כ-4–5.",
 "טווח לאחור של {n} נמוך מהטווח האופייני למבוגרים, כ-4–5. היפוך ספרות קשה יותר בעייפות או בהסחת דעת; נסו שוב אחרי מנוחה.",
 "הטווחים האלה משוערים, מתוך מחקרים שפורסמו, ולא נורמות שנאספו במבחן הזה.","הטווח האופייני למבוגרים"],
'fa': ["مستقیم: با همان ترتیب تکرار کنید","معکوس: با ترتیب برعکس تکرار کنید","دنباله را با ترتیب برعکس بنویسید:",
 "فراخنای معکوس {n} رقمی به‌روشنی بالاتر از دامنهٔ معمول بزرگسالان، حدود ۴ تا ۵، است.",
 "فراخنای معکوس {n} رقمی در دامنهٔ معمول بزرگسالان، حدود ۴ تا ۵، قرار دارد.",
 "فراخنای معکوس {n} پایین‌تر از دامنهٔ معمول بزرگسالان، حدود ۴ تا ۵، است. برعکس کردن ارقام هنگام خستگی یا حواس‌پرتی دشوارتر است؛ پس از استراحت دوباره امتحان کنید.",
 "این دامنه‌ها تقریبی و برگرفته از پژوهش‌های منتشرشده‌اند، نه هنجارهایی که با این آزمون گردآوری شده باشند.","دامنهٔ معمول بزرگسالان"],
'hi': ["आगे: उसी क्रम में दोहराएँ","पीछे: उल्टे क्रम में दोहराएँ","क्रम को उल्टे क्रम में लिखें:",
 "{n} अंकों का उल्टा स्पैन वयस्कों की सामान्य सीमा, लगभग 4–5, से काफ़ी ऊपर है।",
 "{n} अंकों का उल्टा स्पैन वयस्कों की सामान्य सीमा, लगभग 4–5, के भीतर है।",
 "{n} का उल्टा स्पैन वयस्कों की सामान्य सीमा, लगभग 4–5, से नीचे है। थकान या ध्यान भटकने पर अंकों को उलटना कठिन होता है; आराम के बाद फिर कोशिश करें।",
 "ये सीमाएँ प्रकाशित शोध से लिए गए अनुमानित मान हैं, इस परीक्षण से जुटाए गए मानक नहीं।","वयस्कों की सामान्य सीमा"],
'ja': ["順唱：同じ順番で答える","逆唱：逆の順番で答える","数字を逆の順番で入力してください：",
 "逆唱の{n}桁は、成人の一般的な範囲（およそ4〜5桁）を大きく上回っています。",
 "逆唱の{n}桁は、成人の一般的な範囲（およそ4〜5桁）に入っています。",
 "逆唱の{n}桁は、成人の一般的な範囲（およそ4〜5桁）を下回っています。疲れや気の散りがあると数字を逆にするのは難しくなるので、休んでからもう一度試してください。",
 "これらの範囲は公表された研究にもとづくおおよその目安で、このテストで集めた規準ではありません。","成人の一般的な範囲"],
'ko': ["순방향: 같은 순서로 따라 하기","역방향: 거꾸로 따라 하기","숫자를 거꾸로 입력하세요:",
 "역방향 {n}자리는 성인의 일반적인 범위(약 4~5자리)를 크게 웃돕니다.",
 "역방향 {n}자리는 성인의 일반적인 범위(약 4~5자리)에 속합니다.",
 "역방향 {n}자리는 성인의 일반적인 범위(약 4~5자리)보다 낮습니다. 피곤하거나 산만하면 숫자를 거꾸로 하기가 더 어려우니, 쉰 뒤 다시 해 보세요.",
 "이 범위는 발표된 연구에서 가져온 대략적인 기준이며, 이 검사로 수집한 규준이 아닙니다.","성인의 일반적인 범위"],
'zh': ["顺背：按相同顺序复述","倒背：按相反顺序复述","请按相反顺序输入数字：",
 "倒背 {n} 位明显高于成人的常见范围（约 4–5 位）。",
 "倒背 {n} 位处于成人的常见范围（约 4–5 位）之内。",
 "倒背 {n} 位低于成人的常见范围（约 4–5 位）。疲劳或分心时更难把数字倒过来，休息后再试一次。",
 "这些范围是来自已发表研究的大致参考，并非用本测验收集的常模。","成人常见范围"],
'th': ["ทวนตามลำดับ: พูดซ้ำตามลำดับเดิม","ทวนย้อนกลับ: พูดซ้ำในลำดับย้อนกลับ","พิมพ์ลำดับตัวเลขย้อนกลับ:",
 "ช่วงจำย้อนกลับ {n} หลักสูงกว่าช่วงปกติของผู้ใหญ่ซึ่งอยู่ราว 4–5 หลักอย่างชัดเจน",
 "ช่วงจำย้อนกลับ {n} หลักอยู่ในช่วงปกติของผู้ใหญ่ซึ่งอยู่ราว 4–5 หลัก",
 "ช่วงจำย้อนกลับ {n} หลักต่ำกว่าช่วงปกติของผู้ใหญ่ซึ่งอยู่ราว 4–5 หลัก การกลับลำดับตัวเลขยากขึ้นเมื่อเหนื่อยหรือวอกแวก ลองใหม่อีกครั้งหลังพักผ่อน",
 "ช่วงเหล่านี้เป็นค่าโดยประมาณจากงานวิจัยที่ตีพิมพ์ ไม่ใช่เกณฑ์ที่เก็บจากแบบทดสอบนี้","ช่วงปกติของผู้ใหญ่"],
}

def js_str(s): return '"%s"' % s.replace('\\', '\\\\').replace('"', '\\"')
def set_keys(lang, vals):
    f = 'js/i18n/%s.js' % lang; s = io.open(f, encoding='utf-8').read(); o = s
    for k, v in zip(K, vals):
        line = '    %s:%s,' % (k, js_str(v))
        pat = re.compile(r'(?m)^\s*%s\s*:\s*"(?:[^"\\]|\\.)*"\s*,?\s*$' % k)
        if pat.search(s): s = pat.sub(lambda m: line, s, count=1)
        else: i = s.rindex('\n};'); s = s[:i] + '\n' + line + s[i:]
    if s != o: io.open(f, 'w', encoding='utf-8', newline='\n').write(s)

REPL = [
("let level=3, correct=0, attempt=0, maxSpan=0, seq=[], phase='idle';",
 "let level=3, correct=0, attempt=0, maxSpan=0, seq=[], phase='idle', mode='fwd';"),
("""// Norms: Miller's Law. Digit span percentiles from WAIS-IV normative data.
function pct(span){
  const norms={3:5,4:15,5:30,6:50,7:68,8:82,9:93,10:98,11:99};
  return norms[Math.min(11,Math.max(3,span))]||50;
}
function label(span){
  if(span>=10)""",
 """// No percentile: WAIS norms are not public and our presentation (all digits
// shown for 3 s) differs from the clinical one (read aloud at 1/s). Bands are
// approximate typical ranges from published research (see /digit-span-norms/):
// forward about 6-7 (most 5-9), backward about 4-5.
function label(span){
  if(mode==='bwd'){
    if(span>=8) return{text:_t('rt_r_exceptional','Exceptional')+' 🧠',color:'#6366f1'};
    if(span>=7) return{text:_t('rt_r_superior','Superior'),color:'#8b5cf6'};
    if(span>=6) return{text:_t('rt_r_above','Above Average'),color:'#10b981'};
    if(span>=4) return{text:_t('rt_r_average','Average'),color:'#06b6d4'};
    if(span>=3) return{text:_t('rt_r_below','Below Average'),color:'#f59e0b'};
    return{text:_t('rt_r_practice','Keep Practicing'),color:'#ef4444'};
  }
  if(span>=10)"""),
("""      <button class="btn btn-primary" id="mem-start" onclick="MemTest.start()">${_t('btn_start_test','Start Test')}</button>""",
 """      <div style="display:flex;gap:10px;flex-wrap:wrap;justify-content:center">
        <button class="btn btn-primary" id="mem-start" onclick="MemTest.start('fwd')">${_t('mem_mode_fwd','Forward: repeat in the same order')}</button>
        <button class="btn btn-secondary" id="mem-start-bwd" onclick="MemTest.start('bwd')">${_t('mem_mode_bwd','Backward: repeat in reverse order')}</button>
      </div>"""),
("""  body.innerHTML=`<p style="font-size:.85rem;color:var(--text-2);margin-bottom:12px">${_t('mem_type','Type the sequence:')}</p>""",
 """  body.innerHTML=`<p style="font-size:.85rem;color:var(--text-2);margin-bottom:12px">${mode==='bwd'?_t('mem_type_bwd','Type the sequence in reverse order:'):_t('mem_type','Type the sequence:')}</p>"""),
("""function showResults(maxSpan){
  const p=pct(maxSpan);
  const {text,color}=label(maxSpan);
  const desc = (maxSpan>=8""",
 """function showResults(maxSpan){
  const {text,color}=label(maxSpan);
  const bwd=mode==='bwd';
  const p=bwd?Math.min(100,Math.round(maxSpan/8*100)):Math.min(100,Math.round(maxSpan/10*100)); // ring fill only
  const desc = bwd ? (maxSpan>=6 ? _t('mem_res_b_high',"A backward span of {n} digits is well above the typical adult range of about 4 to 5.")
    : maxSpan>=4 ? _t('mem_res_b_mid',"A backward span of {n} digits is within the typical adult range of about 4 to 5.")
    : _t('mem_res_b_low',"A backward span of {n} is below the typical adult range of about 4 to 5. Reversing digits is harder when you are tired or distracted, so try again when rested.")).replace('{n}', maxSpan)
  : (maxSpan>=8"""),
("""      <div class="result-percentile" style="background:${color}22;color:${color}">${_t('percentile_prefix','Better than')} ${p}% ${_t('percentile_suffix','of people')}</div>
    </div>
  </div>
  <div class="bell-curve-wrap"><canvas id="mem-bell" style="width:100%;display:block"></canvas></div>""",
 """      <p style="font-size:.78rem;color:var(--text-3);margin-top:8px">${_t('mem_band_note','These bands are approximate ranges from published research, not norms collected from this test.')}</p>
    </div>
  </div>"""),
("""    <div class="breakdown-item"><div class="b-label">${_t('mem_normal',"Normal Range")}</div><div class="b-val">5–9</div><div class="b-sub">${_t('mem_millers',"Miller's Law")}</div></div>
    <div class="breakdown-item"><div class="b-label">${_t('mem_global_avg',"Global Avg")}</div><div class="b-val">7</div><div class="b-sub">${_t('mem_digits',"digits")}</div></div>
    <div class="breakdown-item"><div class="b-label">${_t('label_percentile','Percentile')}</div><div class="b-val" style="color:${color}">${p}</div><div class="b-sub"></div></div>""",
 """    <div class="breakdown-item"><div class="b-label">${_t('mem_typical',"Typical adult range")}</div><div class="b-val">${bwd?'4–5':'6–7'}</div><div class="b-sub">${bwd?_t('mem_mode_bwd','Backward: repeat in reverse order'):_t('mem_mode_fwd','Forward: repeat in the same order')}</div></div>
    ${bwd?'':`<div class="breakdown-item"><div class="b-label">${_t('mem_normal',"Normal Range")}</div><div class="b-val">5–9</div><div class="b-sub">${_t('mem_millers',"Miller's Law")}</div></div>`}"""),
("""  window._memResult={span:maxSpan,pct:p,text};""", """  window._memResult={span:maxSpan,pct:null,text};"""),
("""  requestAnimationFrame(()=>window.drawBellCurve?.('mem-bell',p,color));\n""", ""),
("""  start(){
    level=3;correct=0;attempt=0;maxSpan=0;phase='show';""",
 """  start(m){
    mode=(m==='bwd')?'bwd':'fwd';
    level=mode==='bwd'?2:3;correct=0;attempt=0;maxSpan=0;phase='show';"""),
("""    const ans=seq.join('');""", """    const ans=(mode==='bwd'?seq.slice().reverse():seq).join('');"""),
("""  reset(){level=3;correct=0;attempt=0;maxSpan=0;render();},""", """  reset(){level=3;correct=0;attempt=0;maxSpan=0;mode='fwd';render();},"""),
("""      setTimeout(()=>showResults(Math.max(2,maxSpan)),900);""", """      setTimeout(()=>showResults(Math.max(mode==='bwd'?1:2,maxSpan)),900);"""),
]

def patch_js():
    f = 'js/tests/memory.js'; s = io.open(f, encoding='utf-8').read(); o = s
    for a, b in REPL:
        if not b:
            s = s.replace(a, '', 1); continue
        if b in s: continue
        assert s.count(a) == 1, a[:70]
        s = s.replace(a, b, 1)
    if s != o: io.open(f, 'w', encoding='utf-8', newline='\n').write(s)

if __name__ == '__main__':
    langs = sorted(f[:-3] for f in os.listdir('js/i18n') if f.endswith('.js'))
    assert sorted(S) == langs, set(S) ^ set(langs)
    for l, v in S.items(): assert len(v) == len(K), l
    patch_js()
    for l in langs: set_keys(l, S[l])
    print('ok')
