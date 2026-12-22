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

The file reads cardinals, ordinals, decimals, fractions, expressions, telephone numbers, money, measures, percentages, years, clock times, abbreviations, runs of capital letters, lowercase initialisms, symbols, emoji and lexicon entries. Dutch has no grammatical gender that changes a number word, so the file declares none.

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

An ordinal takes the ending `e`, or the ending `de` or `ste` of its ordinal word, so `3de` and `21ste` read and `3ste` stays as written. An amount in euros with cents reads the euros, the currency name and then the cents, the short form that Onze Taal gives. Below one euro it reads in cents. The word `euro`, `Euro` or `EURO` after the number works as the sign `€` does. An amount with cents before a currency word with a suffix, as in `2,50 euro's` or `2,50 euro-cent`, stays as written, because the cents would read after the suffix. A whole amount before such a word reads, as in `5 euro's`.

A number can have a full stop or a space between its groups of three digits. An amount with spaces between its groups reads whole, as in `€ 12 000,50`. An amount or a measure whose whole part starts with 0 and holds more digits, as in `€ 05,00` or `012 000 kg`, stays as written, so that no group reads alone. A run of groups whose first group starts with 0 and that has a decimal comma, as in `012 000,5 kg`, stays as written too. A digit group after the last group shows a phone number and no number of groups. Each group without a leading 0 then reads as a cardinal, as in `Bel 020 123 4567.`, which reads "Bel 020 honderddrieëntwintig vierduizend vijfhonderdzevenenzestig." A run of groups of three digits whose first group starts with 0 shows no number of groups either, and it stays as written, as in `Bel 020 123 456.` Dutch writes a space after "duizend", as Taaladvies.net and Onze Taal give, so 4002 reads "vierduizend twee".

A four-digit year from 1000 to 2099 right after `in het jaar` or `anno`, with one space, one no-break space or one narrow no-break space between, reads as Dutch speakers say it. Taaladvies.net gives "negentienhonderdveertien" for 1914, a year from 1100 to 1999 reads as a count of hundreds, and Onze Taal gives "tweeduizend zesentwintig" for 2026. The file writes one form for a year before 2000, the count of hundreds, and does not write the short form "negentien veertien". Onze Taal (`onzetaal-hoe-spreek-je-jaartal-uit.html`) says of the short form: "Jaartallen tot 2000, zoals 1940 en 1998, spreek je vaak verkort uit [...] Die verkorte vormen zijn bij jaartallen de standaarduitspraak geworden". Taaladvies.net (`taaladvies-uitspraak-2020-twintig-twintig-of-tweeduizend-twintig.html`) says: "Jaartallen uit de twaalfde tot en met de twintigste eeuw worden vrijwel altijd uitgesproken als een honderdtal [...] Vaak wordt het woorddeel honderd in de uitspraak weggelaten. [...] 1914 als ‘negentien veertien’". Both pages accept the count of hundreds, so the file writes it. The short form is an accepted spoken variant that the file does not write. After `jaar` alone, after another preposition or after a mark, the number is often a count, as in `vorig jaar 1450 verkeersdoden`, `gedurende het jaar 1450 bezoekers` or `het jaar, 1450 mensen`. A line break or two spaces before the number also give a count. A number from 1100 to 2099 after the preposition `in` (`year_prepositions`) also reads as a year, as in `Dat was in 1914.`, unless a lowercase word that is not in `function_words`, or a word of `time_vetoes`, follows it, as in `in 1914 gevallen` or `in 2000 euro`. A count reads in full, as the same page gives it. The titles `dr.`, `drs.`, `ir.`, `prof.` and `mr.` read as their full words, and `ing.` only before a capital, because it also abbreviates "ingenaaid" and "ingeënt".

## Runs of capital letters

The `LETTERS` form is off by default. With the form on, a run of capital letters that splits into Dutch syllables stays as written, and any other run reads letter by letter. A list of initialisms in lowercase reads letter by letter too, as `btw` and `pdf`. The words below use `NormalizationParams().plus(Form.LETTERS)`.

| Written | Tag | Spoken, `LETTERS` on | Note |
| --- | --- | --- | --- |
| `Ik reis met NS en KLM.` | `nl-NL` | Ik reis met en es en kaa el em. | A run of two letters, or one with no syllables, reads letter by letter. |
| `De NAVO steunt UNICEF.` | `nl-NL` | stays as written | The runs split into syllables. |
| `De NOS meldt het.` | `nl-NL` | De en oo es meldt het. | The table spells a run that the syllables read wrong. |
| `Stuur het als pdf.` | `nl-NL` | Stuur het als pee dee ef. | A lowercase initialism of the list. |
| `Tv kijken met je cd's.` | `nl-NL` | tee vee kijken met je cee dee's. | A capital at the start of a sentence is allowed. The names are in lowercase. |
| `Print het op A4 in 3D.` | `nl-NL` | Print het op aa vier in drie dee. | One letter with digits. |
| `De vzw betaalt de btw.` | `nl-BE` | De vee zet wee betaalt de bee tee wee. | The three varieties share the names. |

No source gives a table of Dutch syllable onsets and codas in spelling, so this library chooses them. The list of runs that read against these tables is in the language file.

The names of the letters are aa, bee, cee, dee, ee, ef, gee, haa, ie, jee, kaa, el, em, en, oo, pee, kuu, er, es, tee, uu, vee, wee, iks, Griekse ij and zet. The letter y also has the names "i-grec" and "ypsilon", which Onze Taal gives, "ypsilon" often in Belgium. The file reads "Griekse ij" in every variety.

The lowercase initialisms are adsl, btw, cao, cc, cd, cfk, cv, dvd, gps, gsm, hbo, html, http, ict, isdn, mbo, nv, pc, pdf, pvc, sms, tbc, tv, usb, vof, vwo, vzw, wc and zzp. A word in an address, as `site.nl/pc`, stays as written. The docstring of [`nl.py`](../../text2spoken/lang/nl.py) gives the source of each name and list.

The say-as `characters` uses the same names, also with the form off.

Limits of the form:

| Written | Tag | Spoken, `LETTERS` on | Limit |
| --- | --- | --- | --- |
| `Werk bij ING of KRO.` | `nl-NL` | stays as written | The runs split into syllables, and no source of the file says that a speaker spells them. |
| `OK, we gaan.` | `nl-NL` | stays as written | Dutch says "oké", and the form cannot write it. |
| `Hij heeft ALS.` | `nl-NL` | stays as written | `ALS`, `ELF` and `OKT` are also Dutch words or abbreviations, so they keep the syllable reading. |
| `Koning Willem III komt.` | `nl-NL` | stays as written | A Roman numeral from II to XXI keeps its letters, because Dutch reads it as an ordinal and the file reads no Roman numeral. A single I, V or X is no run. |
| `De bv is nieuw.` | `nl-NL` | stays as written | `bv` is not in the list, because `bv.` is also "bijvoorbeeld". |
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

## Sources

The rules cite the advice pages of the Nederlandse Taalunie (taaladvies.net), the advice pages of Genootschap Onze Taal and the Dutch Wiktionary. Currency names, unit names and the names of symbols and emoji come from CLDR 49. The docstring of [`nl.py`](../../text2spoken/lang/nl.py) quotes the page of each rule.

Each row in `tests/data/nl.tsv` cites a source. Guard rows pin text that the file leaves as written, because a wrong reading is worse than none. No native speaker has checked the rows.

## Limits

The file reads no ranges, dates, identifiers, idioms, Roman numerals, colours or web and email addresses. A date reads only with an SSML say-as `date`, through chronologia. A clock time reads with `uur` after it, `om` or `het is` before it, or an SSML say-as `time`. With no `uur` written, an hour of 1 to 11 reads :15 as "kwart over" the hour and :30 as "half" and the next hour, as in `Het is 2:30` ("Het is halfdrie"). A fraction with the denominator 4 reads "kwart", as in `3/4` ("drie kwart"). `supports("nl")` lists the forms it reads. Dutch also leaves these forms as written or reads them in a limited way:

| Written | Tag | Spoken | Limit |
| --- | --- | --- | --- |
| `Het 3ste boek.` | `nl-NL` | stays as written | The ordinal word of 3 is "derde", so the ending `ste` does not fit it. |
| `Ik had nog maar 1/2 fles water over.` | `nl-NL` | stays as written | The word for a half takes the form "halve" before some nouns, and the file does not know the noun. |
| `Het kost $ 2,50.` | `nl-NL` | Het kost twee komma vijf nul dollar. | Only an amount in euros reads its cents, because the source gives the spoken form for the euro only. |
| `Hij is 1,80 m lang.` | `nl-NL` | Hij is één komma acht nul meter lang. | Each digit after the decimal comma reads alone, as the CLDR spell-out rule of Dutch gives. |
| `In 1998.` | `nl-NL` | In negentienhonderdachtennegentig. | A number from 1100 to 2099 after `in` reads as a year, as Taaladvies.net reads a year of the twelfth to the twentieth century. A count noun after the number, as in `in 1998 huizen`, makes it a cardinal. |
| `Op 12-03-2024 om 14.30 uur.` | `nl-NL` | Op 12-03-2024 om veertien uur dertig. | A numeric date stays as written, because the plain text does not show the order of its fields. |
| `Het is nu 14:30 precies.` | `nl-NL` | stays as written | A clock time with no `uur` after it and no `om` before it stays as written, because `16:9` and `3:16` have the same shape. |
| `De meting stopt om 17:03:16.` | `nl-NL` | stays as written | No source gives a reading of the seconds of a clock time. |
| `Een groei van 12 000 %.` | `nl-NL` | stays as written | A number with spaces between its groups stays as written before a percent sign or a dimension mark. |
| `Er zijn 12 000,5 liter.` | `nl-NL` | stays as written | A number with spaces between its groups and a decimal comma reads only in an amount. |
| `Het kost 10 000-20 000 euro.` | `nl-NL` | stays as written | The file reads no ranges. No group of a number grouped with spaces reads alone. |
| `Ik noem koning Leopold II.` | `nl-NL` | stays as written | A Roman numeral after a name stays as written. Taaladvies.net reads `Leopold II` as "Leopold de Tweede". |
| `Een kamer van 3 × 4 m.` | `nl-NL` | stays as written | No source gives the Dutch word for the dimension mark. |
| `Het is 5 min lopen.` | `nl-NL` | Het is vijf min lopen. | `min` is also the word "min", so the file does not read it as a unit. |
| `Het kost 20 DKK.` | `nl-NL` | Het kost twintig DKK. | A currency code other than `EUR` stays as written. |
| `Ik heb appels/peren/enz.` | `nl-NL` | stays as written | An abbreviation that a mark joins to the word or number before it stays as written, so that a second pass reads the same text. |
| `Ik sprak Mr. Smith.` | `nl-NL` | stays as written | `Mr.` with a capital is also the English title, so only the lowercase `mr.` reads "meester". |

---
[← German](de.md) · [Home](../index.md) · [Danish →](da.md)
