# Dutch

<!-- agent-hint
covers: what the Dutch file reads, its varieties, options, sources and limits.
source: text2spoken/lang/nl.py, tests/data/nl.tsv
generated: no
verify: `python scripts/check_doc_page.py docs/languages/nl.md`
see: de.md, ../how-it-reads.md
-->

The file `text2spoken/lang/nl.py` reads Dutch. Its cardinals and ordinals come from numtag, which the base install holds, and its years from the CLDR spell-out rules.

## What it reads

The file reads cardinals, ordinals, decimals, fractions, the Roman numerals of rulers, expressions, telephone numbers, money, measures, percentages, numeric dates, years, ranges of years, clock times, abbreviations, runs of capital letters, lowercase initialisms, symbols, emoji and lexicon entries. Dutch has no grammatical gender that changes a number word, so the file declares none.

| Written | Tag | Spoken |
| --- | --- | --- |
| `Er zijn 21 katten en 43 honden.` | `nl-NL` | Er zijn eenentwintig katten en drieënveertig honden. |
| `Ik moet rijden, dus ik neem maar 1 biertje.` | `nl-NL` | Ik moet rijden, dus ik neem maar één biertje. |
| `Bel +31 20 123 4567.` | `nl-NL` | Bel plus drie één twee nul één twee drie vier vijf zes zeven. |
| `Bel 112 bij nood.` | `nl-NL` | Bel één één twee bij nood. |
| `Hij werd 1e en zij werd 3de.` | `nl-NL` | Hij werd eerste en zij werd derde. |
| `Het is haar 101ste overwinning.` | `nl-NL` | Het is haar honderdeerste overwinning. |
| `Er is sprake van 6,3 procent huurstijging.` | `nl-BE` | Er is sprake van zes komma drie procent huurstijging. |
| `Ongeveer 2/3 van de tekst werd herschreven.` | `nl-NL` | Ongeveer twee derde van de tekst werd herschreven. |
| `Een percentage van 25%.` | `nl-NL` | Een percentage van vijfentwintig procent. |
| `Het kost € 5,–.` | `nl-NL` | Het kost vijf euro. |
| `Het budget is € 25 miljoen.` | `nl-NL` | Het budget is vijfentwintig miljoen euro. |
| `Het saldo is € -12.` | `nl-NL` | Het saldo is min twaalf euro. |
| `Er is een tram om 8.17 uur.` | `nl-NL` | Er is een tram om acht uur zeventien. |
| `De trein vertrekt om 16:50.` | `nl-NL` | De trein vertrekt om zestien uur vijftig. |
| `Het kost € 2,50.` | `nl-NL` | Het kost twee euro vijftig. |
| `Het kost 2,50 euro.` | `nl-NL` | Het kost twee euro vijftig. |
| `Een blikje kost € 0,50.` | `nl-NL` | Een blikje kost vijftig cent. |
| `Het kost € 12 000,50.` | `nl-NL` | Het kost twaalfduizend euro vijftig. |
| `Er zijn 10 000 mensen.` | `nl-BE` | Er zijn tienduizend mensen. |
| `In 2350 wonen 4002 mensen.` | `nl-NL` | In tweeduizend driehonderdvijftig wonen vierduizend twee mensen. |
| `De 2022e keer.` | `nl-NL` | De tweeduizend tweeëntwintigste keer. |
| `In het jaar 1998 werd hij geboren.` | `nl-NL` | In het jaar negentienhonderdachtennegentig werd hij geboren. |
| `Vorig jaar 1450 verkeersdoden.` | `nl-NL` | Vorig jaar duizend vierhonderdvijftig verkeersdoden. |
| `Anno 2026.` | `nl-BE` | Anno tweeduizend zesentwintig. |
| `De grens is 10 000 km lang.` | `nl-NL` | De grens is tienduizend kilometer lang. |
| `Hij liep 5 km.` | `nl-NL` | Hij liep vijf kilometer. |
| `De wind is 15 km/h vandaag.` | `nl-NL` | De wind is vijftien kilometer per uur vandaag. |
| `Het is 25 °C.` | `nl-SR` | Het is vijfentwintig graden Celsius. |
| `2 + 2 = 4` | `nl-NL` | twee plus twee is vier |
| `Ik sprak prof. dr. Jansen.` | `nl-NL` | Ik sprak professor doctor Jansen. |
| `Mevr. de Vries is 60 jaar.` | `nl-NL` | Mevrouw de Vries is zestig jaar. |
| `Ik heb appels, peren, enz.` | `nl-NL` | Ik heb appels, peren, enzovoort. |
| `Zie blz. 12.` | `nl-NL` | Zie bladzijde twaalf. |
| `Hij is dr. Hij werkt.` | `nl-NL` | Hij is doctor. Hij werkt. |
| `Het duurt 1 1/2 uur.` | `nl-NL` | Het duurt anderhalf uur. |
| `Het duurt 1½ uur.` | `nl-NL` | Het duurt anderhalf uur. |
| `Neem 3¾ uur.` | `nl-BE` | Neem drie en driekwart uur. |
| `Na 1 1/2 week.` | `nl-BE` | Na anderhalve week. |
| `Neem 3/4 liter melk.` | `nl-NL` | Neem driekwart liter melk. |
| `Leopold II was koning.` | `nl-NL` | Leopold de Tweede was koning. |
| `Willem I en Willem II waren koning.` | `nl-NL` | Willem Eén en Willem Twee waren koning. |
| `Hij woont in de Leopold II-laan.` | `nl-NL` | Hij woont in de Leopold Twee-laan. |

An ordinal takes the ending `e`, or the ending `de` or `ste` of its ordinal word, so `3de` and `21ste` read and `3ste` stays as written. An amount in euros with cents reads the euros, the currency name and then the cents, the short form that Onze Taal gives. Below one euro it reads in cents. The word `euro`, `Euro` or `EURO` after the number works as the sign `€` does. An amount with cents before a currency word with a suffix, as in `2,50 euro's` or `2,50 euro-cent`, stays as written, because the cents would read after the suffix. A whole amount before such a word reads, as in `5 euro's`.

A number can have a full stop or a space between its groups of three digits. An amount with spaces between its groups reads whole, as in `€ 12 000,50`. An amount or a measure whose whole part starts with 0 and holds more digits, as in `€ 05,00` or `012 000 kg`, stays as written, so that no group reads alone. A run of groups whose first group starts with 0 and that has a decimal comma, as in `012 000,5 kg`, stays as written too. A digit group after the last group shows a phone number and no number of groups. Each group without a leading 0 then reads as a cardinal, as in `Bel 020 123 4567.`, which reads "Bel 020 honderddrieëntwintig vierduizend vijfhonderdzevenenzestig." A run of groups of three digits whose first group starts with 0 shows no number of groups either, and it stays as written, as in `Bel 020 123 456.` Dutch writes a space after "duizend", as Taaladvies.net and Onze Taal give, so 4002 reads "vierduizend twee".

A four-digit year from 1000 to 2099 right after `in het jaar` or `anno`, with one space, one no-break space or one narrow no-break space between, reads as Dutch speakers say it. Taaladvies.net gives "negentienhonderdveertien" for 1914, a year from 1100 to 1999 reads as a count of hundreds, and Onze Taal gives "tweeduizend zesentwintig" for 2026. The file writes one form for a year before 2000, the count of hundreds, and does not write the short form "negentien veertien". Onze Taal (`onzetaal-hoe-spreek-je-jaartal-uit.html`) says of the short form: "Jaartallen tot 2000, zoals 1940 en 1998, spreek je vaak verkort uit [...] Die verkorte vormen zijn bij jaartallen de standaarduitspraak geworden". Taaladvies.net (`taaladvies-uitspraak-2020-twintig-twintig-of-tweeduizend-twintig.html`) says: "Jaartallen uit de twaalfde tot en met de twintigste eeuw worden vrijwel altijd uitgesproken als een honderdtal [...] Vaak wordt het woorddeel honderd in de uitspraak weggelaten. [...] 1914 als ‘negentien veertien’". Both pages accept the count of hundreds, so the file writes it. The short form is an accepted spoken variant that the file does not write: Onze Taal writes it "negentien-achtennegentig" for 1998. The same page gives a second form of 2026, "twintig-zesentwintig", which the file does not write either. After `jaar` alone, after another preposition or after a mark, the number is often a count, as in `vorig jaar 1450 verkeersdoden`, `gedurende het jaar 1450 bezoekers` or `het jaar, 1450 mensen`. A line break or two spaces before the number also give a count. A number from 1100 to 2099 after the preposition `in` (`year_prepositions`) also reads as a year, as in `Dat was in 1914.`, unless a lowercase word that is not in `function_words`, or a word of `time_vetoes`, follows it, as in `in 1914 gevallen` or `in 2000 euro`. A count reads in full, as the same page gives it. The titles `dr.`, `drs.`, `ir.`, `prof.` and `mr.` read as their full words, and `ing.` only before a capital, because it also abbreviates "ingenaaid" and "ingeënt".

## Runs of capital letters

A call with no params has the `LETTERS` form on. A call with its own `NormalizationParams` has it on only with `plus(Form.LETTERS)`. With the form on, a run of capital letters that splits into Dutch syllables stays as written, and any other run reads letter by letter. In a shouted sentence only an initialism does. A list of initialisms in lowercase reads letter by letter too, as `btw` and `pdf`. The words below use a call with no params.

| Written | Tag | Spoken, `LETTERS` on | Note |
| --- | --- | --- | --- |
| `Ik reis met NS en KLM.` | `nl-NL` | Ik reis met enn es en kaa el em. | A run of two letters, or one with no syllables, reads letter by letter. |
| `De NAVO steunt UNICEF.` | `nl-NL` | stays as written | The runs split into syllables. |
| `De NOS meldt het.` | `nl-NL` | De enn oo es meldt het. | The table spells a run that the syllables read wrong. |
| `Stuur het als pdf.` | `nl-NL` | Stuur het als pee dee ef. | A lowercase initialism of the list. |
| `Tv kijken met je cd's.` | `nl-NL` | tee vee kijken met je cee dee's. | A capital is allowed at the start of a sentence only. The names are in lowercase. |
| `Print het op A4 in 3D.` | `nl-NL` | Print het op aa vier in drie dee. | One letter with digits. |
| `De vzw betaalt de btw.` | `nl-BE` | De vee zet wee betaalt de bee tee wee. | The three varieties share the names. |

No source gives a table of Dutch syllable onsets and codas in spelling, so this library chooses them. The list of runs that read against these tables is in the language file.

The names of the letters are aa, bee, cee, dee, ee, ef, gee, haa, ie, jee, kaa, el, em, enn, oo, pee, kuu, err, es, tee, uu, vee, wee, iks, Griekse ij and zet. The letter y also has the names "i-grec" and "ypsilon", which Onze Taal gives, "ypsilon" often in Belgium. The file reads "Griekse ij" in every variety. The name of r is "er" in Dutch. The file writes "err", because "er" is also a pronoun, and speech engines such as espeak read that word with a schwa. The name of n is "en", and the file writes "enn", because "en" is also the conjunction, which has no stress.

A sentence is shouted when its words in capitals that stay words are two or more, and more than its words with a lowercase letter. A word stays a word when it splits into Dutch syllables, or when `letter_runs` or `letter_words` gives it. In a shouted sentence only an initialism reads letter by letter: a run that the file lists as one, as `EU`, and a run with no vowel, as `NCSC`. A run that stretches a letter, as `GRRRRR`, and any other run, as `JOHN`, stay as written. The count takes an initialism as the lowercase words that it reads as, so a second pass counts the same. A letter with digits, as `A4`, is outside this count. A number with many words can still end a shouted sentence on a [second pass](../second-pass.md). A sentence ends at a line break, or at a full stop, `!`, `?` or `…` before a space, but not at the full stop of an abbreviation.

A capital ordinal, as `1E`, `2DE` or `20STE`, stays as written. A capital abbreviation with its full stop, as `DR.`, `MR.`, `NR.`, `ST.`, `BLZ.` or `ENZ.`, stays as written. A path that starts with `/`, `./`, `../` or `~/` stays as written.

The lowercase initialisms are adsl, btw, cao, cc, cd, cfk, cv, dvd, gps, gsm, hbo, html, http, ict, isdn, mbo, nv, pc, pdf, pvc, sms, tbc, tv, usb, vof, vwo, vzw, wc and zzp. A run or a word in an address, as `site.nl/pc`, `info@NOS.nl` or `rapport.PDF`, stays as written. The section [Rules and sources](#capital-letters) gives the source of each name and list.

The say-as `characters` uses the same names, also with the form off. It reads `ZOË` as "zet oo ee trema". A letter with no Dutch name stays as written, alone. A decomposed letter reads as its composed form.

Limits of the form:

| Written | Tag | Spoken, `LETTERS` on | Limit |
| --- | --- | --- | --- |
| `Werk bij ING of KRO.` | `nl-NL` | stays as written | The runs split into syllables, and no source of the file says that a speaker spells them. |
| `OK, we gaan.` | `nl-NL` | stays as written | Dutch says "oké", and the form cannot write it. |
| `Hij heeft ALS.` | `nl-NL` | stays as written | `ALS`, `ELF` and `OKT` are also Dutch words or abbreviations, so they keep the syllable reading. |
| `Zie deel III.` | `nl-NL` | stays as written | A Roman numeral from II to XXXIX keeps its letters. The file reads it only after the name of a ruler. A single I, V or X is no run. |
| `De API en de USD.` | `nl-NL` | stays as written | The runs split into syllables, and no source of the file says that a speaker spells them. |
| `Ik ga.NS rijdt.` | `nl-NL` | stays as written | A chunk with no space that holds a full stop before two letters is an address. |
| `De bv is nieuw.` | `nl-NL` | stays as written | `bv` is not in the list, because `bv.` is also "bijvoorbeeld". |
| `DE BANK VAN JOHN SLUIT` | `nl-NL` | stays as written | A name in a shouted sentence stays as written. |
| `VOLGENS HET ANP IS HET WAAR` | `nl-NL` | stays as written | An initialism with a vowel that the file does not list stays as written in a shouted sentence. |
| `HALLO JOHN!` | `nl-NL` | HALLO jee oo haa enn! | One word in capitals that stays a word does not make a shouted sentence. |
| `Dat doet JOHN.` | `nl-NL` | Dat doet jee oo haa enn. | A name in capitals that does not split into Dutch syllables reads letter by letter. |
| `BTW en BTWs` | `nl-NL` | bee tee wee en BTWs | A run with a lowercase letter is not a run of the form. |

## Varieties

| Tag | Notes |
| --- | --- |
| `nl-NL` (the default variety) | `$` reads "dollar". |
| `nl-BE` | `$` reads "dollar". |
| `nl-SR` | `$` reads "Surinaamse dollar", the currency that CLDR gives to `$` in Suriname. |

| Written | Tag | Spoken |
| --- | --- | --- |
| `Het kost $ 5.` | `nl-NL` | Het kost vijf dollar. |
| `Het kost $ 5.` | `nl-SR` | Het kost vijf Surinaamse dollar. |

The varieties also take their currency and unit names from the CLDR data of their own locale.

## Options

| Option | Values | Default (`nl-NL`) |
| --- | --- | --- |
| `date_order` | changes nothing | - |
| `clock` | changes nothing | - |
| `minute_style` | changes nothing | - |
| `decimal_mark` | changes nothing | - |
| `scale` | changes nothing | - |
| `default_gender` | changes nothing | - |
| `phone_regions` | `AE`, `BE`, `BR`, `EG`, `ES`, `FR`, `GB`, `NL`, `PT`, `SA`, `US` | `NL` |
| `register` | changes nothing | - |

The file always reads the comma as the decimal mark and the full stop as the group mark. For every value of `scale`, numtag reads 10^9 as "miljard" and 10^12 as "biljoen".

## Rules and sources

The rules of this section and the sources that support them are those that `text2spoken/lang/nl.py` follows.

The sources are the advice pages of the Nederlandse Taalunie (taaladvies.net), the advice pages of Genootschap Onze Taal (onzetaal.nl/taalloket), the Dutch Wiktionary and CLDR 49.

### Cardinals

Cardinals and ordinals come from numtag. Its words follow Taaladvies.net, "Aaneenschrijven van telwoorden (algemeen)", Hoofdtelwoorden: "21 eenentwintig", "43 drieënveertig", "800 achthonderd", "135 honderdvijfendertig", "101 honderdeen of honderdeneen". The number 1 alone reads "één": Onze Taal, "een van de / één van de", "Eén is juist als het telwoord één bedoeld is en er ook nadruk op één ligt", with "Ik moet rijden, dus ik neem maar één biertje. (duidelijker)". A digit writes the numeral and never the article, and a digit that a reader sees is a count that the speaker stresses. The same Taaladvies.net page puts a space after "duizend": "Na het woord duizend (en samenstellingen hiermee, zoals vierduizend) staat een spatie", with "vierduizend twee" and "zesduizend achtentwintig". Onze Taal, "Getallen uitschrijven", says "Na duizend komt een spatie" and "Deze regel geldt zowel voor hoofdtelwoorden als voor rangtelwoorden". numtag writes the space in a cardinal and an ordinal: "tweeduizend driehonderdvijftig", "tweeduizend tweeëntwintigste". CLDR RBNF `nl` writes no space there, as in "tweeduizenddriehonderdvijftig", so the file puts it in a year.

### Minus sign and digit words

A minus sign reads "min": CLDR RBNF `nl`, `spellout-cardinal`, `-x: min →→`, and Wiktionary, "min", "minus, verminderd met (-)". `digit_words` holds the CLDR RBNF words of 0 to 9, with "één" for 1 by the Onze Taal rule above. A number after the lead `nr. ` reads as "nummer" (Wiktionary, "nr.", "afkorting van nummer"), and its digits read one by one when the first is 0.

### Ordinals

An ordinal is written as the number and `e`, `de` or `ste`: Taaladvies.net, "1°, 2°, 3° / 1ᵉ, 2ᵉ, 3ᵉ / 1ste, 2de, 3de / 1e, 2e, 3e", "Correcte weergaven zijn 1ste, 2de, 3de en 1e, 2e, 3e [...] Tussen de cijfers en de letters komt geen koppelteken". Onze Taal, "1ste / 1e", gives "1ste, 2de, 8ste, 12de, 1000ste" and "1e, 2e, 8e, 12e, 1000e". The ending `e` goes with every number. `de` and `ste` go with the number whose ordinal word ends in them: "In samengestelde rangtelwoorden ga je van het laatste deel uit: negenhonderdzevende, driehonderdachtste, honderdeneerste" (Onze Taal, "Honderdeneende / honderdeneerste"). So `ste` follows a number that ends in 1 or 8 after a ten digit 0, or in 00, or that has a ten digit of 2 or more, and `de` follows the others: `3de`, `21ste`, `12de`, `100ste`. Any other ending, as in `3ste`, stays as written. numtag writes "honderdeerste" (Onze Taal gives "honderdeerste" as correct) and "honderdtweede", and the ordinal of a million with no "een", as Taaladvies.net writes "4 000 000e vier miljoenste" and "4 400 000e vier miljoen vierhonderdduizendste".

### Decimals and groups

A decimal reads the CLDR RBNF `nl` rule `x.x: ←← komma →→` of `spellout-cardinal`: the whole part, "komma", then each digit of the decimal part, so `3,14` reads as "drie komma één vier" and the zero of `2,50` stays. The decimal mark is the comma (Taaladvies.net, "Komma of punt bij decimale getallen": "We zetten een komma voor decimalen"), and the group mark is the full stop (Onze Taal, "Komma of punt in getal": "In het Nederlands komen punten voor in hele getallen van vier cijfers of meer. Je gebruikt ze om de cijfers per drie te groeperen"). Taaladvies.net, "10.000.000 / 10 000 000", gives the space of the ISO norm too, "De ISO-norm en de BIN-norm schrijven de spatie als scheidingsteken voor (10 000 000), maar in de praktijk is ook de schrijfwijze met punten gebruikelijk". So `1 000 000` reads as "één miljoen" and `12 000` "twaalfduizend", alone, in an amount and in a measure, as in `€ 12 000` and `10 000 km`. A digit run that continues the groups after one space, as in the phone number `+31 20 123 4567`, shows no number of groups, so each group reads as it would alone. A first group that starts with 0, as in `020 123 456`, and a mark that joins the groups to another digit run, as in `10 000-20 000`, show no number of groups either, and the run stays as written: the core reads no group of a number grouped with spaces alone. A date splits into groups of one, two or four digits, so it holds no group of three after a space. An amount reads the groups and a decimal comma after them whole: the same page writes "$ 34 898 456,78", and `€ 12 000,50` reads as "twaalfduizend euro vijftig". No group of a number of groups reads alone as an amount. An amount or a measure whose whole part starts with 0 and holds more digits, as in `€ 05,00` and `012 000 kg`, stays as written, and so does a run whose first group starts with 0 and that has a decimal comma, as in `012 000,5`. Outside an amount, a number with spaces between its groups and a decimal comma, a percent sign or a dimension mark stays as written.

### Fractions

A fraction is a cardinal and an ordinal, written apart: Taaladvies.net, "Aaneenschrijven van telwoorden", Breukgetallen: "Bij breuken is de teller een hoofdtelwoord en de noemer een rangtelwoord [...] Teller en noemer worden los van elkaar geschreven", "Twee derde van de tekst", and "Het rangtelwoord in de noemer krijgt meestal geen meervouds -n". The numerator 1 reads "een", as Onze Taal, "telwoord", writes "Breuken bestaan uit een hoofdtelwoord en een rangtelwoord: een derde, drie vierde". A quarter reads "kwart": e-ANS, 7.3 "Breukgetallen", "voor één vierde (1/4) een kwart (en twee kwart (2/4), drie kwart (3/4))". The file writes 3/4 as the one word "driekwart": Taaladvies.net, "Drie kwart / driekwart", "Driekwart kan altijd aaneengeschreven worden", and before a noun "schrijven we de delen altijd aan elkaar: driekwart eeuw, driekwart procent". e-ANS 7.3 writes "drie kwart jaar", and also "driekwart eeuw" and "driekwart als determinerend element bij een substantief", so the two sources agree before a noun. A whole number and 3/4 reads the number and "en driekwart": e-ANS 7.3 gives "zeven drie kwart / zeven en drie kwart". 1/2 stays as written: its word "half" takes the form "halve" before some nouns (Wiktionary, "half", "een halve fles water"), and the file does not know the noun. A mixed number of a half with no word after it reads the whole part and "en een half": Onze Taal, "Hoe schrijf je 2½ in letters: tweeënhalf, twee en half, tweeëneenhalf of twee en een half?" (https://onzetaal.nl/taalloket/twee): "Zowel tweeënhalf als twee en een half is juist", and "bij hogere getallen een voorkeur voor de versie met en een half". Before a noun the half inflects as 1/2 does ("tweeënhalve / twee en een halve"), so a mixed number before a word stays as written, as does a mixed number of another fraction, for which the file gives no reading. `1 1/2` reads as one word: e-ANS 7.3, "1 1/2 wordt gelezen als anderhalf". With no word after it, it reads "anderhalf". Before a noun the word agrees with the noun, so the file reads it only before a noun of `one_and_half_nouns`: "anderhalf" before jaar, uur and miljoen, and "anderhalve" before week, maand, bladzijde, minuut and meter. Taaladvies.net, "Anderhalf jaar", gives "het afgelopen anderhalf jaar" and "de voorbije anderhalve week". Taaladvies.net, "Half (twee maand en (een) half / twee en een halve maand)", gives "vijf en een half uur", "vijf en een half miljoen", "Anderhalve maand" and "twee en een halve meter", and says that "anderhalf/anderhalve" usually replaces "één en een half/halve". e-ANS 7.3 gives "anderhalve bladzijde", and Taaladvies.net, "Twee-en-een-half", gives "drie en een halve minuut". Before another word or a percent sign, `1 1/2` stays as written. The list of nouns is the choice of this library.

A vulgar fraction, such as `½`, `¾` or `2⅓`, reads as the same text written with a slash, so the rules of this section apply to it. Where the slash form is not read as one number, or where a word is attached to the fraction, also after a hyphen, an apostrophe or a low line, the text stays as written with the number before it. A year or another number of four digits, a number with a full stop or a comma and the minutes of a time are no whole part when a space follows them. A number after a fraction keeps its own reading, as in `2¾ 3 uur`.

### Percentages

A percentage reads the number and "procent" (Taaladvies.net, "Een percentage van 25 procent"; Wiktionary, "procent", "een honderdste deel, weergegeven met symbool %").

### Expressions

An expression reads `+` as "plus", `−` as "min" and `=` as "is": Wiktionary, "plus", "Een plus een is twee", and "min", "minus, verminderd met (-)".

### Units

Unit words come from CLDR 49 (`cldr-units-full`, the `long` patterns of the variety): `5 km` reads as "vijf kilometer". KM, KG, CM, MM, KM/U and KM/H after a number read as the same units. `KB`, `MB`, `GB` and `TB` read after a space too, as in `500 GB`, where the number touches no mark: `8/16 GB` and `8-16 GB` keep the names of the letters. The letters of a postcode, which has four digits, a space and two capitals, are no unit. A postcode stands before a place name, as in `1017 GB Amsterdam`, after the word `postcode`, or after a street name in `-straat`, `-laan`, `-weg` or another common street ending and its house number, as in `Kerkstraat 5, 1017 GB`. So a size or a weight of four digits before a capitalised word, as in `2048 GB Samsung` and `2000 KG Aardappelen`, keeps the names of the letters, and a postcode with none of these right next to it, as in `Lange Voorhout 5, 1017 GB` and `1017 GB, Amsterdam`, reads as a unit. The unit stays singular after a number, as Taaladvies.net, "Enkelvoudsvorm / meervoudsvorm bij hoeveelheidsaanduidende zelfstandige naamwoorden (algemeen)", gives: "vijfhonderd meter, drie hectare [...] tien euro", and a time unit takes the plural, "veertig dagen [...] zoveel seconden". The CLDR names agree. `unit_symbols` names the symbols of letters only that read as units, which Taaladvies.net, "Cm. / cm, kg. / kg", calls symbols: "cm, kg, km, h enzovoort". CLDR 49 writes `km/u` for kilometres per hour, and `unit_aliases` reads `km/h` as `km/u`: Taaladvies.net, "8h30 / 8u.30 / 8.30 u. / 8.30 uur", gives "Het symbool h is in het algemene taalgebruik ook gangbaar in snelheidsaanduidingen, naast u (zonder punt)", with "150 km/h" and "150 km/u". A measure with a dimension mark, as in `3 × 4 m`, stays as written, because no source gives the word for the mark.

### Currencies

Currency names and symbols come from CLDR 49 (`cldr-numbers-full`, `currencies.json` of the variety). `15 €` and `€ 15` read "vijftien euro", as the name after a number stays singular ("tien euro", above). Taaladvies.net, "Euro: valutateken voor of achter het bedrag?", names the signs: "de tekens voor het Britse pond (£), de dollar ($), de Japanse yen (¥) en de euro (€)". So in nl-NL and nl-BE `$` reads as "dollar", where CLDR `nl` gives `$` to no currency and names USD "Amerikaanse dollar", and `¥` reads as "Japanse yen", where CLDR shares it between the yen and the yuan. In nl-SR, CLDR `nl_SR` gives `$` to the Surinamese dollar, and the file keeps it. `EUR` after an amount reads as the euro too (Taaladvies.net, "Euro / EUR / euroteken": "377 EUR"). A minus sign after the symbol reads "min" before the amount: Taaladvies.net, "Euro: – € 12 / € -12", "Voor negatieve bedragen is het aan te bevelen € -12 te schrijven", and "euro voluit te schrijven: -12 euro". A whole amount written `€ 5,–`, `€ 5,-` or `€ 5,00` reads as "vijf euro": Taaladvies.net, "Euro: komma en streepje in de notatie van hele bedragen?", "Komt er achter een bedrag in hele euro's een komma met twee nullen (€ 5,00), een komma met een streep (€ 5,–) of niets (€ 5)? [...] De drie notaties zijn correct". One hyphen or two type the dash too, as in `€ 5,-` and `€ 5,--`. An amount in euros with two decimals reads the euros and then the cents: Onze Taal, "Euro / euro / Euro's / euro's", "Als je een bedrag van € 15,50 ziet staan, spreek je dat uit als 'vijftien euro en vijftig cent' of 'vijftien euro vijftig'", the short form, which the file reads. Below one euro the amount reads in cents: "Je kunt dus gerust spreken van 'een blikje frisdrank van vijftig cent'", so `€ 0,50` reads as "vijftig cent". The `subunits` table names the cent of the euro. The word "euro" after an amount reads as the sign does, so `2,50 euro` reads as "twee euro vijftig": Onze Taal writes the name after the amount, "vijftien euro vijftig". Another amount with decimals reads as a decimal before the currency name. A scale word after the amount reads before the currency name: Onze Taal, "Getallen uitschrijven", "25.000.000 euro: 25 miljoen euro, € 25 miljoen".

### Symbols

A character that no other form claims reads by its CLDR 49 annotation name (`cldr-annotations-full` and `cldr-annotations-derived-full`) of the variety.

### Titles and abbreviations

A title reads as its full word: Taaladvies.net, "Dr, ir, mr / dr., ir., mr.", "Schrijf dus dr., drs., ing., ir., lic., mr., prof. [...] We spreken de afkortingen uit als de woorden waar ze voor staan: doctor, doctorandus, ingenieur, licentiaat, meester, professor". `dhr.` reads as "de heer" (Taaladvies.net, "Afkortingen: gebruik (algemeen)", "de heer in plaats van dhr."; Wiktionary, "dhr.", an abbreviation of "de heer") and `mevr.` "mevrouw" (Wiktionary, "mevr.", an abbreviation of "mevrouw"). These abbreviations are written in lowercase, and a capital starts a sentence, so the capital form reads the word with a capital. `ing.` also abbreviates "ingenaaid" and "ingeënt" (Wiktionary, "ing."), so it reads only before a capital, as a title before a name. `Mr.` with a capital stays as written, because it also writes the English title. The other abbreviations come from Wiktionary: "bijv." and "bv." ("bijvoorbeeld"; Taaladvies.net lists "bv. of bijv."), "enz." ("de afkorting van enzovoort"), "o.a." ("onder andere"), "d.w.z." ("dat wil zeggen"), "i.p.v." ("in plaats van"), "m.b.t." ("met betrekking tot"), "ca." ("circa"), "evt." ("eventueel") and, before a number, "blz." ("bladzijde"). "enz." at the end of a sentence keeps its full stop. A title of `final_titles` keeps it at the end of the text and before a word of `sentence_starters`, such as "Hij" or "En", which starts a sentence and is no name: Onze Taal, "Afkorting aan eind van zin", "de punt van de afkorting en de zinseindepunt vallen samen". Both lists are the choice of this library.

### Rulers

A Roman numeral from I to XXXIX after a name of `regnal_names` reads as the number of a ruler. Taaladvies.net, "Leopold 2 / Leopold de 2e / Leopold de IIe / Leopold II": "Het Romeinse cijfer wordt gewoonlijk uitgesproken als rangtelwoord, voorafgegaan door het lidwoord de", so the words after "Leopold" are "de Tweede". The same page gives an exception: "Een uitzondering geldt voor de Nederlandse koningen die Willem heetten: Willem I, Willem II en Willem III worden – zeker als ze in één context voorkomen – meestal als ‘Willem Eén’, ‘Willem Twee’ en ‘Willem Drie’ uitgesproken". So after keizer, graaf, hertog, aartshertog, stadhouder or prins, and before "van" with a place other than Nederland, Willem takes the ordinal. It also reads a name that is no person as a cardinal, as in "Leopold II-laan", so before laan, lei, plein or straat the numeral is a cardinal. After the numeral, another hyphen, an apostrophe or a capitalised word can name a school, a club or another thing, so the text stays as written. Willem I, II and III read as cardinals before a capitalised word. A single I, V or X with a full stop before a word stays as written, because it can be an initial. A list of numerals, as `Willem I, II en III`, stays as written. So does a Bible reference, as `Johannes III vers 16`. Frans is also a school subject, so it reads only right after keizer, keizerin, koning, koningin or paus. The list of names is the choice of this library. A numeral after another word stays as written, as in `Deel II` and `Wereldoorlog II`.

### Years after a year word

A year right after `in het jaar` or `anno` (`year_words`), with one space, one no-break space or one narrow no-break space between, as in `in het jaar 1998`, reads as a count of hundreds from 1100 to 1999, "negentienhonderdachtennegentig", and from 2000 through the CLDR RBNF `nl` rule `spellout-numbering-year`: "tweeduizend zesentwintig". The year 2001 reads "tweeduizend één", with the accents of the numeral, as the count does. Taaladvies.net, "Uitspraak 2020: twintig twintig / tweeduizend twintig", gives the count of hundreds: "Jaartallen uit de twaalfde tot en met de twintigste eeuw worden vrijwel altijd uitgesproken als een honderdtal [...] 1914 als 'negentienhonderdveertien'". Onze Taal, "Hoe spreek je 2026 uit?", gives "Sinds 2000 gebruiken we weinig verkorte vormen meer [...] 'tweeduizend zesentwintig'". The short form "negentien veertien" is an accepted variant that the file does not write: Onze Taal, "Jaartallen tot 2000, zoals 1940 en 1998, spreek je vaak verkort uit [...] Die verkorte vormen zijn bij jaartallen de standaarduitspraak geworden", and Taaladvies.net, "Vaak wordt het woorddeel honderd in de uitspraak weggelaten". Taaladvies.net, "Jaartallen voluit", writes a year by the rules of other numbers, so a year takes the space after "duizend" too: "Jaartallen volgen dezelfde regels voor aaneenschrijven als gewone telwoorden". A year word makes the number a year, whatever word follows it.

### Years in running text

A number from 1000 to 2099 right after a month name reads as a year, in any case of the month, as in `in mei 1998` and `sinds januari 1985`. With a day before the month, as in `1 mei 1998`, only a unit, a currency, a scale word or `uur` after the number makes it a count, so `Op 1 mei 1998 trokken zij weg` reads a year. A number from 1100 to 2099 also reads as a year after one of these words and one space: `in`, `sinds`, `sedert`, `uit`, `van`, `tussen`, `rond`, `omstreeks`, `voor`, `na`, `tot`, `tot en met`, `t/m`, `vanaf`, `begin`, `eind`, `medio`, `jaar`, `jaren`, `zomer`, `winter`, `herfst`, `lente`, `voorjaar` and `najaar`. A year that `en`, `of`, a comma or a range word joins to a year before it needs no word of its own, as in `in 1998 en 1999`. The first of two years that `t/m` or `tot en met` joins needs none either.

The number is a count when one of these follows it:

- a unit, a currency or a word of `time_vetoes`;
- a word of `count_words` or `measure_words`, as `man`, `keer`, `jaar` and `uur`;
- a lowercase word in -en or -s that is not in `not_plurals`, as `huizen`, `bezoekers` and `auto's`;
- such a word after a word in -e, as in `in 1200 nieuwe huizen`;
- the letters of a postcode and a place name, as in `1234 AB Ede`.

A count after a link makes the number before the link a count too, as in `tussen 1200 en 1500 mensen`.

`not_plurals` is a closed list of verb forms, participles and other words in -en or -s, as `waren`, `geboren`, `was` and `toen`. A verb or a participle that is not in the list reads as a plural noun, so the number before it reads as a cardinal. A plural noun that ends in another letter, as `musea`, does not show a count.

The year form is the default after these words because the two errors do not have the same cost. From 2000, the year form and the cardinal are the same words. From 1100 to 1999, a count in hundreds is normal Dutch: e-ANS 7.1.1.1.2 says "Veelvouden van 100 tussen 1000 en 2000 worden meestal uitgedrukt zonder de vorm duizend". Onze Taal, "Hoe spreek je 2026 uit?", accepts both "negentienhonderdveertig euro" and "duizend negenhonderdveertig euro", and calls the short year form "negentien-veertig" the standard for years. Taaladvies.net, "Uitspraak 2020: twintig twintig / tweeduizend twintig", gives the year form: "1914 als ‘negentienhonderdveertien’".

Two years with a hyphen or an en dash and no space, the second later, read as a range.

| Written | Tag | Spoken |
| --- | --- | --- |
| `De oorlog (1940-1945) was zwaar.` | `nl-NL` | De oorlog (negentienhonderdveertig tot en met negentienhonderdvijfenveertig) was zwaar. |

Onze Taal, "kort streepje (-) of lang streepje (–)", gives the hyphen in `1940-1945` the sense "‘tussen ... en’ of ‘tot en met’". For the en dash, Nederlands Taalbureau says "Zo kan het dienen in plaats van “tot en met” of “tegen” tussen twee waarden of namen". After `tussen`, `tussen de` and `tussen de jaren`, the word between the years is "en". The range stays as written before a count, after `met`, and when one of the two words before it is in `year_range_blockers`, as `factuur`, `model`, `pincode` and `uitslag`, or ends in `nummer` or `code`. A word of `phone_words` among the three words before it has the same effect. A number or a spelled abbreviation between the word and the range ends the effect, and so does a word of `year_prepositions` right before the range, as in `zijn model uit 1998-2001`. Another code or score with this shape reads as a range of years. A range of amounts, as `€ 5-€ 10`, is not read by this rule.

A year after a word of the list above, a month name or a year word is no part of a number in groups that follows it, so `sinds 1985 25 000 euro` reads both numbers. With no such word before it, a year and a number in groups stay as written. A currency symbol after such a year that starts an amount of its own belongs to that amount, so `In 1998 € 500 betaald` reads the year and "vijfhonderd euro". It belongs to the number before it when the number after it has the symbol after it, as in `van 1500 € 2000 €`, or counts a noun after a word that stands before prices too, such as `voor`, `van` and `tot`, as in `Voor 1500 € 3 nachten`.

The month abbreviations `jan.`, `feb.`, `mrt.`, `apr.`, `jun.`, `jul.`, `aug.`, `sep.`, `sept.`, `okt.`, `nov.` and `dec.` read as the month after a day, as in `1 jan. 1998`. A capital abbreviation reads only when a year follows it, because `Jan.` is also a name. With no day, an abbreviation stays as written. Onze Taal, "afkortingen van namen van dagen en maanden", lists them.

### Dates

A numeric date reads in the order day, month, year, or year, month, day. `12-03-2024`, `12-3-2024`, `12/03/2024`, `12.03.2024` and `2024-03-12` all read as "twaalf maart tweeduizend vierentwintig". The day and the month read through `chronologia.spoken.spoken_date`, and a year from 1100 to 2099 reads as the file reads a year, so `1-5-1998` reads as "één mei negentienhonderdachtennegentig". Any other year reads as a cardinal, as in `01-01-2150`. The year has four digits.

Onze Taal, "Datumnotatie", gives the order ("In het Nederlands is de volgorde dag, maand, jaar") and the slash form. Taaladvies.net, "Datumnotatie", gives the hyphen, the full stop and the reverse order: "De verkorte notatie krijgt streepjes of punten: 14-04-2011, 14.04.2011" and "is de volgorde omgekeerd: 20110414, 2011-04-14".

A date stays as written when it has no such day or month, as `31-02-2024` and `12-13-2024`, when its year has two digits, or when it has full stops and follows `versie`, `versies`, `versienummer`, `release`, `v`, `v.`, `artikel`, `artikelen`, `art.`, `paragraaf` or `§`. A `v` after a full stop, as in `m.i.v.`, is no version word. A run that reads as a phone number, as in `Bel 12-03-2024`, reads as a phone number. The form `20240312` with no separator reads as a number.

### Clock times

A clock time reads as a digital clock shows it: the hour, "uur", then the minutes. Taaladvies.net, "Kloktijden: acht uur zeventien / zeventien over acht / dertien voor halfnegen": "Het is ook mogelijk om de tijd te lezen zoals die op een digitale klok wordt weergegeven: 8.17 uur wordt dan gelezen als 'acht uur zeventien' en 16.50 uur als 'zestien uur vijftig'". A full hour reads the hour and "uur" only. The full stop and the colon are clock marks: Taaladvies.net, "8h30 / 8u.30 / 8.30 u. / 8.30 uur", gives "In een gewone tekst is 8.30 uur of 8.30 u. correct" and "Daarnaast is een notatie met dubbele punten mogelijk: 17:03:16". A clock time needs evidence: "uur" after it, or "om" before it, as in the same page, "De vergadering begint om 8.30 uur". So `16:9` and `de tijd 3:16` stay as written. No source gives a reading of the seconds, so a time with seconds stays as written. "het is" before the number is evidence too: Taaladvies.net, "Tien na of over drie", "Het is tien over drie", and WNT, "half" (I), "'t Is schier halff twee". With no "uur" written, an hour of 1 to 11 reads :15 and :30 as the quarters of the hour: the Taaladvies.net page gives "kwart over vier", and WNT, "half" (I), gives "Half één, half twee enz. [...] Benamingen met welke men de tijdstippen aanduidt, waarop het uur tusschen klokke twaalf en klokke één, kl. twee enz. voor de helft verstreken is". It writes the half as one word, as Taaladvies.net, "Kloktijden", writes "dertien voor halfnegen". So `Het is 2:30` reads as "Het is halfdrie". An hour from 12, as in `om 14.30 uur`, reads as a digital clock. "om" is no evidence when a word of `time_vetoes` (a currency word, a unit symbol, a word for percent or per mille, or "per") follows the number, as in `om 1.15 euro` and `om 2.50 per stuk`: these are amounts.

### Telephone numbers

A run of digits with phone evidence reads digit by digit, as in es and de: no source found for a spoken grouping of a Dutch number, and Wikipedia, "Telephone numbers in the Netherlands", gives only the written plan: "Geographical telephone numbers have nine digits", "06: mobile telephone operators", "Mobile telephone numbers, however, always have 10 digits", and "If dialling from abroad, the 0 (Zero) in front of the prefix must be omitted". The numbering plans of the Netherlands (country code 31, trunk prefix 0, 9 digits) and Belgium (country code 32, trunk prefix 0, 8 or 9 digits: Wikipedia, "Telephone numbers in Belgium") give a number with a trunk prefix its evidence. A leading `+` reads as "plus" (`sign_words`) and `00` "nul nul", then the country code digit by digit: "09 was used as the international access code before this changed to 00". The phone words come from the Wiktionary: "telefoon" ("een toestel waarmee men geluid over kan brengen door middel van galvanische stroom"), "telefoonnummer" ("een uniek nummer toegewezen aan een telefoonaansluiting"), "tel." ("(afkorting) van telefoonnummer"), "gsm" ("in de betekenis van 'mobiele telefoon'"), "mobiel" ("met betrekking tot mobiele telefonie"), "fax" ("een apparaat waarmee documenten per telefoon verzonden kunnen worden"), "bel" ("gebiedende wijs van bellen"), "bellen" ("telefoneren naar of met iemand"), "opbellen" ("iemand telefonisch proberen te bereiken"), "alarmnummer" ("telefoonnummer dat je ingeval van nood kunt bellen om hulp te vragen") and "noodnummer" ("een telefoonnummer om de hulpdiensten [...] snel te kunnen spreken"). The short codes are "112" ("geldt 112 als alarmnummer"; Wikipedia, "Telephone numbers in the Netherlands": "The emergency number is 112") and "101", the Belgian police ("112 and 100 (fire brigade and ambulance); 101 (police)", Wikipedia, "Telephone numbers in Belgium"); "100" stays a count, as in `Bel 100 keer`. A run joins a named run after "en" ("wordt gebruikt tussen de laatste woorden van een opsomming") or "of" ("en anders (nevenschikkend): gebruikt om een keuze aan te geven"). The article "de" ("bepaald lidwoord") and the preposition "naar" ("in de richting van") may stand between a phone word and a short code, as in `Bel de 112.` and `Bel naar 112.` Two years that a dash or a space joins, a number of three digits before or after a year, and a number with full-stop groups, the group mark of the file, have no phone evidence. A run of spaced groups reads as one number, so `phone_kept_shapes` is empty.

### Capital letters

`letter_names` gives the name of each letter. The Dutch Wiktionary gives each name as the pronunciation of its letter ("b" is /be/), and the file writes that sound in Dutch spelling. These sources write the name itself: Onze Taal, "Spelling geregeld", 14 Afkortingen, "es-em-es" and "vee-ie-pee"; the Onze Taal advice on y (onzetaal.nl/taalloket/y-klinker-medeklinker), "‘bee’ voor de b" and "‘zet’ voor de z"; Taaladvies.net, "PDF / pdf", "[pee-dee-ef]", "CC / cc", "[cee-cee]", "N.V. / NV / nv", "[en-vee]" and "[dee-wee-zet]"; Onze Taal 1997, letter "Uitspraak letterwoorden", "[pee-gee-em]" and "[erreetee]"; Wiktionary, "letterwoord", "havo: haavoo". No page writes aa, jee, kaa, el, kuu, uu or iks. The letter y has the names "Griekse ij", "i-grec" and "ypsilon" (Taaladvies.net, "IJ - alfabetisering"). The file reads "Griekse ij", the first of that page, which Onze Taal gives for the Netherlands and which holds Dutch words only. Onze Taal adds that "ypsilon" is frequent in Belgium too. No source gives other names for nl-SR.

A letter with a mark reads as its letter name and then the name of the mark: "accent aigu", "accent grave", "accent circonflexe", "trema", "cedille" and "tilde", each a Dutch word of the Wiktionary. No source gives this order for a spelled letter, so it is the choice of this library.

A run of three letters or more that splits into Dutch syllables reads as a word, as NAVO, HAVO, UNICEF and the words of a heading in capitals do. No source gives these tables in Dutch spelling, so the library chooses them. The onsets start from the clusters of Wikipedia, "Dutch phonology", Phonotactics, a secondary source. The other onsets, the codas and the vowels are the choice of the library, so that Dutch words and common loanwords read as words. A vowel with an accent counts as a vowel. A coda can also end in the t of a verb form, as in "burcht": Onze Taal, "d, t of dt", gives the stem plus t. A change of a table needs a check that ordinary words in capitals stay words and that initialisms stay spelled.

`letter_runs` holds the runs that the syllables read wrong:

- Wiktionary gives the letter-by-letter pronunciation of AAW, ABS, ADD, AED, AEK, AEX, AOV, AOW, AWW, BLEU, CAO, CIA, CIZ, COC, DAC, EEG, IAU, ICAO, IPA, ISS, IUGS, MUP, NAP, NOS, OVSE, SOS, UWV, VAE, WAO, WHO and WOZ (as in "WOZ-waarde"). It gives the same for AZ, EK, EO, EU, OV and WWW, which are in the list for a shouted sentence.
- Wiktionary gives ECS and IMF as initialisms ("initiaalwoord").
- Team Taaladvies, "Spelling van initiaalwoorden", lists CEO, EHBO, SUV and URL.
- Onze Taal, "Spelling geregeld", lists ICT and TIA. Onze Taal 1997 notes "[ennoowes]" for NOS next to "[nos]".
- VOF: Taaladvies.net, "N.V. / NV / n.v. / nv", names it with nv, which it says letter by letter.
- IJ is a word: Wiktionary gives /ɛi/. FAQ and SERV: Team Taaladvies, "Spelling van letterwoorden", "als een gewoon woord uitgesproken".
- OK stays as written: Taaladvies.net, "okay / OK / O.K. / o.k. / okee / oké", gives "Correct zijn oké en OK", Wiktionary gives /oˈke/, and the tables cannot write "oké". MEVR stays as written too, because it is the abbreviation "mevr.".
- HÉ, HÈ, ÉN, ÓF, TÉ, ÍK, ZÓ, DÉ, DÚ and NÚ stay words: each is a Dutch word with an accent. HMPF, KSST and TSK stay as written, as the other exclamations do.
- BRR, GRR, HM, MM, PFF, PST and SST stay words: the Dutch Wiktionary gives each as an exclamation. HMM, OW, PSST, SHH, SSST and TSS stay words too, and so do longer spellings such as HMMM, BRRR and GRRR. No source was found for these six, so they are the choice of this library.
- A Roman numeral from II to XXXIX stays as written. The file reads it only after the name of a ruler ([Rulers](#rulers)). The limit at XXXIX is the choice of this library: a numeral with L, C, D or M reads as a run, because CD, CV and MC are initialisms.

`letter_words` holds the words of two letters that a heading in capitals keeps, as NA, GA, AL and AF, each a word of the Dutch Wiktionary. The list is the choice of this library.

`letter_runs` also gives some of these words as words in any text: AF, AH, AL, DE, EN, ER, GA, HA, HO, IK, IN, JA, JE, IS, ME, NA, NU, OF, OH, OM, OP, TE, UW, WE, ZE and ZO. Wiktionary also gives IS as "Islamitische Staat", ME as "mobiele eenheid" and OM as the public prosecutor. They stay words, because stress in capitals is common and those readings are rare in running text. The list is the choice of this library.

`letter_initialisms` holds the initialisms that Dutch writes in lowercase and says letter by letter: Onze Taal, "Spelling geregeld" ("cao, cd, cfk, mbo, pc, sms, tv, vwo, zzp", "cv, gsm, html, ict, pvc, tbc", hbo and wc in "hbo’s" and "wc’s"), Taaladvies.net (pdf, cc, nv, bv, vof, vzw, adsl, isdn, http), Team Taaladvies (btw) and Wiktionary (dvd, gps, usb). "bv" is not in the list, because "bv." is also "bijvoorbeeld". A capital first letter is allowed only at the start of a sentence, so that a name, as `Cao`, stays a name.

## Sources

The rules cite the advice pages of the Nederlandse Taalunie (taaladvies.net), the advice pages of Genootschap Onze Taal and the Dutch Wiktionary. Currency names, unit names and the names of symbols and emoji come from CLDR 49. The section [Rules and sources](#rules-and-sources) quotes the page of each rule.

Each row in `tests/data/nl.tsv` cites a source. Guard rows pin text that the file leaves as written, because a wrong reading is worse than none. No native speaker has checked the rows.

## Limits

The file reads no identifiers, idioms, colours or web and email addresses. A range reads only when it is two years with a hyphen or an en dash. A Roman numeral reads only as the number of a ruler. A date reads when it is numeric, or with an SSML say-as `date`. A clock time reads with `uur` after it, `om` or `het is` before it, or an SSML say-as `time`. With no `uur` written, an hour of 1 to 11 reads :15 as "kwart over" the hour and :30 as "half" and the next hour, as in `Het is 2:30` ("Het is halfdrie"). A fraction with the denominator 4 reads "kwart", and the numerator 3 then gives the one word "driekwart". `supports("nl")` lists the forms it reads. Dutch also leaves these forms as written or reads them in a limited way:

| Written | Tag | Spoken | Limit |
| --- | --- | --- | --- |
| `Het 3ste boek.` | `nl-NL` | stays as written | The ordinal word of 3 is "derde", so the ending `ste` does not fit it. |
| `Ik had nog maar 1/2 fles water over.` | `nl-NL` | stays as written | The word for a half takes the form "halve" before some nouns, and the file does not know the noun. |
| `Het kost $ 2,50.` | `nl-NL` | Het kost twee komma vijf nul dollar. | Only an amount in euros reads its cents, because the source gives the spoken form for the euro only. |
| `Hij is 1,80 m lang.` | `nl-NL` | Hij is één komma acht nul meter lang. | Each digit after the decimal comma reads alone, as the CLDR spell-out rule of Dutch gives. |
| `In 1998.` | `nl-NL` | In negentienhonderdachtennegentig. | A number from 1100 to 2099 after `in` reads as a year, as Taaladvies.net reads a year of the twelfth to the twentieth century. A count noun after the number, as in `in 1998 huizen`, makes it a cardinal. |
| `Op 12-13-2024 om 14.30 uur.` | `nl-NL` | Op 12-13-2024 om veertien uur dertig. | There is no month 13, and Dutch writes the day before the month. |
| `Het is nu 14:30 precies.` | `nl-NL` | stays as written | A clock time with no `uur` after it and no `om` before it stays as written, because `16:9` and `3:16` have the same shape. |
| `De meting stopt om 17:03:16.` | `nl-NL` | stays as written | No source gives a reading of the seconds of a clock time. |
| `Een groei van 12 000 %.` | `nl-NL` | stays as written | A number with spaces between its groups stays as written before a percent sign or a dimension mark. |
| `Er zijn 12 000,5 liter.` | `nl-NL` | stays as written | A number with spaces between its groups and a decimal comma reads only in an amount. |
| `Het kost 10 000-20 000 euro.` | `nl-NL` | stays as written | The file reads no ranges. No group of a number grouped with spaces reads alone. |
| `Zij zit op het Leopold II Lyceum.` | `nl-NL` | stays as written | A capitalised word after the numeral of a ruler can name a school or a club. |
| `Ik sprak prof. Dat Nguyen.` | `nl-NL` | Ik sprak professor. Dat Nguyen. | "Dat" also starts a sentence, so the title keeps its full stop before this name. |
| `Neem 1 1/2 kan.` | `nl-NL` | stays as written | The form of "anderhalf" before this noun is not known. |
| `Een kamer van 3 × 4 m.` | `nl-NL` | stays as written | No source gives the Dutch word for the dimension mark. |
| `Het is 5 min lopen.` | `nl-NL` | Het is vijf min lopen. | `min` is also the word "min", so the file does not read it as a unit. |
| `Het kost 20 DKK.` | `nl-NL` | Het kost twintig DKK. | A currency code other than `EUR` stays as written. |
| `Ik heb appels/peren/enz.` | `nl-NL` | stays as written | An abbreviation that a mark joins to the word or number before it stays as written, so that a second pass reads the same text. |
| `Ik sprak Mr. Smith.` | `nl-NL` | stays as written | `Mr.` with a capital is also the English title, so only the lowercase `mr.` reads "meester". |

---
[← German](de.md) · [Home](../index.md) · [Danish →](da.md)
