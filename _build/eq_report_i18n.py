# -*- coding: utf-8 -*-
"""2026-12-10. EQ result report (idempotent).
* Labels 'Superior / Above Average / Average / Below Average' implied a population
  comparison that this self-report questionnaire does not have (100 is the scale
  midpoint, not a norm). Replaced with scale-based labels (new keys eq_l_*).
* 'Average: 100' -> 'Scale midpoint: 100' (eq_mid100).
* eq_res_high/mid/low overclaimed ('exceptional skill', 'strong predictor'); rewritten.
* New: a tailored note per branch for high / middle / low scores (eq_r_<b>_<lvl>).
Strings are written into js/i18n/<lang>.js (one key per line); eq.js is patched.
"""
import io, os, re
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
K = ['eq_l_vhigh','eq_l_high','eq_l_above','eq_l_mid','eq_l_below','eq_l_low',
     'eq_res_high','eq_res_mid','eq_res_low','eq_mid100',
     'eq_r_p_hi','eq_r_p_mid','eq_r_p_lo','eq_r_u_hi','eq_r_u_mid','eq_r_u_lo',
     'eq_r_n_hi','eq_r_n_mid','eq_r_n_lo','eq_r_m_hi','eq_r_m_mid','eq_r_m_lo']
S = {
'en': ["Very high self-rating","High self-rating","Above the scale midpoint","Around the scale midpoint","Below the scale midpoint","Low self-rating",
 "Your answers describe strong emotional skills in most areas. This is how you see yourself; people who know you well can tell you whether they see the same.",
 "Your answers describe solid emotional skills, with some areas stronger than others. The notes below show where practice would help most.",
 "Your answers describe emotional skills you find hard at the moment. These skills can be learned, and the notes below suggest where to start.",
 "Scale midpoint: 100",
 "You see yourself as quick to read faces, voices and moods. Check it now and then by asking people whether your read of them was right.",
 "You pick up many emotional cues but miss some. In conversations, notice the face and tone for a moment before you reply.",
 "By your own account, reading other people's feelings does not come easily. A simple question such as How are you finding this? fills the gap.",
 "You feel able to put your moods to work. Keep matching mood to task: big-picture ideas when upbeat, careful checking when calm.",
 "Sometimes your feelings help your thinking and sometimes they get in the way. Before a task, notice your mood and ask whether it suits the job.",
 "You rarely feel that your emotions help you think or get going. Start with a five-minute piece of the task and let momentum build.",
 "You rate your grasp of how emotions arise and change as strong. Use it when things get tense: consider what may lie behind a reaction before you respond.",
 "You understand many emotional patterns, but some still puzzle you. When a reaction surprises you, ask what the person may have expected or lost.",
 "Other people's emotions often seem hard to explain. Learning more precise emotion words, such as annoyed, frustrated or resentful, makes patterns easier to see.",
 "You feel able to calm yourself and help others. Keep the habits that work, and notice when you are taking on other people's stress.",
 "You manage emotions well on some days and less well on others. Putting the feeling into words and taking a short pause both loosen its grip.",
 "By your own account, strong feelings are hard to steady. Slow breathing, a short walk or writing the thought down can take the edge off; if it often feels overwhelming, talking to a professional helps."],
'ro': ["Autoevaluare foarte ridicată","Autoevaluare ridicată","Peste mijlocul scalei","În jurul mijlocului scalei","Sub mijlocul scalei","Autoevaluare scăzută",
 "Răspunsurile tale descriu abilități emoționale puternice în majoritatea ariilor. Așa te vezi tu; cei care te cunosc bine îți pot spune dacă văd la fel.",
 "Răspunsurile tale descriu abilități emoționale solide, cu unele arii mai puternice decât altele. Notele de mai jos arată unde ar ajuta cel mai mult exercițiul.",
 "Răspunsurile tale descriu abilități emoționale care îți vin greu acum. Aceste abilități se pot învăța, iar notele de mai jos sugerează de unde să începi.",
 "Mijlocul scalei: 100",
 "Te vezi rapid în a citi fețe, voci și stări. Verifică din când în când, întrebând oamenii dacă ai interpretat corect.",
 "Prinzi multe semnale emoționale, dar îți scapă unele. În conversații, observă fața și tonul o clipă înainte să răspunzi.",
 "După propria ta evaluare, nu îți vine ușor să citești ce simt alții. O întrebare simplă, de pildă Cum ți se pare?, umple golul.",
 "Simți că îți poți folosi stările în avantajul tău. Potrivește în continuare starea cu sarcina: idei mari când ești bine dispus, verificări atente când ești calm.",
 "Uneori sentimentele îți ajută gândirea, alteori o încurcă. Înainte de o sarcină, observă-ți starea și întreabă-te dacă se potrivește cu ce ai de făcut.",
 "Rareori simți că emoțiile te ajută să gândești sau să te pornești. Începe cu o bucată de cinci minute din sarcină și lasă elanul să crească.",
 "Îți apreciezi ca puternică înțelegerea felului în care apar și se schimbă emoțiile. Folosește-o când lucrurile se tensionează: gândește-te ce poate sta în spatele unei reacții înainte să răspunzi.",
 "Înțelegi multe tipare emoționale, dar unele încă te nedumeresc. Când o reacție te surprinde, întreabă-te ce aștepta sau ce a pierdut persoana.",
 "Emoțiile altora ți se par adesea greu de explicat. Cuvinte mai precise pentru emoții, precum iritat, frustrat sau ranchiunos, fac tiparele mai ușor de văzut.",
 "Simți că te poți calma și îi poți ajuta pe alții. Păstrează obiceiurile care funcționează și observă când preiei stresul altora.",
 "Unele zile gestionezi bine emoțiile, altele mai puțin. Să numești sentimentul în cuvinte și o scurtă pauză îi slăbesc amândouă strânsoarea.",
 "După propria ta evaluare, sentimentele puternice sunt greu de stăpânit. Respirația lentă, o scurtă plimbare sau scrierea gândului pot atenua; dacă te copleșește des, o discuție cu un specialist ajută."],
'de': ["Sehr hohe Selbsteinschätzung","Hohe Selbsteinschätzung","Über der Skalenmitte","Etwa in der Skalenmitte","Unter der Skalenmitte","Niedrige Selbsteinschätzung",
 "Deine Antworten beschreiben in den meisten Bereichen starke emotionale Fähigkeiten. So siehst du dich selbst; Menschen, die dich gut kennen, können dir sagen, ob sie das genauso sehen.",
 "Deine Antworten beschreiben solide emotionale Fähigkeiten, manche Bereiche stärker als andere. Die Hinweise unten zeigen, wo Übung am meisten bringt.",
 "Deine Antworten beschreiben emotionale Fähigkeiten, die dir derzeit schwerfallen. Diese Fähigkeiten lassen sich lernen, und die Hinweise unten zeigen, wo du anfangen kannst.",
 "Skalenmitte: 100",
 "Du siehst dich als jemand, der Gesichter, Stimmen und Stimmungen schnell liest. Prüfe das ab und zu, indem du nachfragst, ob dein Eindruck stimmte.",
 "Du nimmst viele emotionale Signale wahr, verpasst aber manche. Achte im Gespräch kurz auf Gesicht und Tonfall, bevor du antwortest.",
 "Nach eigener Einschätzung fällt es dir nicht leicht, die Gefühle anderer zu lesen. Eine einfache Frage wie Wie geht es dir damit? schließt die Lücke.",
 "Du fühlst dich in der Lage, deine Stimmungen zu nutzen. Pass weiter die Stimmung an die Aufgabe an: große Ideen bei guter Laune, sorgfältiges Prüfen bei Ruhe.",
 "Manchmal helfen dir deine Gefühle beim Denken, manchmal stehen sie im Weg. Achte vor einer Aufgabe auf deine Stimmung und frag dich, ob sie dazu passt.",
 "Du hast selten das Gefühl, dass Emotionen dir beim Denken oder Loslegen helfen. Beginne mit einem Fünf-Minuten-Teil der Aufgabe und lass den Schwung wachsen.",
 "Du schätzt dein Verständnis dafür, wie Gefühle entstehen und sich verändern, als stark ein. Nutze es, wenn es angespannt wird: Überleg, was hinter einer Reaktion stecken könnte, bevor du antwortest.",
 "Du verstehst viele emotionale Muster, manche geben dir aber noch Rätsel auf. Wenn dich eine Reaktion überrascht, frag dich, was die Person erwartet oder verloren haben könnte.",
 "Die Gefühle anderer wirken oft schwer erklärbar. Genauere Gefühlswörter wie genervt, frustriert oder verbittert machen Muster leichter erkennbar.",
 "Du fühlst dich in der Lage, dich zu beruhigen und anderen zu helfen. Behalte bei, was funktioniert, und achte darauf, wann du den Stress anderer übernimmst.",
 "An manchen Tagen gelingt dir der Umgang mit Gefühlen gut, an anderen weniger. Das Gefühl in Worte zu fassen und eine kurze Pause lockern beide seinen Griff.",
 "Nach eigener Einschätzung sind starke Gefühle schwer zu bändigen. Langsames Atmen, ein kurzer Spaziergang oder das Aufschreiben des Gedankens nehmen die Spitze; wenn es dich oft überwältigt, hilft ein Gespräch mit einer Fachperson."],
'fr': ["Auto-évaluation très élevée","Auto-évaluation élevée","Au-dessus du milieu de l'échelle","Autour du milieu de l'échelle","En dessous du milieu de l'échelle","Auto-évaluation basse",
 "Vos réponses décrivent de solides compétences émotionnelles dans la plupart des domaines. C'est ainsi que vous vous voyez ; vos proches peuvent vous dire s'ils voient la même chose.",
 "Vos réponses décrivent de bonnes compétences émotionnelles, certains domaines plus forts que d'autres. Les remarques ci-dessous montrent où l'entraînement aiderait le plus.",
 "Vos réponses décrivent des compétences émotionnelles qui vous sont difficiles en ce moment. Elles s'apprennent, et les remarques ci-dessous indiquent par où commencer.",
 "Milieu de l'échelle : 100",
 "Vous vous voyez comme rapide à lire les visages, les voix et les humeurs. Vérifiez-le de temps en temps en demandant aux gens si vous les aviez bien compris.",
 "Vous captez beaucoup de signaux émotionnels, mais certains vous échappent. En conversation, observez le visage et le ton un instant avant de répondre.",
 "D'après vous, lire les sentiments des autres ne vous vient pas facilement. Une question simple comme Comment le vivez-vous ? comble l'écart.",
 "Vous vous sentez capable de mettre vos humeurs à profit. Continuez à accorder l'humeur à la tâche : grandes idées quand vous êtes de bonne humeur, vérifications minutieuses quand vous êtes calme.",
 "Parfois vos émotions aident votre réflexion, parfois elles la gênent. Avant une tâche, notez votre humeur et demandez-vous si elle convient.",
 "Vous avez rarement l'impression que vos émotions vous aident à réfléchir ou à vous lancer. Commencez par une partie de cinq minutes et laissez l'élan venir.",
 "Vous jugez solide votre compréhension de la façon dont les émotions naissent et évoluent. Servez-vous-en quand la tension monte : demandez-vous ce qui peut se cacher derrière une réaction avant de répondre.",
 "Vous comprenez beaucoup de schémas émotionnels, mais certains vous laissent perplexe. Quand une réaction vous surprend, demandez-vous ce que la personne attendait ou a perdu.",
 "Les émotions des autres vous semblent souvent difficiles à expliquer. Des mots plus précis, comme agacé, frustré ou rancunier, rendent les schémas plus visibles.",
 "Vous vous sentez capable de vous apaiser et d'aider les autres. Gardez les habitudes qui marchent et remarquez quand vous prenez sur vous le stress des autres.",
 "Certains jours vous gérez bien vos émotions, d'autres moins. Mettre des mots sur le sentiment et faire une courte pause en réduisent tous deux l'emprise.",
 "D'après vous, les émotions fortes sont difficiles à maîtriser. Respirer lentement, marcher un peu ou écrire la pensée peut adoucir ; si cela vous submerge souvent, en parler à un professionnel aide."],
'es': ["Autovaloración muy alta","Autovaloración alta","Por encima del punto medio de la escala","Alrededor del punto medio de la escala","Por debajo del punto medio de la escala","Autovaloración baja",
 "Tus respuestas describen habilidades emocionales sólidas en la mayoría de las áreas. Así es como te ves; quienes te conocen bien pueden decirte si ven lo mismo.",
 "Tus respuestas describen buenas habilidades emocionales, con unas áreas más fuertes que otras. Las notas de abajo muestran dónde más ayudaría practicar.",
 "Tus respuestas describen habilidades emocionales que ahora te cuestan. Se pueden aprender, y las notas de abajo sugieren por dónde empezar.",
 "Punto medio de la escala: 100",
 "Te ves rápido para leer caras, voces y estados de ánimo. Compruébalo de vez en cuando preguntando a la gente si los interpretaste bien.",
 "Captas muchas señales emocionales, pero se te escapan algunas. En una conversación, fíjate un momento en la cara y el tono antes de responder.",
 "Según tú, leer lo que sienten los demás no te resulta fácil. Una pregunta sencilla como ¿Cómo lo estás viviendo? cubre el hueco.",
 "Sientes que puedes aprovechar tus estados de ánimo. Sigue ajustando el ánimo a la tarea: grandes ideas cuando estás animado, revisión cuidadosa cuando estás tranquilo.",
 "A veces tus emociones ayudan a pensar y a veces estorban. Antes de una tarea, fíjate en tu estado de ánimo y pregúntate si encaja.",
 "Rara vez sientes que tus emociones te ayudan a pensar o a arrancar. Empieza por una parte de cinco minutos y deja que el impulso crezca.",
 "Valoras como fuerte tu comprensión de cómo surgen y cambian las emociones. Úsala cuando haya tensión: piensa qué puede haber detrás de una reacción antes de responder.",
 "Entiendes muchos patrones emocionales, pero algunos aún te desconciertan. Cuando una reacción te sorprenda, pregúntate qué esperaba o qué perdió esa persona.",
 "Las emociones ajenas a menudo te parecen difíciles de explicar. Palabras más precisas, como molesto, frustrado o resentido, hacen más visibles los patrones.",
 "Sientes que puedes calmarte y ayudar a los demás. Mantén los hábitos que funcionan y fíjate en cuándo cargas con el estrés ajeno.",
 "Algunos días manejas bien tus emociones y otros menos. Poner el sentimiento en palabras y hacer una breve pausa reducen su fuerza.",
 "Según tú, las emociones fuertes son difíciles de calmar. Respirar despacio, caminar un poco o escribir el pensamiento puede suavizarlas; si a menudo te desbordan, hablar con un profesional ayuda."],
'pt': ["Autoavaliação muito alta","Autoavaliação alta","Acima do ponto médio da escala","Perto do ponto médio da escala","Abaixo do ponto médio da escala","Autoavaliação baixa",
 "As suas respostas descrevem competências emocionais fortes na maioria das áreas. É assim que se vê; quem o conhece bem pode dizer-lhe se vê o mesmo.",
 "As suas respostas descrevem competências emocionais sólidas, com umas áreas mais fortes do que outras. As notas abaixo mostram onde a prática mais ajudaria.",
 "As suas respostas descrevem competências emocionais que agora lhe custam. Podem aprender-se, e as notas abaixo sugerem por onde começar.",
 "Ponto médio da escala: 100",
 "Vê-se como rápido a ler rostos, vozes e estados de espírito. Confirme de vez em quando, perguntando às pessoas se as interpretou bem.",
 "Capta muitos sinais emocionais, mas escapam-lhe alguns. Numa conversa, repare no rosto e no tom por um momento antes de responder.",
 "Segundo a sua avaliação, ler o que os outros sentem não lhe é fácil. Uma pergunta simples como Como está a viver isto? preenche a lacuna.",
 "Sente que consegue pôr os seus estados de espírito a trabalhar. Continue a ajustar o estado à tarefa: grandes ideias quando está animado, verificação cuidadosa quando está calmo.",
 "Às vezes as emoções ajudam o seu raciocínio e às vezes atrapalham. Antes de uma tarefa, repare no seu estado e pergunte-se se combina com ela.",
 "Raramente sente que as emoções o ajudam a pensar ou a arrancar. Comece por uma parte de cinco minutos da tarefa e deixe o impulso crescer.",
 "Considera forte a sua compreensão de como as emoções surgem e mudam. Use-a quando houver tensão: pense no que pode estar por trás de uma reação antes de responder.",
 "Compreende muitos padrões emocionais, mas alguns ainda o intrigam. Quando uma reação o surpreender, pergunte-se o que a pessoa esperava ou perdeu.",
 "As emoções dos outros parecem-lhe muitas vezes difíceis de explicar. Palavras mais precisas, como irritado, frustrado ou ressentido, tornam os padrões mais visíveis.",
 "Sente que consegue acalmar-se e ajudar os outros. Mantenha os hábitos que funcionam e repare quando está a absorver o stress dos outros.",
 "Em alguns dias gere bem as emoções e noutros menos. Pôr o sentimento em palavras e fazer uma pausa curta reduzem a sua força.",
 "Segundo a sua avaliação, as emoções fortes são difíceis de acalmar. Respirar devagar, dar uma pequena caminhada ou escrever o pensamento pode atenuar; se muitas vezes o sobrecarregam, falar com um profissional ajuda."],
'it': ["Autovalutazione molto alta","Autovalutazione alta","Sopra il punto medio della scala","Intorno al punto medio della scala","Sotto il punto medio della scala","Autovalutazione bassa",
 "Le tue risposte descrivono buone capacità emotive nella maggior parte delle aree. È così che ti vedi; chi ti conosce bene può dirti se vede lo stesso.",
 "Le tue risposte descrivono capacità emotive solide, con alcune aree più forti di altre. Le note qui sotto mostrano dove l'esercizio aiuterebbe di più.",
 "Le tue risposte descrivono capacità emotive che ora trovi difficili. Si possono imparare, e le note qui sotto suggeriscono da dove partire.",
 "Punto medio della scala: 100",
 "Ti vedi rapido nel leggere volti, voci e stati d'animo. Verificalo ogni tanto chiedendo alle persone se le avevi capite bene.",
 "Cogli molti segnali emotivi, ma qualcuno ti sfugge. In una conversazione, osserva viso e tono per un attimo prima di rispondere.",
 "Secondo la tua valutazione, leggere i sentimenti altrui non ti viene facile. Una domanda semplice come Come la stai vivendo? colma la distanza.",
 "Ti senti in grado di far lavorare i tuoi stati d'animo. Continua ad abbinare l'umore al compito: grandi idee quando sei di buon umore, controlli accurati quando sei calmo.",
 "A volte le emozioni aiutano il tuo ragionamento, a volte lo ostacolano. Prima di un compito, nota il tuo umore e chiediti se è adatto.",
 "Raramente senti che le emozioni ti aiutano a pensare o a partire. Comincia con un pezzo di cinque minuti del compito e lascia crescere lo slancio.",
 "Valuti forte la tua comprensione di come le emozioni nascono e cambiano. Usala quando c'è tensione: pensa a cosa può esserci dietro una reazione prima di rispondere.",
 "Capisci molti schemi emotivi, ma alcuni ti lasciano ancora perplesso. Quando una reazione ti sorprende, chiediti cosa la persona si aspettava o ha perso.",
 "Le emozioni altrui ti sembrano spesso difficili da spiegare. Parole più precise, come seccato, frustrato o risentito, rendono gli schemi più visibili.",
 "Ti senti in grado di calmarti e di aiutare gli altri. Mantieni le abitudini che funzionano e nota quando ti fai carico dello stress altrui.",
 "Alcuni giorni gestisci bene le emozioni, altri meno. Mettere il sentimento in parole e fare una breve pausa ne allentano la presa.",
 "Secondo la tua valutazione, le emozioni forti sono difficili da calmare. Respirare lentamente, fare due passi o scrivere il pensiero può attenuarle; se ti travolgono spesso, parlarne con un professionista aiuta."],
'nl': ["Zeer hoge zelfbeoordeling","Hoge zelfbeoordeling","Boven het midden van de schaal","Rond het midden van de schaal","Onder het midden van de schaal","Lage zelfbeoordeling",
 "Je antwoorden beschrijven op de meeste gebieden sterke emotionele vaardigheden. Zo zie je jezelf; mensen die je goed kennen, kunnen je vertellen of zij dat ook zien.",
 "Je antwoorden beschrijven degelijke emotionele vaardigheden, op sommige gebieden sterker dan op andere. De notities hieronder laten zien waar oefenen het meest helpt.",
 "Je antwoorden beschrijven emotionele vaardigheden die je nu moeilijk vindt. Ze zijn aan te leren, en de notities hieronder geven aan waar je kunt beginnen.",
 "Midden van de schaal: 100",
 "Je ziet jezelf als iemand die gezichten, stemmen en stemmingen snel leest. Check het af en toe door te vragen of je indruk klopte.",
 "Je vangt veel emotionele signalen op, maar mist er een paar. Let in een gesprek even op gezicht en toon voordat je antwoordt.",
 "Volgens je eigen inschatting gaat het lezen van andermans gevoelens je niet makkelijk af. Een simpele vraag als Hoe ervaar jij dit? overbrugt dat.",
 "Je voelt je in staat je stemmingen te benutten. Blijf de stemming afstemmen op de taak: grote ideeën als je opgewekt bent, zorgvuldig controleren als je kalm bent.",
 "Soms helpen je gevoelens je denken en soms zitten ze in de weg. Let vóór een taak op je stemming en vraag je af of die erbij past.",
 "Je hebt zelden het gevoel dat emoties je helpen denken of op gang komen. Begin met een stukje van vijf minuten en laat het momentum groeien.",
 "Je beoordeelt je begrip van hoe emoties ontstaan en veranderen als sterk. Gebruik het als het gespannen wordt: bedenk wat er achter een reactie kan zitten voordat je reageert.",
 "Je begrijpt veel emotionele patronen, maar sommige verbazen je nog. Als een reactie je verrast, vraag je af wat de ander verwachtte of verloor.",
 "Andermans emoties lijken vaak moeilijk te verklaren. Preciezere gevoelswoorden, zoals geërgerd, gefrustreerd of verbitterd, maken patronen beter zichtbaar.",
 "Je voelt je in staat jezelf te kalmeren en anderen te helpen. Houd vast aan wat werkt en let op wanneer je de stress van anderen overneemt.",
 "Op sommige dagen ga je goed met emoties om, op andere minder. Het gevoel benoemen en een korte pauze nemen verminderen allebei de greep ervan.",
 "Volgens je eigen inschatting zijn sterke gevoelens moeilijk te temperen. Langzaam ademen, een korte wandeling of de gedachte opschrijven kan helpen; als het je vaak overspoelt, helpt praten met een professional."],
}
# Remaining markets are filed in eq_report_i18n_more.py to keep this file readable.
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from eq_report_i18n_more import MORE
from eq_report_i18n_more2 import MORE2
from eq_report_i18n_more3 import MORE3
for _d in (MORE, MORE2, MORE3): S.update(_d)

def js_str(s): return '"%s"' % s.replace('\\', '\\\\').replace('"', '\\"')

def set_keys(lang, vals):
    f = 'js/i18n/%s.js' % lang; s = io.open(f, encoding='utf-8').read(); o = s
    for k, v in zip(K, vals):
        line = '    %s:%s,' % (k, js_str(v))
        pat = re.compile(r'(?m)^\s*%s\s*:\s*"(?:[^"\\]|\\.)*"\s*,?\s*$' % k)
        if pat.search(s): s = pat.sub(lambda m: line, s, count=1)
        else:
            i = s.rindex('\n};'); s = s[:i] + '\n' + line + s[i:]
    if s != o: io.open(f, 'w', encoding='utf-8', newline='\n').write(s)
    return s != o

JS_OLD_LABEL = """function label(total){
  if(total>=130) return{text:_t('rt_r_exceptional','Exceptional')+' ❤️',color:'#6366f1'};
  if(total>=115) return{text:_t('rt_r_superior','Superior'),color:'#8b5cf6'};
  if(total>=105) return{text:_t('rt_r_above','Above Average'),color:'#10b981'};
  if(total>=95)  return{text:_t('rt_r_average','Average'),color:'#06b6d4'};
  if(total>=85)  return{text:_t('rt_r_below','Below Average'),color:'#f59e0b'};
  return{text:_t('rt_r_practice','Keep Practicing'),color:'#ef4444'};
}"""
JS_NEW_LABEL = """function label(total){
  // 100 is the midpoint of the answer scale, not a population average.
  if(total>=130) return{text:_t('eq_l_vhigh','Very high self-rating'),color:'#6366f1'};
  if(total>=115) return{text:_t('eq_l_high','High self-rating'),color:'#8b5cf6'};
  if(total>=105) return{text:_t('eq_l_above','Above the scale midpoint'),color:'#10b981'};
  if(total>=95)  return{text:_t('eq_l_mid','Around the scale midpoint'),color:'#06b6d4'};
  if(total>=85)  return{text:_t('eq_l_below','Below the scale midpoint'),color:'#f59e0b'};
  return{text:_t('eq_l_low','Low self-rating'),color:'#ef4444'};
}
const EQ_TIP_EN={
  p_hi:"You see yourself as quick to read faces, voices and moods. Check it now and then by asking people whether your read of them was right.",
  p_mid:"You pick up many emotional cues but miss some. In conversations, notice the face and tone for a moment before you reply.",
  p_lo:"By your own account, reading other people's feelings does not come easily. A simple question such as How are you finding this? fills the gap.",
  u_hi:"You feel able to put your moods to work. Keep matching mood to task: big-picture ideas when upbeat, careful checking when calm.",
  u_mid:"Sometimes your feelings help your thinking and sometimes they get in the way. Before a task, notice your mood and ask whether it suits the job.",
  u_lo:"You rarely feel that your emotions help you think or get going. Start with a five-minute piece of the task and let momentum build.",
  n_hi:"You rate your grasp of how emotions arise and change as strong. Use it when things get tense: consider what may lie behind a reaction before you respond.",
  n_mid:"You understand many emotional patterns, but some still puzzle you. When a reaction surprises you, ask what the person may have expected or lost.",
  n_lo:"Other people's emotions often seem hard to explain. Learning more precise emotion words, such as annoyed, frustrated or resentful, makes patterns easier to see.",
  m_hi:"You feel able to calm yourself and help others. Keep the habits that work, and notice when you are taking on other people's stress.",
  m_mid:"You manage emotions well on some days and less well on others. Putting the feeling into words and taking a short pause both loosen its grip.",
  m_lo:"By your own account, strong feelings are hard to steady. Slow breathing, a short walk or writing the thought down can take the edge off; if it often feels overwhelming, talking to a professional helps."
};
function eqTip(b,score){
  const lvl=score>=115?'hi':score<85?'lo':'mid';
  const k=b.toLowerCase()+'_'+lvl;
  return _t('eq_r_'+k, EQ_TIP_EN[k]);
}"""
JS_OLD_BAR = """      <p style="font-size:.78rem;color:var(--text-2);margin-top:5px">${bdesc}</p>
    </div>`;"""
JS_NEW_BAR = """      <p style="font-size:.78rem;color:var(--text-2);margin-top:5px">${bdesc}</p>
      <p style="font-size:.85rem;color:var(--text-1);margin-top:6px;line-height:1.55">${eqTip(b,eq)}</p>
    </div>`;"""
JS_OLD_AVG = """<div class="b-sub">${_t('rt_average',"Average")}: 100</div>"""
JS_NEW_AVG = """<div class="b-sub">${_t('eq_mid100',"Scale midpoint: 100")}</div>"""
RES = [("""_t('eq_res_high',"Your emotional intelligence is genuinely high. You read, use and manage emotions with exceptional skill — a strong predictor of relationship quality and teamwork.")""",
        """_t('eq_res_high',"Your answers describe strong emotional skills in most areas. This is how you see yourself; people who know you well can tell you whether they see the same.")"""),
       ("""_t('eq_res_mid',"Your EQ is solid and functional. You navigate emotions well in most situations, with room to deepen specific dimensions.")""",
        """_t('eq_res_mid',"Your answers describe solid emotional skills, with some areas stronger than others. The notes below show where practice would help most.")"""),
       ("""_t('eq_res_low',"Your EQ has room to grow. Emotional intelligence is one of the most trainable skills there is — labelling feelings precisely and deliberate practice both show measurable gains.")""",
        """_t('eq_res_low',"Your answers describe emotional skills you find hard at the moment. These skills can be learned, and the notes below suggest where to start.")""")]

def patch_js():
    f = 'js/tests/eq.js'; s = io.open(f, encoding='utf-8').read(); o = s
    for a, b in [(JS_OLD_LABEL, JS_NEW_LABEL), (JS_OLD_BAR, JS_NEW_BAR), (JS_OLD_AVG, JS_NEW_AVG)] + RES:
        if b in s: continue
        assert s.count(a) == 1, a[:60]
        s = s.replace(a, b)
    if s != o: io.open(f, 'w', encoding='utf-8', newline='\n').write(s)

if __name__ == '__main__':
    langs = sorted(f[:-3] for f in os.listdir('js/i18n') if f.endswith('.js'))
    missing = [l for l in langs if l not in S]
    assert not missing, 'missing translations: %s' % missing
    for l, v in S.items(): assert len(v) == len(K), (l, len(v))
    patch_js()
    print('i18n files changed: %d' % sum(set_keys(l, S[l]) for l in langs))
