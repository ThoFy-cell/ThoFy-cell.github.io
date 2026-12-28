#!/usr/bin/env python3
"""Génère en/index.html, de/index.html et tr/index.html à partir de index.html (français, seule source à modifier).
Usage : python3 i18n/build.py   (depuis la racine du dépôt)
Les textes sont traduits via i18n/en.json, i18n/de.json et i18n/tr.json (clé = texte français exact du bloc).
Un texte français sans traduction reste en français et est listé à la fin : ajouter sa traduction aux trois fichiers JSON (turc : aussi JS_TR pour le script)."""
import re, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
a = src.index('<body'); b = src.index('<script>', a)
head, body, tail = src[:a], src[a:b], src[b:]
INLINE = {'b','a','i','em','strong','code','br','small','u','span','kbd','sup','sub'}
segs, out, cur = [], [], []
def flush():
    global cur
    if not cur: return
    txt = ''.join(cur); cur = []
    if re.search(r'[A-Za-zÀ-ÿ]', re.sub(r'<[^>]+>', '', txt)):
        lead = re.match(r'\s*', txt).group(0); trail = re.search(r'\s*$', txt).group(0)
        segs.append(txt[len(lead):len(txt) - len(trail)]); out.append((lead, len(segs) - 1, trail))
    else: out.append(txt)
for t in re.split(r'(<[^>]+>)', body):
    if t.startswith('<'):
        m = re.match(r'</?\s*([a-zA-Z0-9]+)', t)
        if m and m.group(1).lower() in INLINE: cur.append(t)
        else: flush(); out.append(t)
    else: cur.append(t)
flush()
def strip_attrs(s):
    """<a href=…> → <a#0> : la traduction garde les balises à attributs sous forme de jetons numérotés."""
    found = []
    def r(m): found.append(m.group(0)); return '<%s#%d>' % (m.group(1), len(found) - 1)
    return re.sub(r'<(a|span|small|i|em|code)\s[^>]*>', r, s), found
def norm(s):  # compatibilité avec les clés d'origine (<a46_0>) : on numérote dans l'ordre
    n = [0]
    def r(m): k = '<%s#%d>' % (m.group(1), n[0]); n[0] += 1; return k
    return re.sub(r'<(a|span|small|i|em|code)\d+_\d+>', r, s)

JS = [  # (fragment exact du script français, anglais, allemand)
 ("' (échange avec ' + cede[d] + ')'", "' (swapped with ' + cede[d] + ')'", "' (Tausch mit ' + cede[d] + ')'"),
 ("'🔁 Rotation sur 2 semaines entre les 10 plus forts en héros. Semaine suivante (prévision) : '", "'🔁 2-week rotation among the 10 strongest in heroes. Next week (forecast): '", "'🔁 Rotation über 2 Wochen unter den 10 Stärksten bei den Helden. Nächste Woche (Prognose): '"),
 ("'Relevé du ' + fr(HE.date) + ' : ' + L.length + ' membres de LoVS dans le top 200. Le 200e du serveur est à ' + v(HE.seuil) + ' M.'", "'Reading of ' + fr(HE.date) + ': ' + L.length + ' LoVS members in the top 200. The 200th on the server has ' + v(HE.seuil) + 'M.'", "'Stand vom ' + fr(HE.date) + ': ' + L.length + ' LoVS-Mitglieder in den Top 200. Der 200. des Servers hat ' + v(HE.seuil) + ' Mio.'"),
 ("['#', 'Membre', 'Héros', 'Place au serveur']", "['#', 'Member', 'Heroes', 'Server rank']", "['#', 'Mitglied', 'Helden', 'Platz auf dem Server']"),
 ("cell('td', v(h) + ' M')", "cell('td', v(h) + 'M')", "cell('td', v(h) + ' Mio.')"),
 ("rg ? rg + 'e' : '–'", "rg ? '#' + rg : '–'", "rg ? rg + '.' : '–'"),
 ("') · ' + r.v + 'e au VS'", "') · #' + r.v + ' in VS'", "') · ' + r.v + '. im VS'"),
 ("'Champion du VS'", "'VS champion'", "'VS-Champion'"),
 ("x.toLocaleString('fr-FR')", "x.toLocaleString('en-GB')", "x.toLocaleString('de-DE')"),
 ("toLocaleDateString('fr-FR'", "toLocaleDateString('en-GB'", "toLocaleDateString('de-DE'"),
 ("label: 'VS · Armement'", "label: 'VS · Arms race'", "label: 'VS · Wettrüsten'"),
 ("label: 'Astuces'", "label: 'Tips'", "label: 'Tipps'"),
 ("label: 'Développement'", "label: 'Development'", "label: 'Entwicklung'"),
 ("label: 'Cargo'", "label: 'Cargo'", "label: 'Frachtschiff'"),
 ("label: \"Mine d'or\"", "label: 'Gold Mine'", "label: 'Goldmine'"),
 ("a.textContent = '🗺️ Carte'", "a.textContent = '🗺️ Map'", "a.textContent = '🗺️ Karte'"),
 ("label: 'Participation', note: 'Sièges de la semaine, duel VS, aide, dons et éliminations.'", "label: 'Participation', note: 'Sieges of the week, VS duel, help, donations and kills.'", "label: 'Beteiligung', note: 'Belagerungen der Woche, VS-Duell, Hilfe, Spenden und Kills.'"),
 ("`Sièges ${v(r.s)} · ${r.v != null ? 'VS ' + v(r.v) + 'e · ' : r.vh ? 'VS hors top 20 · ' : ''}Aide ${v(r.a)}e · Dons ${v(r.d)}e · Élim. ${v(r.e)}e`", "`Sieges ${v(r.s)} · ${r.v != null ? 'VS #' + v(r.v) + ' · ' : r.vh ? 'VS outside top 20 · ' : ''}Help #${v(r.a)} · Donations #${v(r.d)} · Kills #${v(r.e)}`", "`Belagerungen ${v(r.s)} · ${r.v != null ? 'VS ' + v(r.v) + '. · ' : r.vh ? 'VS außerhalb Top 20 · ' : ''}Hilfe ${v(r.a)}. · Spenden ${v(r.d)}. · Kills ${v(r.e)}.`"),
 ("label: 'Puissance', note: \"Puissance : classement Puissance de l'alliance dans le jeu. Puissance des héros : classement du serveur, connue seulement pour les membres du top 200.\"", "label: 'Power', note: \"Power: the alliance Power ranking in the game. Hero power: server ranking, known only for members in the top 200.\"", "label: 'Stärke', note: \"Stärke: Allianz-Rangliste Stärke im Spiel. Heldenstärke: Server-Rangliste, nur für Mitglieder in den Top 200 bekannt.\""),
 ("`${v(r.p)} M de puissance · `", "`${v(r.p)}M power · `", "`${v(r.p)} Mio. Stärke · `"),
 ("`héros ${v(HEROS[r.n.toLowerCase()][0])} M (${HEROS[r.n.toLowerCase()][1]}e du serveur)`", "`heroes ${v(HEROS[r.n.toLowerCase()][0])}M (#${HEROS[r.n.toLowerCase()][1]} on the server)`", "`Helden ${v(HEROS[r.n.toLowerCase()][0])} Mio. (${HEROS[r.n.toLowerCase()][1]}. auf dem Server)`"),
 ("'héros : hors top 200 du serveur'", "'heroes: outside the server top 200'", "'Helden: außerhalb der Server-Top 200'"),
 ("label: 'Combiné', note: '70 % participation + 30 % puissance.'", "label: 'Combined', note: '70% participation + 30% power.'", "label: 'Kombiniert', note: '70 % Beteiligung + 30 % Stärke.'"),
 ("`Participation ${r.part} · Puissance ${r.puis}`", "`Participation ${r.part} · Power ${r.puis}`", "`Beteiligung ${r.part} · Stärke ${r.puis}`"),
 ("label: 'Coffres'", "label: 'Chests'", "label: 'Truhen'"),
 ("label: 'Règles'", "label: 'Rules'", "label: 'Regeln'"),
 ("`Relevé du ${DATA.date} · ${rows.length} membres`", "`Data from ${DATA.date} · ${rows.length} members`", "`Stand vom ${DATA.date} · ${rows.length} Mitglieder`"),
 ("`Avec ${stock} coffres : ${gagnants} membres récompensés. « 1er dès 12 » = 1er coffre si la ville en a au moins 12. Liste dans l'ordre de la fenêtre « Distribuer des Récompenses » du jeu (R5, R4, R3, R2, R1), pour distribuer ligne par ligne.`", "`With ${stock} chests: ${gagnants} members rewarded. \"1st from 12\" = 1st chest if the city has at least 12. List in the order of the in-game « Distribute Rewards » window (R5, R4, R3, R2, R1), to hand out line by line.`", "`Mit ${stock} Truhen: ${gagnants} Mitglieder belohnt. „1. ab 12“ = 1. Truhe, wenn die Stadt mindestens 12 hat. Liste in der Reihenfolge des Spielfensters „Belohnungen verteilen“ (R5, R4, R3, R2, R1), um Zeile für Zeile zu verteilen.`"),
 ("`Priorité ${prio.get(r)} · 1er dès ${r.seuils[0]} · 2e dès ${r.seuils[1]} · 3e dès ${r.seuils[2]}`", "`Priority ${prio.get(r)} · 1st from ${r.seuils[0]} · 2nd from ${r.seuils[1]} · 3rd from ${r.seuils[2]}`", "`Priorität ${prio.get(r)} · 1. ab ${r.seuils[0]} · 2. ab ${r.seuils[1]} · 3. ab ${r.seuils[2]}`"),
 ("'coffre' + (nb(r) > 1 ? 's' : '')", "'chest' + (nb(r) > 1 ? 's' : '')", "'Truhe' + (nb(r) > 1 ? 'n' : '')"),
 ("'Aucun membre ne correspond.'", "'No member matches.'", "'Kein Mitglied passt.'"),
 ("['😴 Dimanche : repos', \"Pas de duel aujourd'hui. Ne dépense rien d'important, lance tes longs chantiers et prépare lundi.\"]", "['😴 Sunday: rest', \"No duel today. Don't spend anything important, start your long builds and prepare Monday.\"]", "['😴 Sonntag: Ruhetag', \"Heute kein Duell. Gib nichts Wichtiges aus, starte lange Bauten und bereite Montag vor.\"]"),
 ("['🦅 Lundi : Intel, griffon et récolte', \"Dépense ton endurance, fais tes tâches d'Intel, utilise tes noyaux de bête et envoie récolter. Garde tout le reste.\"]", "['🦅 Monday: Intel, griffin and gathering', \"Spend your stamina, do your Intel Tasks, use your Beast Cores and send gatherers. Keep everything else.\"]", "['🦅 Montag: Intel, Greif und Sammeln', \"Gib deine Ausdauer aus, erledige Intel-Aufgaben, nutze Bestienkerne und schick Sammler los. Heb alles andere auf.\"]"),
 ("['🏰 Mardi : château', \"Accélérateurs de construction, wagons et primes UR, tickets d'ouvriers. Termine tes bâtiments aujourd'hui.\"]", "['🏰 Tuesday: castle', \"Construction speed-ups, UR wagons and bounties, worker tickets. Finish your buildings today.\"]", "['🏰 Dienstag: Schloss', \"Baubeschleuniger, UR-Wagen und -Kopfgelder, Arbeitertickets. Schließe deine Gebäude heute ab.\"]"),
 ("['🔬 Mercredi : recherche', \"Accélérateurs de recherche, médailles d'honneur, tâches d'Intel. Termine tes recherches aujourd'hui.\"]", "['🔬 Wednesday: research', \"Research speed-ups, Honor Medals, Intel Tasks. Finish your research today.\"]", "['🔬 Mittwoch: Forschung', \"Forschungsbeschleuniger, Ehrenmedaillen, Intel-Aufgaben. Schließe deine Forschungen heute ab.\"]"),
 ("['🦸 Jeudi : héros', \"C'est le jour des tickets de recrutement, des fragments de héros et des médailles de compétence.\"]", "['🦸 Thursday: heroes', \"The day for recruitment tickets, hero shards and Skill Medals.\"]", "['🦸 Donnerstag: Helden', \"Der Tag für Rekrutierungstickets, Heldenfragmente und Fertigkeitsmedaillen.\"]"),
 ("['🛡️ Vendredi : soldats', \"Entraîne des soldats du plus haut niveau, utilise accélérateurs d'entraînement, wagons et primes UR.\"]", "['🛡️ Friday: soldiers', \"Train top-level soldiers, use training speed-ups, UR wagons and bounties.\"]", "['🛡️ Freitag: Soldaten', \"Trainiere Soldaten der höchsten Stufe, nutze Trainingsbeschleuniger, UR-Wagen und -Kopfgelder.\"]"),
 ("['⚔️ Samedi : combat', \"Journée qui vaut double. Tous les accélérateurs comptent. Suis les consignes des R4 et du R5, bouclier si tu t'absentes.\"]", "['⚔️ Saturday: combat', \"This day counts double. All speed-ups count. Follow the R4s' and R5's instructions, shield up if you are away.\"]", "['⚔️ Samstag: Kampf', \"Der Tag zählt doppelt. Alle Beschleuniger zählen. Folge den Anweisungen der R4 und des R5, Schild, wenn du weg bist.\"]"),
 ("{G: ['Griffon', 1], C: ['Château', 2], R: ['Recherche', 3], H: ['Héros', 4], S: ['Soldats', 5]}", "{G: ['Griffin', 1], C: ['Castle', 2], R: ['Research', 3], H: ['Heroes', 4], S: ['Soldiers', 5]}", "{G: ['Greif', 1], C: ['Schloss', 2], R: ['Forschung', 3], H: ['Helden', 4], S: ['Soldaten', 5]}"),
 ("\"Aujourd'hui · \"", "'Today · '", "'Heute · '"),
 ("'⏱️ Course aux armements en ce moment : '", "'⏱️ Race to Ace right now: '", "'⏱️ Wettrüsten gerade: '"),
 ("' (aligné sur le duel : compte double)'", "' (matches the duel: counts double)'", "' (passt zum Duell: zählt doppelt)'"),
 ("['Dim.', 'Lun.', 'Mar.', 'Mer.', 'Jeu.', 'Ven.', 'Sam.']", "['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']", "['So', 'Mo', 'Di', 'Mi', 'Do', 'Fr', 'Sa']"),
 ("{t: 'Paris', th: 1}", "{t: 'Paris', th: 1}", "{t: 'MEZ', th: 1}"),
 ("{t: (sl * 4 + 1) + ' h', th: 1}", "{t: ['1 am', '5 am', '9 am', '1 pm', '5 pm', '9 pm'][sl], th: 1}", "{t: (sl * 4 + 1) + ' Uhr', th: 1}"),
 ("['Lundi', 'Mardi', 'Mercredi', 'Jeudi', 'Vendredi', 'Samedi', 'Dimanche']", "['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']", "['Montag', 'Dienstag', 'Mittwoch', 'Donnerstag', 'Freitag', 'Samstag', 'Sonntag']"),
 ("' ·  ce soir'", "' · tonight'", "' · heute Abend'"),
 ("' · cargo fait'", "' · cargo done'", "' · erledigt'"),
("' a laissé sa place)'", "' gave up their place)'", "' hat seinen Platz abgegeben)'"),
("' Un capitaine proposé qui laisse sa place passe son tour jusqu’à la semaine suivante.'", "' A proposed captain who gives up their place passes their turn until the following week.'", "' Ein vorgeschlagener Kapitän, der seinen Platz abgibt, setzt bis zur folgenden Woche aus.'"),
 ("['Date', 'Capitaine'].forEach", "['Date', 'Captain'].forEach", "['Datum', 'Kapitän'].forEach"),
 ("'Autres joueurs'", "'Other players'", "'Andere Spieler'"),
 (" · ouvert à tous les volontaires'", " · open to all volunteers'", " · offen für alle Freiwilligen'"),
 (" · prévu au planning'", " · scheduled'", " · laut Plan'"),
 ("'Planning décidé par ' + PL.decide_par + ', du ' + fr(PL.debut) + ' au ' + fr(PL.fin) + '. Ordre de rotation : ' + PL.ordre.join(' → ') + '.'", "'Schedule decided by ' + PL.decide_par + ', from ' + fr(PL.debut) + ' to ' + fr(PL.fin) + '. Rotation order: ' + PL.ordre.join(' → ') + '.'", "'Plan beschlossen von ' + PL.decide_par + ', vom ' + fr(PL.debut) + ' bis ' + fr(PL.fin) + '. Reihenfolge: ' + PL.ordre.join(' → ') + '.'"),
 ("fr(x) + (x === today ? ' · ce soir' : '')", "fr(x) + (x === today ? ' · tonight' : '')", "fr(x) + (x === today ? ' · heute Abend' : '')"),
 ("'– pas de cargo enregistré'", "'– no cargo recorded'", "'– kein Frachtschiff erfasst'"),
 ("'participation ' + r.part + ' / 100'", "'participation ' + r.part + ' / 100'", "'Beteiligung ' + r.part + ' / 100'"),
 ("v(r.p) + ' M de puissance'", "v(r.p) + 'M power'", "v(r.p) + ' Mio. Stärke'"),
 ("' · ensuite : '", "' · next: '", "' · danach: '"),
 ("'Semaine du ' + fr(semaine[0]) + ' au ' + fr(semaine[6]) + \". Classement d'après le relevé du \" + DATA.date + '. Les capitaines déjà passés cette semaine sont écartés des propositions.'", "'Week from ' + fr(semaine[0]) + ' to ' + fr(semaine[6]) + '. Ranking based on the data from ' + DATA.date + '. Captains who already sailed this week are left out of the proposals.'", "'Woche von ' + fr(semaine[0]) + ' bis ' + fr(semaine[6]) + '. Rangliste nach dem Stand vom ' + DATA.date + '. Kapitäne, die diese Woche schon dran waren, werden bei den Vorschlägen ausgelassen.'"),
 ("'Aucun cargo enregistré pour le moment.'", "'No cargo recorded yet.'", "'Noch kein Frachtschiff erfasst.'"),
 ("['Date', 'Capitaine', 'De nouveau possible']", "['Date', 'Captain', 'Possible again']", "['Datum', 'Kapitän', 'Wieder möglich']"),
 ("'✅ oui, depuis le '", "'✅ yes, since '", "'✅ ja, seit '"),
 ("'⏳ à partir du '", "'⏳ from '", "'⏳ ab '"),
 ("'Impossible de charger le classement, réessaie dans un instant.'", "'Could not load the ranking, try again in a moment.'", "'Die Rangliste konnte nicht geladen werden, versuch es gleich noch einmal.'"),
 ("fetch('data.json?v='", "fetch('../data.json?v='", "fetch('../data.json?v='"),
 ("fetch('cargo.json?v='", "fetch('../cargo.json?v='", "fetch('../cargo.json?v='"),
 ("function main(DATA, CARGO) {", "function main(DATA, CARGO) {\nDATA.date = trDate(DATA.date); (DATA.historique || []).forEach(h => h.date = trDate(h.date));", "function main(DATA, CARGO) {\nDATA.date = trDate(DATA.date); (DATA.historique || []).forEach(h => h.date = trDate(h.date));"),
 ("' Évolution depuis le relevé du ' + HIST[0].date + '.'", "' Trend since the reading of ' + HIST[0].date + '.'", "' Entwicklung seit der Ablesung vom ' + HIST[0].date + '.'"),
 ("{txt: 'nouveau', cls: ''}", "{txt: 'new', cls: ''}", "{txt: 'neu', cls: ''}"),
 ("fetch('vs.json?v='", "fetch('../vs.json?v='", "fetch('../vs.json?v='"),
 ("label: 'Points VS'", "label: 'VS points'", "label: 'VS-Punkte'"),
 ("'Pas encore de relevé des points VS.'", "'No VS points reading yet.'", "'Noch kein Stand der VS-Punkte.'"),
 ("(x / 1e6).toLocaleString('fr-FR'", "(x / 1e6).toLocaleString('en-GB'", "(x / 1e6).toLocaleString('de-DE'"),
 ("'Classement hebdo du duel d\\'alliance, semaine du '", "'Weekly Alliance Duel ranking, week of '", "'Wochenrangliste des Allianzduells, Woche vom '"),
 ("', relevé du '", "', read on '", "', Stand vom '"),
 ("' à ' + W.releve.slice(11)", "' at ' + W.releve.slice(11)", "' um ' + W.releve.slice(11)"),
 ("' (classement final). '", "' (final ranking). '", "' (Endstand). '"),
 ("' (duel en cours). '", "' (duel still running). '", "' (Duell läuft noch). '"),
 ("'Alliance : ' + M1(tot) + ' M de points au total, médiane ' + M1(med) + ' M, ' + zero + ' membre(s) à 0 point.'", "'Alliance: ' + M1(tot) + 'M points in total, median ' + M1(med) + 'M, ' + zero + ' member(s) on 0 points.'", "'Allianz: insgesamt ' + M1(tot) + ' Mio. Punkte, Median ' + M1(med) + ' Mio., ' + zero + ' Mitglied(er) mit 0 Punkten.'"),
 ("' ▲/▼ = écart avec la semaine du '", "' ▲/▼ = change from the week of '", "' ▲/▼ = Unterschied zur Woche vom '"),
 ("' Le suivi semaine par semaine (▲/▼ et 📈) commence au prochain relevé.'", "' Week-by-week tracking (▲/▼ and 📈) starts with the next reading.'", "' Die Entwicklung Woche für Woche (▲/▼ und 📈) beginnt mit dem nächsten Stand.'"),
 ("'⚪ 0 point' : p >= med ? '🟢 au-dessus de la médiane' : p >= med / 4 ? '🟠 sous la médiane' : '🔴 moins du quart de la médiane'", "'⚪ 0 points' : p >= med ? '🟢 above the median' : p >= med / 4 ? '🟠 below the median' : '🔴 under a quarter of the median'", "'⚪ 0 Punkte' : p >= med ? '🟢 über dem Median' : p >= med / 4 ? '🟠 unter dem Median' : '🔴 unter einem Viertel des Medians'"),
 ("' % du 1er · '", "'% of the leader · '", "' % des Ersten · '"),
 ("'M pts'", "'M pts'", "'Mio. Pkt.'"),
 ("unit = tab === 'puis' ? ' M' : ''", "unit = tab === 'puis' ? 'M' : ''", "unit = tab === 'puis' ? ' Mio.' : ''"),
 ("' Cette semaine : les plus forts en héros, comme avant.'", "' This week: the strongest in heroes, as before.'", "' Diese Woche: die Stärksten bei den Helden, wie bisher.'"),
 ("' À partir du lundi 21 décembre : rotation entre les membres du top 200 du serveur en puissance des héros.'", "' From Monday 21 December: rotation among the members in the server top 200 for hero power.'", "' Ab Montag, 21. Dezember: Rotation unter den Mitgliedern in den Top 200 des Servers bei der Heldenstärke.'"),
 ("' Lundi → vendredi : rotation entre les 10 membres les plus forts en puissance des héros.'", "' Monday → Friday: rotation among the 10 strongest members in hero power.'", "' Montag → Freitag: Rotation unter den 10 stärksten Mitgliedern bei der Heldenstärke.'"),
 ("' · dernier tour en semaine : '", "' · last weekday turn: '", "' · letzter Einsatz unter der Woche: '"),
 ("' · pas encore capitaine en semaine'", "' · not yet a weekday captain'", "' · noch nie Kapitän unter der Woche'"),
 ("' M de héros'", "'M hero power'", "' Mio. Heldenstärke'"),
 ("' M de héros (estimé)'", "'M hero power (estimated)'", "' Mio. Heldenstärke (geschätzt)'"),
]
JS_TR = { "' (échange avec ' + cede[d] + ')'": "' (' + cede[d] + ' ile değişim)'",
 "'🔁 Rotation sur 2 semaines entre les 10 plus forts en héros. Semaine suivante (prévision) : '": "'🔁 Kahramanlarda en güçlü 10 üye arasında 2 haftalık sıra. Sonraki hafta (tahmin): '",
 "'Relevé du ' + fr(HE.date) + ' : ' + L.length + ' membres de LoVS dans le top 200. Le 200e du serveur est à ' + v(HE.seuil) + ' M.'": "fr(HE.date) + ' ölçümü: ilk 200 içinde ' + L.length + ' LoVS üyesi. Sunucunun 200. oyuncusu ' + v(HE.seuil) + ' M.'",
 "['#', 'Membre', 'Héros', 'Place au serveur']": "['#', 'Üye', 'Kahramanlar', 'Sunucu sırası']",
 "cell('td', v(h) + ' M')": "cell('td', v(h) + ' M')",
 "rg ? rg + 'e' : '–'": "rg ? rg + '.' : '–'",
  # fragment français exact → turc (même ordre que JS)
 "') · ' + r.v + 'e au VS'": "') · VS ' + r.v + '.'",
 "'Champion du VS'": "'VS şampiyonu'",
 "x.toLocaleString('fr-FR')": "x.toLocaleString('tr-TR')",
 "toLocaleDateString('fr-FR'": "toLocaleDateString('tr-TR'",
 "label: 'VS · Armement'": "label: 'VS · Silahlanma'",
 "label: 'Astuces'": "label: 'İpuçları'",
 "label: 'Développement'": "label: 'Gelişim'",
 "label: 'Cargo'": "label: 'Kargo'",
 "label: \"Mine d'or\"": "label: 'Altın Madeni'",
 "a.textContent = '🗺️ Carte'": "a.textContent = '🗺️ Harita'",
 "label: 'Participation', note: 'Sièges de la semaine, duel VS, aide, dons et éliminations.'": "label: 'Katılım', note: 'Haftanın kuşatmaları, VS düellosu, yardım, bağış ve öldürmeler.'",
 "`Sièges ${v(r.s)} · ${r.v != null ? 'VS ' + v(r.v) + 'e · ' : r.vh ? 'VS hors top 20 · ' : ''}Aide ${v(r.a)}e · Dons ${v(r.d)}e · Élim. ${v(r.e)}e`": "`Kuşatma ${v(r.s)} · ${r.v != null ? 'VS ' + v(r.v) + '. · ' : r.vh ? 'VS ilk 20 dışında · ' : ''}Yardım ${v(r.a)}. · Bağış ${v(r.d)}. · Öldürme ${v(r.e)}.`",
 "label: 'Puissance', note: \"Puissance : classement Puissance de l'alliance dans le jeu. Puissance des héros : classement du serveur, connue seulement pour les membres du top 200.\"": "label: 'Güç', note: 'Güç: oyundaki ittifak Güç sıralaması. Kahraman gücü: sunucu sıralaması, yalnızca ilk 200 içindeki üyeler için biliniyor.'",
 "`${v(r.p)} M de puissance · `": "`${v(r.p)} M güç · `",
 "`héros ${v(HEROS[r.n.toLowerCase()][0])} M (${HEROS[r.n.toLowerCase()][1]}e du serveur)`": "`kahramanlar ${v(HEROS[r.n.toLowerCase()][0])} M (sunucuda ${HEROS[r.n.toLowerCase()][1]}.)`",
 "'héros : hors top 200 du serveur'": "'kahramanlar: sunucu ilk 200 dışında'",
 "label: 'Combiné', note: '70 % participation + 30 % puissance.'": "label: 'Birleşik', note: '%70 katılım + %30 güç.'",
 "`Participation ${r.part} · Puissance ${r.puis}`": "`Katılım ${r.part} · Güç ${r.puis}`",
 "label: 'Coffres'": "label: 'Sandıklar'",
 "label: 'Règles'": "label: 'Kurallar'",
 "`Relevé du ${DATA.date} · ${rows.length} membres`": "`Ölçüm: ${DATA.date} · ${rows.length} üye`",
 "`Avec ${stock} coffres : ${gagnants} membres récompensés. « 1er dès 12 » = 1er coffre si la ville en a au moins 12. Liste dans l'ordre de la fenêtre « Distribuer des Récompenses » du jeu (R5, R4, R3, R2, R1), pour distribuer ligne par ligne.`": "`${stock} sandıkla: ${gagnants} üye ödüllendirildi. \"1. sandık ≥ 12\" = şehirde en az 12 sandık varsa 1. sandık. Liste, oyundaki « Ödülleri Dağıt » penceresinin sırasında (R5, R4, R3, R2, R1), satır satır dağıtmak için.`",
 "`Priorité ${prio.get(r)} · 1er dès ${r.seuils[0]} · 2e dès ${r.seuils[1]} · 3e dès ${r.seuils[2]}`": "`Öncelik ${prio.get(r)} · 1. sandık ≥ ${r.seuils[0]} · 2. ≥ ${r.seuils[1]} · 3. ≥ ${r.seuils[2]}`",
 "'coffre' + (nb(r) > 1 ? 's' : '')": "'sandık' + (nb(r) > 1 ? '' : '')",
 "'Aucun membre ne correspond.'": "'Eşleşen üye yok.'",
 "['😴 Dimanche : repos', \"Pas de duel aujourd'hui. Ne dépense rien d'important, lance tes longs chantiers et prépare lundi.\"]": "['😴 Pazar: dinlenme', \"Bugün düello yok. Önemli hiçbir şey harcama, uzun inşaatlarını başlat ve pazartesiyi hazırla.\"]",
 "['🦅 Lundi : Intel, griffon et récolte', \"Dépense ton endurance, fais tes tâches d'Intel, utilise tes noyaux de bête et envoie récolter. Garde tout le reste.\"]": "['🦅 Pazartesi: İstihbarat, grifon ve toplama', \"Dayanıklılığını harca, İstihbarat Görevlerini yap, Canavar Çekirdeklerini kullan ve toplayıcı gönder. Geri kalan her şeyi sakla.\"]",
 "['🏰 Mardi : château', \"Accélérateurs de construction, wagons et primes UR, tickets d'ouvriers. Termine tes bâtiments aujourd'hui.\"]": "['🏰 Salı: kale', \"İnşaat hızlandırıcıları, UR vagonlar ve ödüller, işçi biletleri. Binalarını bugün bitir.\"]",
 "['🔬 Mercredi : recherche', \"Accélérateurs de recherche, médailles d'honneur, tâches d'Intel. Termine tes recherches aujourd'hui.\"]": "['🔬 Çarşamba: araştırma', \"Araştırma hızlandırıcıları, Onur Madalyaları, İstihbarat Görevleri. Araştırmalarını bugün bitir.\"]",
 "['🦸 Jeudi : héros', \"C'est le jour des tickets de recrutement, des fragments de héros et des médailles de compétence.\"]": "['🦸 Perşembe: kahramanlar', \"Askere alma biletleri, kahraman parçaları ve Yetenek Madalyaları günü.\"]",
 "['🛡️ Vendredi : soldats', \"Entraîne des soldats du plus haut niveau, utilise accélérateurs d'entraînement, wagons et primes UR.\"]": "['🛡️ Cuma: askerler', \"En yüksek seviyeden asker eğit, eğitim hızlandırıcıları, UR vagonlar ve ödüller kullan.\"]",
 "['⚔️ Samedi : combat', \"Journée qui vaut double. Tous les accélérateurs comptent. Suis les consignes des R4 et du R5, bouclier si tu t'absentes.\"]": "['⚔️ Cumartesi: savaş', \"Bu gün çift sayılır. Tüm hızlandırıcılar sayılır. R4'lerin ve R5'in talimatlarına uy, yoksan kalkan aç.\"]",
 "{G: ['Griffon', 1], C: ['Château', 2], R: ['Recherche', 3], H: ['Héros', 4], S: ['Soldats', 5]}": "{G: ['Grifon', 1], C: ['Kale', 2], R: ['Araştırma', 3], H: ['Kahramanlar', 4], S: ['Askerler', 5]}",
 "\"Aujourd'hui · \"": "'Bugün · '",
 "'⏱️ Course aux armements en ce moment : '": "'⏱️ Şu anda Race to Ace: '",
 "' (aligné sur le duel : compte double)'": "' (düelloyla aynı: çift sayılır)'",
 "['Dim.', 'Lun.', 'Mar.', 'Mer.', 'Jeu.', 'Ven.', 'Sam.']": "['Paz', 'Pzt', 'Sal', 'Çar', 'Per', 'Cum', 'Cmt']",
 "{t: 'Paris', th: 1}": "{t: 'Paris', th: 1}",
 "{t: (sl * 4 + 1) + ' h', th: 1}": "{t: String(sl * 4 + 1).padStart(2, '0') + ':00', th: 1}",
 "['Lundi', 'Mardi', 'Mercredi', 'Jeudi', 'Vendredi', 'Samedi', 'Dimanche']": "['Pazartesi', 'Salı', 'Çarşamba', 'Perşembe', 'Cuma', 'Cumartesi', 'Pazar']",
 "' ·  ce soir'": "' · bu akşam'",
 "' · cargo fait'": "' · kargo yapıldı'",
 "' a laissé sa place)'": "' yerini bıraktı)'",
 "' Un capitaine proposé qui laisse sa place passe son tour jusqu’à la semaine suivante.'": "' Yerini bırakan önerilen kaptan, bir sonraki haftaya kadar sırasını kaybeder.'",
 "['Date', 'Capitaine'].forEach": "['Tarih', 'Kaptan'].forEach",
 "'Autres joueurs'": "'Diğer oyuncular'",
 " · ouvert à tous les volontaires'": " · tüm gönüllülere açık'",
 " · prévu au planning'": " · planlandı'",
 "'Planning décidé par ' + PL.decide_par + ', du ' + fr(PL.debut) + ' au ' + fr(PL.fin) + '. Ordre de rotation : ' + PL.ordre.join(' → ') + '.'": "'Planı belirleyen: ' + PL.decide_par + ', ' + fr(PL.debut) + ' – ' + fr(PL.fin) + '. Sıra: ' + PL.ordre.join(' → ') + '.'",
 "fr(x) + (x === today ? ' · ce soir' : '')": "fr(x) + (x === today ? ' · bu akşam' : '')",
 "'– pas de cargo enregistré'": "'– kayıtlı kargo yok'",
 "'participation ' + r.part + ' / 100'": "'katılım ' + r.part + ' / 100'",
 "v(r.p) + ' M de puissance'": "v(r.p) + ' M güç'",
 "' · ensuite : '": "' · sonra: '",
 "'Semaine du ' + fr(semaine[0]) + ' au ' + fr(semaine[6]) + \". Classement d'après le relevé du \" + DATA.date + '. Les capitaines déjà passés cette semaine sont écartés des propositions.'": "'Hafta: ' + fr(semaine[0]) + ' – ' + fr(semaine[6]) + '. Sıralama şu ölçüme göre: ' + DATA.date + '. Bu hafta zaten kaptan olanlar önerilerden çıkarılır.'",
 "'Aucun cargo enregistré pour le moment.'": "'Henüz kayıtlı kargo yok.'",
 "['Date', 'Capitaine', 'De nouveau possible']": "['Tarih', 'Kaptan', 'Yeniden mümkün']",
 "'✅ oui, depuis le '": "'✅ evet, şu tarihten beri: '",
 "'⏳ à partir du '": "'⏳ şu tarihten itibaren: '",
 "'Impossible de charger le classement, réessaie dans un instant.'": "'Sıralama yüklenemedi, birazdan tekrar dene.'",
 "fetch('data.json?v='": "fetch('../data.json?v='",
 "fetch('cargo.json?v='": "fetch('../cargo.json?v='",
 "function main(DATA, CARGO) {": "function main(DATA, CARGO) {\nDATA.date = trDate(DATA.date); (DATA.historique || []).forEach(h => h.date = trDate(h.date));",
 "' Évolution depuis le relevé du ' + HIST[0].date + '.'": "' Şu ölçümden beri gidişat: ' + HIST[0].date + '.'",
 "{txt: 'nouveau', cls: ''}": "{txt: 'yeni', cls: ''}",
 "fetch('vs.json?v='": "fetch('../vs.json?v='",
 "label: 'Points VS'": "label: 'VS puanları'",
 "'Pas encore de relevé des points VS.'": "'Henüz VS puanı ölçümü yok.'",
 "(x / 1e6).toLocaleString('fr-FR'": "(x / 1e6).toLocaleString('tr-TR'",
 "'Classement hebdo du duel d\\'alliance, semaine du '": "'Haftalık İttifak Düellosu sıralaması, hafta başı '",
 "', relevé du '": "', ölçüm '",
 "' à ' + W.releve.slice(11)": "' saat ' + W.releve.slice(11)",
 "' (classement final). '": "' (son sıralama). '",
 "' (duel en cours). '": "' (düello sürüyor). '",
 "'Alliance : ' + M1(tot) + ' M de points au total, médiane ' + M1(med) + ' M, ' + zero + ' membre(s) à 0 point.'": "'İttifak: toplam ' + M1(tot) + ' M puan, medyan ' + M1(med) + ' M, 0 puanlı üye: ' + zero + '.'",
 "' ▲/▼ = écart avec la semaine du '": "' ▲/▼ = şu haftaya göre fark: '",
 "' Le suivi semaine par semaine (▲/▼ et 📈) commence au prochain relevé.'": "' Haftalık takip (▲/▼ ve 📈) bir sonraki ölçümle başlar.'",
 "'⚪ 0 point' : p >= med ? '🟢 au-dessus de la médiane' : p >= med / 4 ? '🟠 sous la médiane' : '🔴 moins du quart de la médiane'": "'⚪ 0 puan' : p >= med ? '🟢 medyanın üstünde' : p >= med / 4 ? '🟠 medyanın altında' : '🔴 medyanın dörtte birinden az'",
 "' % du 1er · '": "' % (1.ye göre) · '",
 "'M pts'": "'M puan'",
 "unit = tab === 'puis' ? ' M' : ''": "unit = tab === 'puis' ? ' M' : ''",
 "' Cette semaine : les plus forts en héros, comme avant.'": "' Bu hafta: kahramanlarda en güçlüler, eskisi gibi.'",
 "' À partir du lundi 21 décembre : rotation entre les membres du top 200 du serveur en puissance des héros.'": "' 21 Aralık pazartesiden itibaren: kahraman gücünde sunucunun ilk 200 oyuncusu içindeki üyeler arasında sıra.'",
 "' Lundi → vendredi : rotation entre les 10 membres les plus forts en puissance des héros.'": "' Pazartesi → cuma: kahraman gücünde en güçlü 10 üye arasında sıra.'",
 "' · dernier tour en semaine : '": "' · son hafta içi sırası: '",
 "' · pas encore capitaine en semaine'": "' · henüz hafta içi kaptan olmadı'",
 "' M de héros'": "' M kahraman gücü'",
 "' M de héros (estimé)'": "' M kahraman gücü (tahmini)'",
}
MONTHS = {'en': ['January','February','March','April','May','June','July','August','September','October','November','December'],
          'tr': ['Ocak','Şubat','Mart','Nisan','Mayıs','Haziran','Temmuz','Ağustos','Eylül','Ekim','Kasım','Aralık'],
          'de': ['Januar','Februar','März','April','Mai','Juni','Juli','August','September','Oktober','November','Dezember']}
TRDATE = {  # « 13 novembre 2026 à 13 h 35 » → date dans la langue
 'en': "function trDate(s){const M=%s,F=['janvier','février','mars','avril','mai','juin','juillet','août','septembre','octobre','novembre','décembre'];const m=/^(\\d+)(?:er)? (\\S+) (\\d+)(?: à (\\d+) h ?(\\d*))?/.exec(s);if(!m)return s;const i=F.indexOf(m[2]);if(i<0)return s;return m[1]+' '+M[i]+' '+m[3]+(m[4]?' at '+m[4]+':'+(m[5]||'00').padStart(2,'0')+' (Paris time)':'');}\n",
 'tr': "function trDate(s){const M=%s,F=['janvier','février','mars','avril','mai','juin','juillet','août','septembre','octobre','novembre','décembre'];const m=/^(\\d+)(?:er)? (\\S+) (\\d+)(?: à (\\d+) h ?(\\d*))?/.exec(s);if(!m)return s;const i=F.indexOf(m[2]);if(i<0)return s;return m[1]+' '+M[i]+' '+m[3]+(m[4]?', '+m[4].padStart(2,'0')+':'+(m[5]||'00').padStart(2,'0')+' (Paris saati)':'');}\n",
 'de': "function trDate(s){const M=%s,F=['janvier','février','mars','avril','mai','juin','juillet','août','septembre','octobre','novembre','décembre'];const m=/^(\\d+)(?:er)? (\\S+) (\\d+)(?: à (\\d+) h ?(\\d*))?/.exec(s);if(!m)return s;const i=F.indexOf(m[2]);if(i<0)return s;return m[1]+'. '+M[i]+' '+m[3]+(m[4]?' um '+m[4]+':'+(m[5]||'00').padStart(2,'0')+' Uhr (MEZ)':'');}\n"}
ATTR = [('placeholder="Chercher un membre"', 'placeholder="Find a member"', 'placeholder="Mitglied suchen"', 'placeholder="Üye ara"'),
        ('aria-label="Chercher un membre"', 'aria-label="Find a member"', 'aria-label="Mitglied suchen"', 'aria-label="Üye ara"'),
        ('aria-label="Filtrer par rang"', 'aria-label="Filter by rank"', 'aria-label="Nach Rang filtern"', 'aria-label="Rütbeye göre süz"'),
        ('aria-label="Langue"', 'aria-label="Language"', 'aria-label="Sprache"', 'aria-label="Dil"')]
TITLE = {'en': 'LoVS – tips, rankings and rules', 'de': 'LoVS – Tipps, Rangliste und Regeln', 'tr': 'LoVS – ipuçları, sıralama ve kurallar'}
LANGS = (('fr', '../', 'Français'), ('en', '../en/', 'English'), ('de', '../de/', 'Deutsch'), ('tr', '../tr/', 'Türkçe'))
NAVLABEL = {'en': 'Language', 'de': 'Sprache', 'tr': 'Dil'}
problems = []
for col, lang in ((1, 'en'), (2, 'de'), (3, 'tr')):
    D = {norm(k): norm(v) for k, v in json.load(open(os.path.join(ROOT, 'i18n', lang + '.json'), encoding='utf-8')).items()}
    missing = []; parts = []
    for o in out:
        if isinstance(o, str): parts.append(o); continue
        lead, i, trail = o
        key, found = strip_attrs(segs[i])
        tr = D.get(key)
        if tr is None:
            tr = key
            if re.search(r'[a-zà-ÿ]{3}', re.sub(r'<[^>]+>', '', key)) and not re.fullmatch(r'(<[^>]+>|Français|English|Deutsch|Türkçe|\s)+', key): missing.append(key)
        tr = re.sub(r'<(\w+)#(\d+)>', lambda m: found[int(m.group(2))], tr)
        parts.append(lead + tr + trail)
    html = ''.join(parts)
    for t in ATTR:
        if t[0] in html: html = html.replace(t[0], t[col])
    html = re.sub(r'<nav class="lang"[^>]*>.*?</nav>', '<nav class="lang" aria-label="%s">' % NAVLABEL[lang] +
        ''.join('<a href="%s"%s>%s</a>' % (h, ' aria-current="true"' if l == lang else '', n) for l, h, n in LANGS) + '</nav>', html, flags=re.S)
    js = tail
    for t in JS:
        if t[0] not in js: problems.append('%s : fragment de script introuvable : %s' % (lang, t[0][:70]))
        if lang == 'tr' and t[0] not in JS_TR: problems.append('tr : fragment de script sans traduction turque (JS_TR) : %s' % t[0][:70])
        js = js.replace(t[0], JS_TR.get(t[0], t[0]) if lang == 'tr' else t[col])
    js = js.replace('<script>\n', '<script>\n' + TRDATE[lang] % json.dumps(MONTHS[lang], ensure_ascii=False), 1)
    h = head.replace('<html lang="fr">', '<html lang="%s">' % lang)
    h = re.sub(r'<title>.*?</title>', '<title>%s</title>' % TITLE[lang], h)
    os.makedirs(os.path.join(ROOT, lang), exist_ok=True)
    open(os.path.join(ROOT, lang, 'index.html'), 'w', encoding='utf-8').write(h + html + js)
    print('%s : %d blocs, %d sans traduction' % (lang, len(segs), len(missing)))
    for m in missing: problems.append('%s : pas de traduction pour : %s' % (lang, m[:110]))
for p in problems: print('  !', p)
sys.exit(1 if problems else 0)
