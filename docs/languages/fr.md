# French

<!-- agent-hint
covers: what the French file reads, its varieties, options, sources and limits.
source: text2spoken/lang/fr.py, tests/data/fr.tsv
generated: no
verify: `python scripts/check_doc_page.py docs/languages/fr.md`
see: it.md, ../how-it-reads.md
-->

The file `text2spoken/lang/fr.py` reads French. Its number words come from the numtag writer for the tag.

## What it reads

The file reads cardinals, ordinals, decimals, fractions, ranges, expressions, percentages and per mille, money, measures, times, dates, years, telephone numbers, colours, Roman numerals, abbreviations, idioms and lexicon entries. It does not read addresses, symbols, emoji, letter codes or identifiers.

A number that ends in 1 says *un* or *une* with its noun. The gender comes from the hint of the caller, then from the words after the number, then from `default_gender`, and then from the file, which is masculine. A unit and a currency carry their own gender.

The gender of a noun comes from a noun list of the English Wiktionary, in the file `data/wiktionary/fr_noun_genders.json` (CC BY-SA 4.0), with the gender of the French Wiktionary where the two disagree, as for *bobsleigh*. A plural reads through its singular. A noun that the list gives both genders, such as *livre* or *élève*, takes the masculine of the file, and the table `feminine_nouns` names the few such nouns that count things only as feminine nouns, such as *page* and *orange*. An adjective before the noun, such as *belle*, *grande* or *petite*, gives the gender that its form marks, and *jeune*, which marks none, passes to the noun. After *des*, or *de* and a plural determiner, the noun after them decides, as in *une des filles*. A function word after the number, such as *de*, *par* or *plus*, gives no gender, so `default_gender` decides. A number after a singular determiner, as in *le 21*, or after a determiner and a word, as in *le joueur 1*, names a numeral or a numéro and takes no gender from the word after it, unless a plural word follows, which it counts, as in *le film 21 fois*.

| Written | Tag | Spoken |
| --- | --- | --- |
| `Il y a 21 pommes.` | `fr-FR` | Il y a vingt-et-une pommes. |
| `Il y a 21 tonnes.` | `fr-FR` | Il y a vingt-et-une tonnes. |
| `Il y a 1 idée.` | `fr-FR` | Il y a une idée. |
| `Il y a 1 belle maison.` | `fr-FR` | Il y a une belle maison. |
| `Il y a 1 jeune fille.` | `fr-FR` | Il y a une jeune fille. |
| `Il y a 1 livre.` | `fr-FR` | Il y a un livre. |
| `C'est 1 des filles.` | `fr-FR` | C'est une des filles. |
| `Le joueur 1 marque un but.` | `fr-FR` | Le joueur un marque un but. |
| `Il a vu le film 21 fois.` | `fr-FR` | Il a vu le film vingt-et-une fois. |
| `Il y a 80 places.` | `fr-FR` | Il y a quatre-vingts places. |
| `Il y a 280 places.` | `fr-FR` | Il y a deux cent quatre-vingts places. |
| `Rendez-vous à 21 h.` | `fr-FR` | Rendez-vous à vingt-et-une heures. |
| `Rendez-vous à 14h30.` | `fr-FR` | Rendez-vous à quatorze heures trente. |
| `Rendez-vous à 14:30.` | `fr-FR` | Rendez-vous à quatorze heures trente. |
| `Il est 7 h 30.` | `fr-FR` | Il est sept heures trente. |
| `Il est 12 h.` | `fr-FR` | Il est midi. |
| `Il dort 12 h.` | `fr-FR` | Il dort douze heures. |
| `C'est la 1re fois.` | `fr-FR` | C'est la première fois. |
| `Le 21e siècle avance.` | `fr-FR` | Le vingt-et-unième siècle avance. |
| `Le XXe siècle finit.` | `fr-FR` | Le vingtième siècle finit. |
| `Le roi Louis XIV règne.` | `fr-FR` | Le roi Louis quatorze règne. |
| `Rendez-vous le 10/11/2026.` | `fr-FR` | Rendez-vous le dix novembre deux mille vingt-six. |
| `Il part le 1er mars.` | `fr-FR` | Il part le premier mars. |
| `Il part le 1ᵉʳ mars.` | `fr-FR` | Il part le premier mars. |
| `Il habite au 2ᵉ étage.` | `fr-FR` | Il habite au deuxième étage. |
| `Cela coûte 3,50 €.` | `fr-FR` | Cela coûte trois euros cinquante. |
| `Cela coûte 0,50 €.` | `fr-FR` | Cela coûte cinquante centimes. |
| `Il gagne 1 000 000 €.` | `fr-FR` | Il gagne un million d'euros. |
| `Il gagne 1 million €.` | `fr-FR` | Il gagne un million d'euros. |
| `Cela coûte 5 €/mois.` | `fr-FR` | Cela coûte cinq euros par mois. |
| `Il fait 6 °C.` | `fr-FR` | Il fait six degrés. |
| `Le réseau fournit 220 V.` | `fr-FR` | Le réseau fournit deux cent vingt volts. |
| `Il pèse 3,5 kg.` | `fr-FR` | Il pèse trois virgule cinq kilos. |
| `Il pèse 3,14159 kg.` | `fr-FR` | Il pèse trois virgule un quatre un cinq neuf kilos. |
| `Le prix monte de 50 %.` | `fr-FR` | Le prix monte de cinquante pour cent. |
| `Le taux est de 5 ‰.` | `fr-FR` | Le taux est de cinq pour mille. |
| `Il prend 1/2 heure.` | `fr-FR` | Il prend une demi heure. |
| `Il y a 12 1/2.` | `fr-FR` | Il y a douze et demi. |
| `Il mange 3/4 du gâteau.` | `fr-FR` | Il mange trois quarts du gâteau. |
| `Il faut 5-8 kg.` | `fr-FR` | Il faut cinq à huit kilos. |
| `Appelez le 06 12 34 56 78.` | `fr-FR` | Appelez le zéro six douze trente-quatre cinquante-six soixante-dix-huit. |
| `Composez 112 ici.` | `fr-FR` | Composez cent douze ici. |
| `M. Dupont et Mme Martin arrivent.` | `fr-FR` | Monsieur Dupont et Madame Martin arrivent. |
| `Le Dr Martin habite à St-Denis.` | `fr-FR` | Le Docteur Martin habite à Saint-Denis. |
| `Lisez le n° 5.` | `fr-FR` | Lisez le numéro cinq. |
| `César meurt en 44 av. J.-C. à Rome.` | `fr-FR` | César meurt en quarante-quatre avant Jésus-Christ à Rome. |
| `Voir Me Dupond, bd Haussmann.` | `fr-FR` | Voir Maître Dupond, boulevard Haussmann. |
| `Il pèse env. 3 kg (cf. p. 2).` | `fr-FR` | Il pèse environ trois kilos (confer page deux). |

### Everyday forms

Messages, timetables and recipes write short forms. French reads most of them as a speaker says them, and the notes name those that stay as written. A name such as `date_leads` is a word list of the language data: `python -m text2spoken.export fr` prints every list.

| Written | Tag | Spoken | Note |
| --- | --- | --- | --- |
| `Il est 9 h 20 min à Montréal.` | `fr-CA` | Il est neuf heures vingt à Montréal. | The short form without *minutes* after an hour is usual. `2 h 1 min` keeps *une minute*. |
| `Le film dure 2 h 28 min.` | `fr-FR` | Le film dure deux heures vingt-huit. | A duration takes the same short form. |
| `Le film dure 2 heures 28 minutes.` | `fr-FR` | Le film dure deux heures vingt-huit minutes. | Written in full, the duration keeps *minutes*. |
| `Le trajet dure 1 h 20 min.` | `fr-FR` | Le trajet dure une heure vingt. | A duration reads so too. |
| `Minuterie de 9 min 20 s.` | `fr-FR` | Minuterie de neuf minutes vingt secondes. | With no hour, the minutes keep their name. |
| `Il est 9:20 à Montréal.` | `fr-CA` | Il est neuf heures vingt à Montréal. | `il est` names a clock time. |
| `Ouvert de 9:20 à 10:45.` | `fr-FR` | Ouvert de neuf heures vingt à dix heures quarante-cinq. | |
| `Fermé à partir de 1 h.` | `fr-FR` | Fermé à partir d'une heure. | *De* elides before *un* and *une* in a time, a measure, a sum of money and a counted noun. |
| `Elle mesure 1m70.` | `fr-FR` | Elle mesure un mètre soixante-dix. | |
| `Le score est de 3-1.` | `fr-FR` | Le score est de trois à un. | A score needs a word of `score_words`. |
| `On part mar. 29 déc.` | `fr-FR` | On part mardi vingt-neuf décembre. | A day of the week needs evidence, such as a date. |
| `Les règles du jeu.` | `fr-FR` | stays as written | *Jeu* and *mer* are nouns too, so they need a date after their full stop, a second day, as in `du lun. au jeu.`, or an hour after it. The hour expands the day when `à` stands before it, as in `mer. à 9h`, or when no word stands before the day, as in `Mer. 9h`. With `de` before the hour and a word before the day, the day stays as written. |
| `On se voit mer. à 9h.` | `fr-FR` | On se voit mercredi à neuf heures. | An hour with `à` after the full stop expands the day. |
| `On se voit jeu. à 9h.` | `fr-FR` | On se voit jeudi à neuf heures. | An hour with `à` expands `jeu.` too. |
| `Mer. 9h.` | `fr-FR` | Mercredi neuf heures. | No word stands before the day. |
| `On se voit mer. de 9h.` | `fr-FR` | On se voit mer. de neuf heures. | With `de` and a word before the day, the day stays as written and the hour reads. |
| `Fermé du 24-26 déc.` | `fr-FR` | Fermé du vingt-quatre au vingt-six décembre. | After *du*, the second day takes *au*. `les 24-25 novembre` stays as written: two days or a period. |
| `Fermé du 24/12 au 02/01.` | `fr-FR` | Fermé du vingt-quatre décembre au deux janvier. | A day and a month of two digits each, after a word of `date_leads`. |
| `Rendez-vous le 3/12.` | `fr-FR` | Rendez-vous le trois décembre. | Before the months 11 and 12, a day of one digit needs `le`, a second day, as in `du 3/12 au 5/12`, or a day of the week other than `jeu.` and `mer.` before it. Before month 10, a day up to 10 needs a day of the week before it, or an hour or `au matin` after it, because `8/10` is also a mark. Any other pair reads as a fraction when no unit follows it, the first number is the smaller and the second is at most 100 or a round thousand, as in `le 3/7` and `le 3/2000`. `le 14/7`, whose first number is the greater, and `le 3/101` stay as written. A `de` after it makes it a fraction, unless a range of hours follows, as in `le 3/12 de 9h à 10h` or `le 3/12 de 9h à une heure`. |
| `Rendez-vous le 3/7.` | `fr-FR` | Rendez-vous le trois septièmes. | No unit follows, the first number is the smaller and the second is at most 100, so the pair reads as a fraction. |
| `Rendez-vous le 14/7.` | `fr-FR` | stays as written | The first number is the greater, so the pair stays as written. |
| `Rendez-vous le 3/2000.` | `fr-FR` | Rendez-vous le trois deux-millièmes. | A round thousand after `le` reads as a fraction too. |
| `Rendez-vous le 3/101.` | `fr-FR` | stays as written | 101 is above 100 and not a round thousand. |
| `Fermé du 3/04 au 5/06.` | `fr-FR` | Fermé du trois avril au cinq juin. | No fraction writes a zero there. |
| `Cela coûte 10-20 €.` | `fr-FR` | Cela coûte dix à vingt euros. | One symbol belongs to both amounts. |
| `Ajoutez 2 c. à soupe d'huile.` | `fr-FR` | Ajoutez deux cuillères à soupe d'huile. | |
| `Ajoutez 1/2 l de lait.` | `fr-FR` | Ajoutez un demi litre de lait. | A half, a third or a quarter of a unit. `2/3` reads before `l`, `L` and `kg` only, and `3/4` before any unit but `min`, `mn`, `s`, `sec`, `cm`, `mm`, `m` and `km`, because people write `2/3 min` and `3/4 km` for "two or three" too. |
| `Ajoutez 3/4 l de lait.` | `fr-FR` | Ajoutez trois quarts de litre de lait. | `3/4` reads before `l`. |
| `Il reste 3/4 km à marcher.` | `fr-FR` | stays as written | People write `3/4 km` for "three or four kilometres" too. |
| `M. et Mme Dupont arrivent.` | `fr-FR` | Monsieur et Madame Dupont arrivent. | |
| `Appelez le 3639.` | `fr-FR` | Appelez le trente-six trente-neuf. | A short number of `short_codes`. |

### Decimals

The part after the comma reads as one number when it has one to four digits. Each leading zero reads as *zéro*. A part of five digits or more reads digit by digit, as no usage source shows a longer part read as one number. The part follows the variety, as the whole part does.

| Written | Tag | Spoken |
| --- | --- | --- |
| `La valeur est 3,141 ici.` | `fr-FR` | La valeur est trois virgule cent quarante-et-un ici. |
| `La valeur est 3,05 ici.` | `fr-FR` | La valeur est trois virgule zéro cinq ici. |
| `La valeur est 3,171 ici.` | `fr-CH` | La valeur est trois virgule cent septante-et-un ici. |
| `Pi vaut 3,14159 ici.` | `fr-FR` | Pi vaut trois virgule un quatre un cinq neuf ici. |

### Numbers grouped with a space

A space, a no-break space, a narrow no-break space and an apostrophe group the digits of a number, three at a time, in every variety. A comma and a full stop both mark a decimal, and a full stop that repeats groups digits. A range and an expression read a number grouped with a space as one number.

| Written | Tag | Spoken |
| --- | --- | --- |
| `Il faut 1 000-2 000 personnes.` | `fr-FR` | Il faut mille à deux mille personnes. |
| `On a 1 000 + 500 = 1 500.` | `fr-FR` | On a mille plus cinq cents égale mille cinq cents. |
| `Il y a 1.000.000 habitants.` | `fr-FR` | Il y a un million d'habitants. |
| `Il y a 1'000 habitants.` | `fr-CH` | Il y a mille habitants. |

### A noun after a million or a milliard

*Million* and *milliard* are nouns, so they take *de* before the noun that they count. A range whose high end is a round million takes it too. A number with a lower part, such as 1 200 000, ends in no noun and takes no *de*.

Only the counted noun takes *de*. A determiner, pronoun, preposition, conjunction or adverb after the number takes none: the table `no_de_words` holds such words of the Wiktionnaire categories that end in *s*, *x* or *z*, such as *ailleurs* and *là-bas*. A word that also reads as a noun, such as *pas* or *fois*, is not in the table and takes *de*. An adjective after the number takes none if the table `no_de_adjectives` holds it, and a participle after a sum of money takes none if the table `no_de_participles` holds it. A verb with an inverted subject, such as *disent-ils* or *vois-tu*, takes none. An imperative with an object pronoun, such as *croyez-moi*, *allez-y* or *donnez-m'en*, takes none either. A word of one letter, a mark or the end of the text takes none either. The counted noun is plural, so a word that does not end in *s*, *x* or *z*, such as a verb, takes no *de*, unless the table `invariable_plurals` holds it. A word with a hyphen counts as one word, and it is plural when any of its parts is, as in *années-lumière*.

*De* becomes *d'* before a vowel or a mute h. It stays *de* before a word that starts as a word of the OQLF list of aspirated h does, before a y and a vowel other than in *yeux* and *yeuse*, and before *oui* and *ouistiti*. A y before a consonant is a vowel, so *de* elides before it. It also stays *de* before a capitalised h, because most proper nouns with h take no elision. The OQLF calls this a tendency with exceptions, and *Haïti* and its derived words elide. A word all in capitals follows the rules of its lowercase form. A word of the table `mute_h`, such as *hallucinations*, elides, although it starts as a word of the list does.

| Written | Tag | Spoken |
| --- | --- | --- |
| `Il y a 1 000 000 habitants.` | `fr-FR` | Il y a un million d'habitants. |
| `La Terre comptait 3 000 000 000 personnes.` | `fr-FR` | La Terre comptait trois milliards de personnes. |
| `On a récolté 2 000 000 haricots.` | `fr-FR` | On a récolté deux millions de haricots. |
| `Il y a 1,5 million habitants.` | `fr-FR` | Il y a un virgule cinq million d'habitants. |
| `Cela coûte 3 000 000 €.` | `fr-FR` | Cela coûte trois millions d'euros. |
| `Il y a 1 200 000 habitants.` | `fr-FR` | Il y a un million deux cent mille habitants. |
| `Ils étaient 1 000 000 environ.` | `fr-FR` | Ils étaient un million environ. |
| `Il en a vendu 3 000 000 depuis 2010.` | `fr-FR` | Il en a vendu trois millions depuis deux mille dix. |
| `Il faut 2 000 000 supplémentaires pour finir.` | `fr-FR` | Il faut deux millions supplémentaires pour finir. |
| `Il a reçu 2 000 000 versés en deux fois.` | `fr-FR` | Il a reçu deux millions versés en deux fois. |
| `Ils étaient 2 000 000 là-bas.` | `fr-FR` | Ils étaient deux millions là-bas. |
| `Ils étaient 2 000 000 disent-ils.` | `fr-FR` | Ils étaient deux millions disent-ils. |
| `Il y en a 2 000 000 croyez-moi.` | `fr-FR` | Il y en a deux millions croyez-moi. |
| `Il faut 1 000 000-2 000 000 personnes.` | `fr-FR` | Il faut un million à deux millions de personnes. |
| `Il y a 2 000 000 handicapés.` | `fr-FR` | Il y a deux millions de handicapés. |
| `Il y a 2 000 000 Hongrois.` | `fr-FR` | Il y a deux millions de Hongrois. |
| `Il y a 2 000 000 Haïtiens.` | `fr-FR` | Il y a deux millions d'Haïtiens. |
| `Il y a 2 000 000 HABITANTS.` | `fr-FR` | Il y a deux millions d'HABITANTS. |
| `Il y a 2 000 000 yachts.` | `fr-FR` | Il y a deux millions de yachts. |
| `Il y a 2 000 000 yeux.` | `fr-FR` | Il y a deux millions d'yeux. |
| `Il y a 2 000 000 Yvelinois.` | `fr-FR` | Il y a deux millions d'Yvelinois. |
| `Il y a 2 000 000 sans-abri.` | `fr-FR` | Il y a deux millions de sans-abri. |
| `La galaxie est à 2 000 000 années-lumière.` | `fr-FR` | La galaxie est à deux millions d'années-lumière. |
| `On attend 2 000 000 de visiteurs.` | `fr-FR` | On attend deux millions de visiteurs. |
| `Selon la police, 2 000 000 manifestent.` | `fr-FR` | Selon la police, deux millions manifestent. |

### A number that stands for an ordinal

*Cent* and *vingt* take no *s* when the number stands for an ordinal: in an ordinal, in a year, and in a number that labels a page, a year, a decade, a paragraph, an article or a number. The Académie française names *page* and *l'an*, the OQLF *paragraphe*, *article* and *numéro*, and Larousse *les années*. Only spaces can stand between the label and the number. A comma, a full stop or another word ends the label, so the number after it agrees with its noun.

| Written | Tag | Spoken |
| --- | --- | --- |
| `Le 200 000 000e visiteur arrive.` | `fr-FR` | Le deux cent millionième visiteur arrive. |
| `Ouvrez le livre page 80.` | `fr-FR` | Ouvrez le livre page quatre-vingt. |
| `Voir p. 80 ici.` | `fr-FR` | Voir page quatre-vingt ici. |
| `Voir la page 80-90 ici.` | `fr-FR` | Voir la page quatre-vingt à quatre-vingt-dix ici. |
| `Il est mort en l'an 800.` | `fr-FR` | Il est mort en l'an huit cent. |
| `Il a grandi dans les années 80.` | `fr-FR` | Il a grandi dans les années quatre-vingt. |
| `Il habite au numéro 80.` | `fr-FR` | Il habite au numéro quatre-vingt. |
| `Lisez l'article 200.` | `fr-FR` | Lisez l'article deux cent. |
| `Depuis un an, 21 personnes attendent.` | `fr-FR` | Depuis un an, vingt-et-une personnes attendent. |
| `Sur cette page, 21 recettes vous attendent.` | `fr-FR` | Sur cette page, vingt-et-une recettes vous attendent. |

## Varieties

| Tag | What differs |
| --- | --- |
| `fr-FR` (the default variety) | The base readings. `fr` and every region with no variety of its own use the data of `fr-FR`, with the number words that the numtag writer gives for their region |
| `fr-CA` | `$` is the Canadian dollar. A telephone number reads digit by digit. `register="colloquial"` says *piastres* and *cennes* |
| `fr-CH` | `Fr.` and `fr.` are Swiss francs, as `CHF` is in every variety |

The number words come from the numtag writer for the tag. So `fr-BE` and `fr-CH` say *septante* and *nonante*, `fr-CH` says *huitante*, and every other region says *soixante-dix*, *quatre-vingts* and *quatre-vingt-dix*. The writer gives *huitante* for all of Switzerland, and Geneva, Neuchâtel and Jura do not use it.

| Written | Tag | Spoken |
| --- | --- | --- |
| `Il y a 71 places.` | `fr-BE` | Il y a septante-et-une places. |
| `Il y a 80 places.` | `fr-BE` | Il y a quatre-vingts places. |
| `Il y a 80 places.` | `fr-CH` | Il y a huitante places. |
| `Il y a 91 places.` | `fr-CA` | Il y a quatre-vingt-onze places. |
| `Cela coûte 12 $.` | `fr-CA` | Cela coûte douze dollars. |
| `Cela coûte 5 CHF.` | `fr-CH` | Cela coûte cinq francs suisses. |
| `Composez 112 ici.` | `fr-CA` | Composez un un deux ici. |

## Options

| Option | Values | Default (`fr-FR`) | Default (`fr-CA`) | Default (`fr-CH`) |
| --- | --- | --- | --- | --- |
| `date_order` | `DMY`, `MDY` | `DMY` | `DMY` | `DMY` |
| `clock` | `12h`, `24h` | `24h` | `24h` | `24h` |
| `minute_style` | `number`, `phrase` | `number` | `number` | `number` |
| `decimal_mark` | `,`, `.` | `,` | `,` | `,` |
| `scale` | `long` | `long` | `long` | `long` |
| `default_gender` | `feminine`, `masculine` | `masculine` | `masculine` | `masculine` |
| `phone_regions` | `AE`, `BE`, `BR`, `CA`, `CH`, `EG`, `ES`, `FR`, `GB`, `PT`, `SA`, `US` | `FR` | `CA` | `CH` |
| `register` | `colloquial`, `formal` | `formal` | `formal` | `formal` |
| `unit_names` | `everyday`, `full` | `everyday` | `everyday` | `everyday` |

`clock="12h"` adds *du matin*, *de l'après-midi* or *du soir*. `minute_style="phrase"` and `register="colloquial"` say *et quart*, *et demie* and *moins le quart*.

| Written | Spoken (`fr-FR`, `clock="12h"`) | Spoken (`fr-FR`, `minute_style="phrase"`) |
| --- | --- | --- |
| `Rendez-vous à 14 h 15.` | Rendez-vous à deux heures quinze de l'après-midi. | Rendez-vous à quatorze heures et quart. |

| Written | Spoken (`fr-CA`, `register="colloquial"`) |
| --- | --- |
| `Cela coûte 3,50 $.` | Cela coûte trois piastres cinquante. |

### Everyday unit names

`unit_names="everyday"`, the default, says three units and a length as people say them. `unit_names="full"` says the full CLDR name, for a technical text. The option changes these three units and the reading of metres with two decimals. Every other everyday form reads the same under both values.

| Written | Spoken (`fr-FR`) | Spoken (`fr-FR`, `unit_names="full"`) |
| --- | --- | --- |
| `Il pèse 70 kg.` | Il pèse soixante-dix kilos. | Il pèse soixante-dix kilogrammes. |
| `Il roule à 80 km/h.` | Il roule à quatre-vingts kilomètres à l'heure. | Il roule à quatre-vingts kilomètres par heure. |
| `Il fait 21 °C.` | Il fait vingt-et-un degrés. | Il fait vingt-et-un degrés Celsius. |
| `Il mesure 1,80 m.` | Il mesure un mètre quatre-vingts. | Il mesure un virgule quatre-vingts mètre. |

A degree Fahrenheit keeps its scale, because a French listener takes a bare degree as Celsius.

## Sources

The rules cite the Académie française (Questions de langue, "Nombres" and "Deuxième, second", and the Dictionnaire, "unième"), the Office québécois de la langue française for the agreement of *un*, the plural, the common abbreviations, the aspirated h and the imperative, the English Wiktionary for the gender of a noun, the Clés de la rédaction of the Bureau de la traduction for an adjective before a noun, the Wiktionnaire, the Lexique des règles typographiques en usage à l'Imprimerie nationale, the SI Brochure of the BIPM, CLDR, ITU-T E.164 and the ARCEP numbering plan. The [Rules and sources](#rules-and-sources) section gives each rule family its source.

Some test rows in `tests/data/fr.tsv` quote a source that was fetched. Others say that a rule comes from memory. No native speaker has checked any row. The cited rows are the check for numbers. No other number engine checks them.

## Limits

French leaves these forms as written or reads them in a limited way:

| Written | Tag | Spoken | Limit |
| --- | --- | --- | --- |
| `Le rapport est 7:30.` | `fr-FR` | stays as written | The colon form needs a time word before it, such as `à`, `vers` or `dès`, a phrase of `time_leads`, such as `il est`, a zero before the hour or a second time. `est` alone and `pour` are none, because they also come before a ratio or a quantity. |
| `Réglée pour 7:30.` | `fr-FR` | stays as written | The same rule. |
| `Il a couru en 05:12.` | `fr-FR` | stays as written | Near a word of `duration_words` the two numbers are minutes and seconds. |
| `Le ratio est de 09:20.` | `fr-FR` | stays as written | A number with a leading zero near a word of `ratio_words` can be a ratio or a clock time, so it stays as written. `Le ratio est de 9:20.` reads *neuf pour vingt*. |
| `Il mesure 1,8 m.` | `fr-FR` | Il mesure un virgule huit mètre. | Only metres with two decimals read as metres and centimetres. |
| `Une baisse de 1 %.` | `fr-FR` | Une baisse de un pour cent. | *De* elides before a time, a measure, a sum of money and a counted noun, and not before a percentage or before a fraction of a written noun, as in `de 1/2 heure`. |
| `Il varie entre 10 %-20 %.` | `fr-FR` | Il varie entre dix pour cent à vingt pour cent. | A range after `entre` reads with *à*, where French says *entre … et …*. |
| `Il a 2 ans 1/2.` | `fr-FR` | Il a deux ans un demi. | A half after a whole number and its noun reads apart, where French says *deux ans et demi*. |
| `Il a pris le 1/10 de la somme.` | `fr-FR` | Il a pris le dixième de la somme. | After *le*, *au*, *du* or *ce*, a fraction of one has no *un*. |
| `Il attend 1/4 heure.` | `fr-FR` | Il attend un quart heure. | A fraction other than a half before a noun reads with no *de*. |
| `Composez le 3615 maintenant.` | `fr-FR` | Composez le trente-six quinze maintenant. | A short code after a phone word and `le` reads as a phone number when a word of `function_words` follows it, here `maintenant`. |
| `Composez 911 ici.` | `fr-CA` | Composez neuf cent onze ici. | `fr-CA` reads a telephone number digit by digit, but a short code of three digits as one number. No source for either reading was fetched. |
| `Rendez-vous le 10/11/26.` | `fr-FR` | stays as written | A date with a two-digit year stays as written. |
| `Il pèse 1.500 kg.` | `fr-FR` | stays as written | The marks do not settle the number: it is 1,5 or 1500. A warning names it. |
| `Il faut 1'000-2'000 francs.` | `fr-CH` | stays as written | A range and an expression read a number grouped with a space, and not one grouped with an apostrophe. |
| `Il en reste 2 000 000 entiers.` | `fr-FR` | Il en reste deux millions d'entiers. | An adjective after a round million that `no_de_adjectives` lacks takes *de*, as a noun does. The class is open, and the table holds the adjectives that a count of Tatoeba and FLORES+ found after a number, their other genders, and six adjectives of amounts, such as *supplémentaires*. |
| `Il a 2 000 000 hérités de son père.` | `fr-FR` | Il a deux millions d'hérités de son père. | A participle after a round million that `no_de_participles` lacks takes *de*. The class is open, and the table holds the common participles after a sum of money. |
| `Il a écrit 1 000 000 vers.` | `fr-FR` | Il a écrit un million vers. | *Vers* (verses) is also a preposition of `no_de_words`, so it takes no *de*, where French says *un million de vers*. |
| `Il a gagné 2 000 000 sous.` | `fr-FR` | Il a gagné deux millions sous. | *Sous* (coins) is also a preposition of `no_de_words`, so it takes no *de*, where French says *deux millions de sous*. |
| `Il y a 2 000 000 Hommes.` | `fr-FR` | Il y a deux millions de Hommes. | A common noun with a capital letter takes no elision, as a proper noun with h does. |
| `Il y a 2 000 000 très grandes villes.` | `fr-FR` | Il y a deux millions très grandes villes. | An adverb of `no_de_words` before a preposed adjective takes no *de*, where French says *deux millions de très grandes villes*. |
| `Il y a 2 000 000 harkis.` | `fr-FR` | Il y a deux millions d'harkis. | *De* elides before an aspirated h that the OQLF list does not reach. Of 415 Tatoeba words that the Wiktionnaire marks as aspirated, the list reaches 245. |
| `Il y a 1/2 million habitants.` | `fr-FR` | Il y a un demi million habitants. | A fraction before *million* takes no *de*. |
| `Il y a 2 000 000 chez-moi.` | `fr-FR` | Il y a deux millions chez-moi. | A noun whose last part is an object pronoun, such as *chez-moi*, *chez-toi*, *revenez-y* or *aimez-moi* (the forget-me-not), reads as an imperative and takes no *de* if `invariable_plurals` lacks it. |
| `Il y a 2 000 000 chromosomes-Y.` | `fr-FR` | Il y a deux millions chromosomes-Y. | A letter label after a hyphen that is also the pronoun *y* reads as an imperative and takes no *de*. Other letter labels, such as *lymphocytes-T* and *chromosomes-X*, keep it. |
| `Il y a 2 000 000 tête-à-tête.` | `fr-FR` | Il y a deux millions tête-à-tête. | A noun with an invariable plural and no part in *s*, *x* or *z* takes no *de* if `invariable_plurals` lacks it. |
| `La veille 1 personne est venue.` | `fr-FR` | La veille un personne est venue. | A number after a determiner and a word names a numéro, as in *le joueur 1*, when a singular word follows it, also where it counts that word. |
| `Il y a 21 œuvres.` | `fr-FR` | Il y a vingt-et-un œuvres. | A noun that the Wiktionary list gives both genders takes the masculine, also where its feminine is the common one. |
| `La classe 3 V gagne.` | `fr-FR` | La classe trois volts gagne. | A capital letter after a number reads as a unit symbol, here the volt, also where it is a letter label, as `W` does. |
| `Me Paris? Non.` | `fr-FR` | Maître Paris? Non. | A capitalised word after *Me* reads as a surname, so *Me* reads *Maître*, unless a subject pronoun, *ne* or a capitalised word inside the sentence comes before it, a function word comes after it, or the name is *Me Too*. |
| `Le réseau fournit 220 V/50 Hz.` | `fr-FR` | Le réseau fournit deux cent vingt volts/cinquante hertz. | A slash between two measures stays as written. |
| `Une page 300 mots.` | `fr-FR` | Une page trois cent mots. | A number right after a label, such as *page* or *numéro*, takes the invariable form, also where it counts the next noun. |

The *de* rule reads only spaces between a number and the noun that it counts. A line break between them stops the rule, and the noun on the next line takes no *de*.

## Rules and sources

The rules of this section and the sources that support them are those that `text2spoken/lang/fr.py` follows.

### Number words

Number words come from the numtag writer, by the tag, so `fr-BE` and `fr-CH` say "septante" and "nonante", `fr-CH` says "huitante", and every other region says "soixante-dix", "quatre-vingts" and "quatre-vingt-dix", and a number with "et" takes the hyphens of the 1990 spelling, "vingt-et-un" and "soixante-et-onze", because a voice can pause at a space and a speaker makes no pause there.

### Agreement

A number that ends in 1 says "un" or "une" with its noun: "vingt-et-un kilos", "vingt-et-une heures". The gender of a number comes, in this order, from the hint of the caller, from the words after the number, from `default_gender`, and from the file, which is masculine. A unit and a currency carry their own gender.

The gender of a noun comes from the noun list `data/wiktionary/fr_noun_genders.json`, which `scripts/extract_noun_genders.py fr` makes from the categories "French masculine nouns", "French feminine nouns" and "French nouns with multiple genders" of the English Wiktionary (CC BY-SA 4.0), corrected by `scripts/fr_noun_gender_corrections.json` where the French Wiktionary gives the opposite single gender, as for "bobsleigh". The list holds the singular, so a plural reads through the singulars that `_singulars` gives it, as the example table shows for "tonnes". A noun of both categories or of several genders, as "élève", "enfant" and "livre", takes no gender from the list, as the example table shows for "livre", and the table `feminine_nouns` names the few of them that count things only as feminine nouns, as "page". An adjective of `preposed_adjectives` between the number and its noun agrees with the noun, so a form that marks a gender gives it, as the example table shows for "belle maison"; "jeune" marks none and passes to the noun. A function word gives no gender (`_noun_after`), and a number that names a numeral or a numéro takes none (`_named`).

### Street types

The type of street under the say-as `address`: DGFiP, "Description du fichier FANTOIR des voies et lieux-dits", section 2.5 "Nature de la voie", and formalitesvalides.fr, Fiche 24 "Table des abréviations admises", which cites the norm AFNOR Z 10-011. The two tables write the promenade `PROM` and `PRO`, and the file reads both. Neither table lists `ch.`, `r.` or `bd.`, so only `bd` of `titles` reads.

### Gender of "un"

The gender of "un": Office québécois de la langue française, Vitrine linguistique, "Déterminant numéral se terminant par un": "Lorsqu'il fait partie d'un déterminant numéral composé, un est variable seulement en genre", "Trente et une espèces de parulines", "Vingt et un mille personnes [...] Vingt et un détermine le nom mille, et non le nom personnes".

### Cardinals, "cent", "vingt", "mille" and years

Cardinals, the agreement of "cent", "vingt" and "mille", and years: Académie française, Questions de langue, "Nombres (écriture, lecture, accord)" (academie-francaise.fr/questions-de-langue). It gives the hyphen and "et" rule, "quatre-vingts hommes" but "quatre-vingt-deux hommes", "deux cents euros" but "deux cent vingt euros", "deux cents millions d'années", "Mille (ou mil) est toujours invariable", and the singular of a numeral that stands for an ordinal: "Ils restent également invariables lorsqu'ils sont employés comme adjectifs numéraux ordinaux : page deux cent ; page quatre-vingt ; l'an mille neuf cent." The file reads that singular in an ordinal ("deux cent millionième"), in a year, and in a number that labels a page or a year, as the passage writes them: "page" and "l'an", which the table `ordinal_nouns` holds, with only spaces before the number. Both ends of a range read so: "page 80-90" is "page quatre-vingt à quatre-vingt-dix". The table holds the other labels of a numeral with "une valeur ordinale" of the Office québécois de la langue française, Vitrine linguistique, "Pluriel de vingt, de cent et de mille": "Le paragraphe quatre-vingt (le 80e paragraphe)", "L'article quatre-vingt (le 80e article)", "Le quatre-vingt de la rue des Érables (le numéro 80)", so "numéro", and with it `n°`, reads so; and the decade of Larousse, "quatre-vingts, quatre-vingt", Difficultés: "S'écrit sans s à vingt quand il est employé comme adjectif numéral ordinal [...] les années quatre-vingt", which "des années" and "aux années" contract.

### Mixed number of a half

A mixed number of a half: Dictionnaire de l'Académie française, 9th edition, "demi", II.1: "La moitié d'une unité", "Douze et demi ou 12,5". So a whole number and a half read as the whole number, "et" and "demi", as the example table shows. Before a noun, "demi" follows the noun and agrees with it, I.1: "Coordonné par et à un nom précédé d'un numéral, s'accorde en genre", "Il va bientôt être trois heures et demie". So with no noun the whole part and the half take the gender of `default_gender`, and `2 1/2 heures` stays as written. No source gives the reading of a mixed number of another fraction, so it stays as written.

### A noun after a round million or milliard

A noun after a round million or milliard: the same entry, "vingt et cent varient devant millier, million, milliard, qui sont des noms et non des adjectifs numéraux : [...] deux cents millions d'années ; trois cents milliers d'habitants." Larousse, "million", Difficultés: "Le nom complément de million ou de milliard se construit toujours avec de". So a number whose words end in a noun of `scale_nouns`, or a number that the text writes before one, takes "de" before the noun that it counts: "un million d'habitants". The rule reads a range whose high end is a round million so too. A word that is not that noun takes none: a function word of `no_de_words`, an adjective of `no_de_adjectives`, a participle of `no_de_participles`, a verb with an inverted subject ("disent-ils"), an imperative with an object pronoun ("croyez-moi"), a word of one letter, a mark or the end of the text.

### Plural of the noun that a million counts

The noun that a million counts is plural, and a plural noun ends in "s", "x" or "z": Office québécois de la langue française, Banque de dépannage linguistique, "Pluriel des mots d'origine étrangère : rectifications": such words "suivent la règle générale du singulier et du pluriel des mots français. Ils prennent donc un s au pluriel, sauf s'ils se terminent par un s, un x ou un z". So a word with another ending takes no "de", such as the verb in "2 000 000 manifestent", unless `invariable_plurals` holds it. A word with a hyphen counts as one, and it is plural when any of its parts is: "années-lumière", "timbres-poste".

### Elision of "de"

"De" before a vowel or a mute h elides to "d'". The words of `aspirated_h` and the words derived from them begin with an aspirated h, which takes no elision: Office québécois de la langue française, Banque de dépannage linguistique, "La prononciation du h aspiré": "Voici une liste des principaux mots qui commencent par un h aspiré, dont plusieurs comportent des dérivés", and "dans le cas du h aspiré, on ne peut faire l'élision". The page "Élision interdite" of the same bank gives the other cases: "C'est le cas de la plupart des noms propres qui commencent par un h", so a capitalised h takes no elision. That is a tendency: the page "Noms propres : quand faire l'élision" says "il n'existe pas de règle systématique et que l'usage varie considérablement", and the page "HAÏTI, HAÏTIEN et HAÏTIENNE : élision et liaison" finds "une forte tendance à le considérer comme un h muet", with "originaire d'Haïti" and "de nombreux Haïtiens", so the words of `eliding_h` elide. A word all in capitals, such as "HABITANTS", is no proper noun and follows the rules of its lowercase form. A y before a consonant is a vowel, and a y before a vowel is the yod: Académie française, Dictionnaire, 9th edition, "Y": "La liaison et l'élision se font avec les mots qui commencent par un y se prononçant i, comme dans l'ypérite. Elles ne se font pas si y sert à noter le yod, comme le yack, la yole, sauf avec yeux et yeuse". So "de" elides before a y and a consonant ("d'Yvelinois"), and before a y and a vowel only in a word of `eliding_y`. The OQLF page "Élision interdite" names the same yod words: "Devant les mots étrangers commençant par y, il ne faut pas faire d'élision", "yacht, yankee, yaourt". "Il ne faut pas faire d'élision devant les mots oui et ouistiti", which `no_elision` holds.

### Ordinals

Ordinals: Académie française, Questions de langue, "Deuxième, second": "seul deuxième entre dans la formation des ordinaux complexes (vingt-deuxième, etc.)". Dictionnaire de l'Académie française, 9th edition, "unième": "Ne s'emploie qu'avec les nombres vingt, trente, quarante, cinquante, soixante, quatre-vingts, cent et mille, souvent précédé de et", with the example "la mille et unième nuit". The Académie page "Étonnants numéraux ordinaux" (Dire, ne pas dire) writes "vingt et unième, cent unième", and the TLFi entry "unième" writes "cent unième". So 101e is "cent unième", as the cardinal "cent un", and 1001e is "mille-et-unième", with the hyphens of every number that holds "et". The marks are "lettres minuscules surélevées", and "Lorsqu'il n'est pas possible de surélever les lettres, il est admis de les écrire sur la ligne" (Office québécois de la langue française, Vitrine linguistique, "Abréviation de l'adjectif ordinal"). Plain text writes the raised letters with the Unicode modifier letters ᵉ (U+1D49), ʳ (U+02B3), ˢ (U+02E2), ᵈ (U+1D48) and ⁿ (U+207F), so `2ᵉ`, `1ᵉʳ`, `1ʳᵉ`, `2ᵈᵉ` and `XIXᵉ` read as `2e`, `1er`, `1re`, `2de` and `XIXe` do, and so does `1ᵉʳ` in a date.

### Times

Times: the same "Nombres" entry ("deux heures et demie", "midi et quart"), and the SI Brochure, Table 8, for the symbol `h` of the hour. The Office québécois de la langue française, Banque de dépannage linguistique, "Écriture des heures", writes "8 heures 20" and "1 heure 40", with no "minutes" after the hour, and gives the colon form of displays and timetables, `15:30`. A course writes "Il est neuf heures vingt." (Languages Online, Victoria). With seconds, as in "4 h 2 min 16 s", each part keeps its unit.

### Everyday names of units

"Kilo" is "Kilogramme", also "en parlant du poids" of a person (Wiktionnaire, "kilo"). Grevisse, Le Français correct, § 1107, keeps "par" in "kilomètre par heure" for "un usage technique" and gives "à" for "un usage courant" (quoted by Wikipédia, "Kilomètre par heure"). A temperature reads in degrees: "il faisait trente-cinq degrés à l'ombre" (Wiktionnaire, "à l'ombre"). A height reads in metres and centimetres with no unit after them: "Cette athlète mesure près d'un mètre soixante-dix" (Office québécois de la langue française, Banque de dépannage linguistique, "Élision avec un").

### Elision of "de" before "un"

The same page: "On fait généralement l'élision devant un lorsqu'il est employé comme déterminant numéral", with "à partir d'une heure", and no elision before a figure, so "de 1 à 10" is "de un à dix".

### Scores

A score joins its two numbers with "à": "s'impose sur le score de trois à un" (Wikipédia). Its numbers name no noun, so they are masculine: `L'OM s'impose 1-0 face à Lyon` is "un à zéro". The word of `score_words` stands in the four words before the numbers.

### Abbreviated days and months

CLDR 49 `fr` and `fr_CA`: "janv.", "févr.", "avr.", "juil.", "juill.", "sept.", "oct.", "nov.", "déc.", and "lun." to "dim.". "Sept" with no full stop is the number seven, so September needs its full stop. "Le festival se tiendra du 6 au 29 mars" (Office québécois de la langue française, Vitrine linguistique, "Répétition du déterminant défini avec des dates coordonnées") gives the *au* of `du 24-26 déc.`

### Feet and inches

`pi` is also the number and `po` a piece of gold in games, so only `fr-CA` reads them as *pied* and *pouce*: `6 pi 2 po` is "six pieds deux pouces" there.

### Units of recipes

"c. à s." is "cuillère à soupe" and "c. à c." "cuillère à café" (Wiktionnaire).

### Number marks and gaps

Number marks and gaps: BIPM, The International System of Units (SI Brochure), 9th edition. Section 5.4.4 says that the decimal marker is the point or the comma on the line, and that the digits "may be divided into groups of three by a space". Section 5.4.3 puts a space between a number and its unit symbol, and section 5.4.7 a space between a number and `%`.

### A half before a noun

A half before a noun: Wiktionnaire, "demi", Notes: "reste invariable quand il le précède", "Une demi-heure.".

### Elision of articles

Elision: Wiktionnaire, "l’", Forme d'article défini: "Élision des articles définis le et la devant une voyelle ou un h muet", so `3 l'an` holds an article and no litre.

### Telephone numbers

Telephone numbers: ITU-T E.164 country codes (1 for Canada, 32 for Belgium, 33 for France, 41 for Switzerland) and the ARCEP numbering plan of France for the ten digits read in pairs.

### Abbreviations, amounts and Roman numerals

Abbreviations, amounts (`k`, `M`, `Md`) and Roman numerals after a sovereign or before `e`: Lexique des règles typographiques en usage à l'Imprimerie nationale.

### Common abbreviations

`cf.`, `env.`, `av. J.-C.`, `apr. J.-C.`, `boul.` and `Me`: Office québécois de la langue française, Vitrine linguistique, "Liste d'abréviations courantes": "confer (« reportez-vous à ») | cf.", "environ | env.", "avant Jésus-Christ | av. J.-C.", "après Jésus-Christ | apr. J.-C.", "boulevard | boul.", and "Me" for "maître (avocat ou avocate, notaire)". The Wiktionnaire gives `ap. J.-C.` ("Par abréviation de après Jésus-Christ") and `bd` ("Abréviation de boulevard", "8, bd Bonne-Nouvelle"). `Me` and `bd` are also the pronoun "me" and the noun "bd", so they read only as titles do, before a capitalised name: "Me Dupond", "bd Haussmann". The full stop of a `J.-C.` abbreviation also ends a sentence, as the one of `etc.` does.

### Unit, month and currency names

Unit, month and currency names: CLDR `common/main` `fr`, `fr_CA` and `fr_CH`. The volt and its multiples: SI Brochure, Table 4 ("volt", "V") and Table 7 (the prefixes "kilo", "k", and "milli", "m").

### A written million before a currency symbol

A written "million" or "milliard" before a currency symbol, as in `1 million €`, reads as the scale `M` does, with "de" before the currency, by the Larousse rule above: "un million d'euros".

### A rate after a currency symbol

A rate after a currency symbol, as in `5 €/mois`: see `speak_french_abbreviation`.

### Ratios, durations, scales and winds

`Ratio` reads a shape of `screen_shapes` near a word of `shape_words` as a fraction: `un écran 16:9` is "un écran seize neuvièmes", and so is `16/9`, the spelling that French uses most. Near a word of `proportion_words`, `2:1` is "deux pour un". `ColonDuration` reads `en 1:23:45` as "en une heure vingt-trois minutes et quarante-cinq secondes" (TLFi, "heure"). `SmallPart` reads `au 1/25 000` as "au vingt-cinq-millième", `1/100e de seconde` as "un centième de seconde" and `1/125 s` as "un cent-vingt-cinquième de seconde". Wiktionnaire, "16:9", gives the pronunciation of the shape, "prononcé : seize neuvièmes". The other readings are the words of the fraction. `WindPoint` reads `Vent NE` as "Vent nord-est" (Wiktionnaire, "NO": "Vent de NNO force 2 devenant NO force 3"). With no word that shows the reading, as in `Le NO de la ville`, the form stays as written.

### Test rows

The rows of `tests/data/fr.tsv` give the source of each expected reading. The rows of the telephone, abbreviation, date, money and Imprimerie nationale families say that their source was not fetched.

---
[← Spanish](es.md) · [Home](../index.md) · [Italian →](it.md)
