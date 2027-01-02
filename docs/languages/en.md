# English

<!-- agent-hint
covers: what the English file reads, its varieties, options, sources and limits.
source: text2spoken/lang/en.py, tests/data/en.tsv
generated: no
verify: `python scripts/check_doc_page.py docs/languages/en.md`
see: ../addresses-letters-and-emoji.md, ../money-units-and-symbols.md
-->

The file `text2spoken/lang/en.py` reads English. It needs no extra, because its number words come from the CLDR spell-out rules.

## What it reads

The file reads cardinals, ordinals, decimals, fractions, ranges, expressions, dates, times, years, money, measures, percentages, telephone numbers, runs of capital letters, abbreviations, idioms, Roman numerals, colours, e-mail and web addresses, symbols, emoji and lexicon entries.
The file reads no identifiers. The `LETTERS` and `EMOJI` forms are off by default, so a letter code such as `GPS` or `X5` stays as written unless the `LETTERS` form is on.

| Written | Tag | Spoken |
| --- | --- | --- |
| `Dr Smith paid £3.50 for 2 tickets on 14 March 2024.` | `en-GB` | Doctor Smith paid three pounds and fifty pence for two tickets on the fourteenth of March twenty twenty-four. |
| `Meet on 03/04/2025 at 7:30 pm.` | `en-US` | Meet on March fourth twenty twenty-five at seven thirty PM. |
| `Room 101 is 5 km away.` | `en-GB` | Room one hundred and one is five kilometres away. |
| `Room 101 is 5 km away.` | `en-US` | Room one oh one is five kilometers away. |
| `Write to ann@example.com.` | `en-GB` | Write to ann at example dot com. |
| `Call 911 now.` | `en-US` | Call nine one one now. |
| `© 2024` | `en-GB` | copyright two thousand and twenty-four |
| `The Prof. arrived.` | `en-US` | The Professor arrived. |
| `It costs 23,88 €.` | `en-US` | It costs twenty-three euros and eighty-eight cents. |

[Money, units and symbols](../money-units-and-symbols.md) describes the units, currencies and symbols of CLDR, which English reads. [Addresses, letters and emoji](../addresses-letters-and-emoji.md) describes the addresses and the emoji.

## Varieties

| Tag | Notes |
| --- | --- |
| `en-GB` | The default variety. A bare `en` reads as `en-GB`. Reads `12/03/2024` day first, and "one hundred and one" |
| `en-US` | Reads `12/03/2024` month first, and "one hundred one" |

Every other `en-*` tag reads the variety that `linguatag.closest_lang` gives it, so `en-AU` reads `en-GB`.

## Options

| Option | Values | Default (`en-GB`) | Default (`en-US`) |
| --- | --- | --- | --- |
| `date_order` | `DMY`, `MDY`, `YMD` | `DMY` | `MDY` |
| `clock` | `12h`, `24h` | `12h` | `12h` |
| `minute_style` | `number`, `phrase` | `number` | `number` |
| `decimal_mark` | `,`, `.` | `.` | `.` |
| `scale` | `short` | `short` | `short` |
| `phone_regions` | `AE`, `BR`, `EG`, `ES`, `FR`, `GB`, `PT`, `SA`, `US` | `GB` | `US` |
| `default_gender` | changes nothing | - | - |
| `register` | changes nothing | - | - |

## Sources

Number words come from the numtag writer. `en-IN` and the years take their words from CLDR RBNF, because numtag has no Indian English writer. Unit words, currency names and symbol names come from CLDR 49. The names of the address symbols come from Wiktionary, and the letter names from Wikipedia, "English alphabet", which gives them from the Oxford English Dictionary. The vulgar fraction characters come from the Unicode 17.0 Character Database, `UnicodeData.txt`. The fraction words follow Wikipedia, "English numerals", and the U.S. Government Publishing Office *Style Manual* (2016). The syllable rule of the `LETTERS` form follows Wikipedia, "English phonology" and "English orthography". The docstring of [`en.py`](../../text2spoken/lang/en.py) gives each source.

The test rows in `tests/data/en.tsv` name their source. The `checked_by` column shows that no native speaker has checked them.

## Roman numerals

A Roman numeral reads only where a rule gives its reading. Every other numeral stays as written, because a capitalised word alone does not tell a title of a work, a product or a council from a name.

A regnal number reads "the" and an ordinal. Wikipedia, "Roman numerals", says that regnal numbers "are usually read as ordinals". A regnal number follows a regnal title and a name, such as King, Queen, Pope, Saint, Emperor or Tsar before the name, or a name of the `regnal_names` table. Only spaces part the title, the name and the numeral. One mark can also part the title from a name of `regnal_names`, as an apposition does in `the Holy Roman Emperor, Henry V` and `our king [Charles I]`. The marks are the comma, the parentheses, the square brackets, the straight and curly double quotes, the single quotes and the guillemets `«` and `»`. A single quote, `'` or `’`, is also an apostrophe, as in `the princess' Charles`, so it parts the title from the name only when it opens a quote: a space comes before it and the name comes after it. A slash, a colon, two marks or any other mark after the title leaves the text as written, and so does any mark before a name outside `regnal_names`. The `regnal_names` table holds the names from the Wikipedia lists of monarchs, popes and emperors that the docstring of `en.py` names, such as Adrian, the name of six popes, and Gustav, a name of the kings of Sweden.

A generational suffix from II to IV reads the same way. Wikipedia, "Name suffix", says: "he can use the II suffix, which is pronounced "the second"". The suffix follows exactly two words: a given name and a surname. The file `text2spoken/data/en/given_names.json` holds 6,515 given names, the 1,000 names of each sex that the US Social Security Administration records most often in each year from 1900 to 2020. The file `text2spoken/data/en/surnames.json` holds the 1,000 most frequent surnames of the 2010 US census. Many given names are also words, such as Star or Golden, and the surname check keeps a title of a work such as `Star Trek II` as written. A title of a work, a company, a product or a place that is built from a given name and a surname of the two files reads as a person, as `Harry Potter IV` and `Morgan Stanley III` do. The text alone does not tell such a name from a person.

After a noun of a series, the numeral reads as a cardinal. The nouns of the `roman_nouns` table are chapter, volume, book, act, grade, episode, section, part, phase, class, level, stage, type, war, and the names World War and Super Bowl. A numeral of the `roman_words` table, such as `XL`, `MX` or `CD`, is also a word or an initialism. It reads only after a noun of the `roman_letter_nouns` table, whose members take numbers and never letters (chapter, volume, book, act, episode, war, World War and Super Bowl), and only when no word in lowercase follows it. A class, a type, a part, a phase, a grade, a section, a stage and a level are labelled with letters too, so after these nouns a numeral of `roman_words` stays as written. A numeral of one letter reads only after a regnal title and a name, and after a noun of two words. After a name, the numeral reads only up to 30.

| Written | Spoken (`en-GB`) | Note |
| --- | --- | --- |
| `Henry VIII had six wives.` | Henry the Eighth had six wives. | A regnal number. |
| `King Harald V of Norway.` | King Harald the Fifth of Norway. | One letter reads after a regnal title and a name. |
| `John Smith III spoke.` | John Smith the Third spoke. | A generational suffix after a given name and a surname. |
| `Hank Williams III sang.` | Hank Williams the Third sang. | A generational suffix after a given name and a surname. |
| `Rocky II was a hit.` | stays as written | No rule names `Rocky`, so the numeral stays as written. |
| `Vatican II changed the Mass.` | stays as written | No rule names `Vatican`, so the numeral stays as written. |
| `Read Chapter IV.` | Read Chapter Four. | A noun of a series. |
| `Read Chapter XL.` | Read Chapter Forty. | `XL` is a word of `roman_words`, and no word in lowercase follows it. |
| `Type II diabetes.` | Type Two diabetes. | A noun of a series. |
| `It is a type MX record.` | stays as written | `MX` is an initialism of `roman_words`, and a word in lowercase follows it. |
| `He drove a Class CL.` | stays as written | A class is labelled with letters too. |
| `The Super Bowl XL Champions came home.` | The Super Bowl Forty Champions came home. | Super Bowl takes numbers and never letters. |
| `World War I began.` | World War One began. | One letter reads after a noun of two words. |
| `Malcolm X spoke.` | stays as written | One letter after a name needs a regnal title. Malcolm is also the name of four kings of Scotland. |
| `Adrian IV was the only English pope.` | Adrian the Fourth was the only English pope. | A name of `regnal_names`. |
| `Venice gets a queen / Best I've ever seen.` | stays as written | A slash parts the title from the next word. |
| `The first Bosnian King, Tvrtko I, held the fortress.` | The first Bosnian King, Tvrtko the First, held the fortress. | A comma before a name of `regnal_names` is an apposition. |
| `I pray God our king [Charles I] may follow him.` | I pray God our king [Charles the First] may follow him. | A bracket before a name of `regnal_names` opens an apposition. |
| `The emperor «Pedro I» signed the decree.` | The emperor «Pedro the First» signed the decree. | A guillemet opens an apposition. |
| `Was it the princess' Charles I danced with?` | stays as written | The apostrophe of a possessive opens no apposition, so `I` stays a pronoun. |
| `Hail the king: Henry V opens tonight.` | stays as written | A colon parts the title from the name. |
| `Harry Potter IV was a working title.` | Harry Potter the Fourth was a working title. | A title built from a given name and a surname reads as a person. |
| `Baltimore MD is far.` | stays as written | No rule names `Baltimore`, so the initialism `MD` stays as written. |

## Runs of capital letters

A run that splits into English syllables stays as written, and any other run reads letter by letter. A table in the language file holds the runs that the rule reads wrong, such as `CIA`, `IRS`, `USA`, `IBS` and `IDS`, which read letter by letter. An e-mail or web address reads as an address, and not as a run.

| Written | Spoken (`en-GB`, `LETTERS` on) | Note |
| --- | --- | --- |
| `NATO met.` | stays as written | The run splits into English syllables. |
| `The CIA met.` | The see i a met. | The table spells it. |
| `Ask the CEO.` | stays as written | Limit: no source in the language file names it, so the rule reads it as a word. |
| `Ask WHO.` | stays as written | Limit: as for `CEO`. |
| `ABS brakes.` | stays as written | Limit: an English coda takes the s of the -s/-z morpheme, so a vowel, a consonant and s can read as a word. |
| `Check ITS data.` | stays as written | Limit: as for `ABS`. |
| `IBS and IDS.` | i bee ess and i dee ess. | `letter_runs` lists the ones that a source spells. |

The limits that English shares with Portuguese are on the [Addresses, letters and emoji](../addresses-letters-and-emoji.md#runs-of-capital-letters) page. [Letter names in English phonemizers](#letter-names-in-english-phonemizers) gives how English phonemizers read the letter names.

## Everyday forms

Lists, messages, recipes and alerts write short forms. English reads most of them as a speaker says them, and the notes name those that stay as written. A name such as `time_words` is a word list of the language data: `python -m text2spoken.export en` prints every list.

| Written | Tag | Spoken | Note |
| --- | --- | --- | --- |
| `Meeting Tue, Dec 29 at 10 AM.` | `en-US` | Meeting Tuesday, December twenty-ninth at ten AM. | A short day reads right before a date or a clock time, in a range, or right after a word such as `on`, `next` or `every`. `Sun` needs the date, the time or the range, because `on Sun` can name a star or a company. |
| `Closed January 5-7.` | `en-US` | Closed January fifth to seventh. | Two days of one month. |
| `In Dec. 12 people left.` | `en-US` | In Dec. twelve people left. | After a short month name, a number that counts the next word is no day. After a full month name it still reads as a day. |
| `It's 9:20 in Montreal.` | `en-US` | It's nine twenty in Montreal. | `it's`, or a word of `time_words` such as `at` or `until`, names a clock time. |
| `The meeting is 9:20-10:45.` | `en-US` | The meeting is nine twenty to ten forty-five. | Two times in one range. |
| `Open 2-4 PM.` | `en-US` | Open two to four PM. | One day period belongs to both times. |
| `Timer for 9 min 20 s.` | `en-US` | Timer for nine minutes twenty seconds. | |
| `The trip takes 1h20.` | `en-US` | The trip takes one hour twenty minutes. | English says the word "minutes" in a duration. |
| `He weighs 180 lbs.` | `en-US` | He weighs one hundred eighty pounds. | |
| `He is 6'2".` | `en-US` | He is six foot two. | |
| `Add 2 1/2 tbsp of oil.` | `en-US` | Add two and a half tablespoons of oil. | |
| `A 12 oz can.` | `en-US` | A twelve ounce can. | The unit after a whole number is singular when a determiner stands right before the number and the next word is a lowercase word that can be part of a noun phrase. With another determiner, such as `the`, the word must end in neither `-ed` nor `-ing`, and with `a` or `an` it may. A fraction alone takes the singular, and a mixed number the plural, unless `a` or `an` stands before it. |
| `The 3 lb chicken.` | `en-US` | The three pound chicken. | `the` gives a whole number the singular when the next word can be part of a noun phrase. |
| `The 3 lb green chicken.` | `en-US` | The three pound green chicken. | An adjective after the unit still gives the singular. |
| `The 3 lb canned chicken.` | `en-US` | The three pounds canned chicken. | A word that ends in `-ed` or `-ing` after the unit keeps the plural. |
| `The 1/2 lb chicken.` | `en-US` | The one-half pound chicken. | A fraction alone takes the singular. |
| `The 2 1/2 lb chicken.` | `en-US` | The two and a half pounds chicken. | A mixed number takes the plural. |
| `A 2 1/2 lb chicken.` | `en-US` | A two and a half pound chicken. | `a` gives a mixed number the singular. |
| `They raised $2.3B.` | `en-US` | They raised two point three billion dollars. | The capital letter touches the number. |
| `It costs $10-20.` | `en-US` | It costs ten to twenty dollars. | One symbol belongs to both amounts. |
| `A 10-20% chance.` | `en-US` | A ten to twenty percent chance. | |
| `Flight 370 leaves.` | `en-US` | Flight three seventy leaves. | A label number. |
| `We are building 250 homes.` | `en-US` | We are building two hundred fifty homes. | A number that counts the next word is no label. |
| `Take bus 110.` | `en-GB` | Take bus one one oh. | British English reads the digits of a bus number of three digits. A number of four digits reads in pairs: bus 1204 is "twelve oh four". |
| `The score is 3-1.` | `en-US` | The score is three one. | A round ten and one digit take "to": `won 30-7` is "won thirty to seven". So does a score with a number of three digits. |
| `They won 3-4 in a row.` | `en-US` | They won three to four in a row. | A lower first number makes a range, except beside another score. |
| `Mr. and Mrs. Jones called.` | `en-US` | Mister and Missus Jones called. | |
| `See p. 5, w/ notes.` | `en-US` | See page five, with notes. | |
| `It costs $19.99/month.` | `en-US` | It costs nineteen dollars and ninety-nine cents per month. | A slash after a price and before a word of `rate_words`. |
| `It costs $10-20/month.` | `en-US` | It costs ten to twenty dollars per month. | A range of prices and a scale letter take the rate too. |
| `The store is closed on 12/25.` | `en-US` | The store is closed on December twenty-fifth. | The order is that of `date_order`. The date needs a word such as `on`, `due` or `until`, or a short day name, right before it, and two digits in one of the two numbers. |
| `The store is closed on 1/05.` | `en-US` | The store is closed on January fifth. | Two digits in the second number make the date. |
| `The store is closed on 12/5.` | `en-US` | The store is closed on December fifth. | Two digits in the first number make the date too. |
| `The store is closed on 1/5.` | `en-US` | The store is closed on one-fifth. | One digit in each number reads as a fraction. |
| `Closed Fri 1/5.` | `en-US` | Closed Friday one-fifth. | A short day name does not make a date of one digit in each number. |
| `The store is closed on 7/4.` | `en-US` | stays as written | One digit in each number, and the first is not the smaller. |
| `From 1939 to 1945 he fought.` | `en-US` | From nineteen thirty-nine to nineteen forty-five he fought. | A noun after the second number makes both a count. |

### Ratios, durations, streets and winds

A form with two readings reads only when a word near it shows which one it is.

| Written | Spoken (`en-US`) | Note |
| --- | --- | --- |
| `A 16:9 monitor.` | A sixteen by nine monitor. | A shape of `screen_shapes` near a word of `screen_words`. |
| `The ratio is 2:1.` | The ratio is two to one. | Two numbers near a word of `ratio_nouns`. |
| `She finished in 1:23:45.` | She finished in one hour twenty-three minutes forty-five seconds. | "in" shows a duration. |
| `The time was 1:23:45.` | stays as written | A clock time or a duration. |
| `I live on Main St.` | I live on Main Street. | A type of street after a name. `St.` also needs a word such as "on" or "down", a house number, an ordinal or a name of `street_names`, such as "Main". |
| `Ohio St. beat Michigan.` | stays as written | A state before `St.` names a university too. |
| `Port St. Lucie` | Port Saint Lucie | `St.` reads "Saint" after a word of `saint_places`, such as "Port", when the name after it is in `saint_names`, as here. Before a name that is in no list, it reads when no capitalised word stands before `St.`, as in `We visited St. Foobar.`, and stays after one, as in `See St. Foobar.`, unless that word opens a sentence, as in `At St. Foobar.`, or is Mount, Mt, Port, Fort or Sault, as in `Port St. Foobar.`. With a word such as "on" or "at" before another name, as in `at Bury St Edmunds`, it stays as written. |
| `We visited St. Foobar.` | We visited Saint Foobar. | No capitalised word stands before `St.`. |
| `See St. Foobar.` | stays as written | `See` opens no sentence and is not one of Mount, Mt, Port, Fort or Sault. |
| `At St. Foobar.` | At Saint Foobar. | `At` opens a sentence. |
| `Port St. Foobar.` | Port Saint Foobar. | "Port" is one of Mount, Mt, Port, Fort and Sault. |
| `Down St. Patrick.` | Down Saint Patrick. | The name after `St.` is in `saint_names`. A word of `street_leads` before another name keeps `St.` as written, as in `on Main St. Patrick.`. |
| `on Main St. Patrick.` | stays as written | `on` stands before the name `Main`, so `St.` stays as written. |
| `We visited St. May.` | stays as written | A month after `St.` keeps it as written. |
| `She lives on Elm Dr.` | She lives on Elm Drive. | `Dr.` needs a word such as "on", or a house number, before the name. |
| `The Wall St. Journal` | stays as written | Between two words with a capital, `St.` can mean "Street" or "Saint", so it stays as written. `Church St. Station` stays for the same reason. |
| `Wind NE at 10 mph.` | Wind northeast at ten miles per hour. | A point of the compass beside a word of `wind_words`. |

## Fractions

A fraction reads its numerator as a cardinal and its denominator as an ordinal. A half and a quarter read "half" and "quarter". A mixed number reads its whole part, "and", and its fraction, with "a" for one half and one quarter. A vulgar fraction character, such as `½`, `¾` or `⅓`, reads as the fraction that Unicode decomposes it to. `⅟` and the digits after it read as one over those digits. A percent sign after a vulgar fraction reads the percent word. A unit of `fraction_units`, the units that recipes and distances write so, reads after a fraction: `1/2 lbs` and `2 1/2 tbsp`. Any other unit after a fraction, such as `kg` or `ml`, keeps the fraction as written, and so does a whole part with a leading zero, and a currency sign before a mixed number with a vulgar fraction character.

| Written | Spoken (`en-GB`) | Note |
| --- | --- | --- |
| `Fill 3/4 of the jar.` | Fill three-quarters of the jar. | |
| `Only 15/16 remained.` | Only fifteen-sixteenths remained. | |
| `It took 1 1/2 hours.` | It took one and a half hours. | A mixed number. |
| `About ⅔ of voters agreed.` | About two-thirds of voters agreed. | `⅔` reads as `2/3`. |
| `Add 6¼ cups.` | Add six and a quarter cups. | The whole part touches the fraction. |
| `Rates rose 2½%.` | Rates rose two and a half per cent. | A percent sign follows the fraction. |
| `Take ⅟4 of it.` | Take one-quarter of it. | `⅟4` reads as `1/4`. |
| `It cost £1½.` | It cost £1½. | A currency sign comes before the mixed number. |
| `Add ¾ kg of flour.` | stays as written | A unit that is not in `fraction_units` follows the fraction. |
| `Add 2 1/2 lbs.` | Add two and a half pounds. | `lbs` is in `fraction_units`. |
| `Due 3/4/2025.` | Due the third of April twenty twenty-five. | Three numbers make a date, not a fraction. |

## Limits

| Written | Tag | Spoken | Limit |
| --- | --- | --- | --- |
| `She works at Rosewood St.` | `en-US` | stays as written | After "at", "to", "of" or "from", `St.` also ends the name of a university, so only a house number, a name of `street_names` or an ordinal shows a street. |
| `We stayed at Bury St Edmunds.` | `en-GB` | stays as written | `St` between two capitalised names is "Street" or "Saint". |
| `Maroon 5 ft. Cardi B` | `en-GB` | Maroon five ft. Cardi B | `ft` before a word with a capital does not read as feet, because `ft.` also names "featuring" in a music credit. |
| `In 5 µm holes.` | `en-GB` | In five micrometres holes. | No determiner stands before the number, so the unit reads in the plural. |
| `The 5 µm holes.` | `en-GB` | The five micrometre holes. | `The` stands right before the number and the next word ends in neither `-ed` nor `-ing`, so the unit reads in the singular. |
| `The 5 µm canned holes.` | `en-GB` | The five micrometres canned holes. | A word that ends in `-ed` or `-ing` after the unit keeps the plural. |
| `The screen is 65" wide.` | `en-US` | The screen is sixty-five" wide. | An inch mark alone is also a closing quote, so only a height reads it. |
| `The lap took 05:12.` | `en-GB` | stays as written | Near a word of `duration_words` the two numbers can be minutes and seconds. Only three numbers, as in `1:23:45`, read as a duration. |
| `Set an alarm for 7:30.` | `en-US` | stays as written | No zero stands before the hour, and no word such as `set` stands right before "for". `7:30 AM` reads. |
| `The alarm is set for 07:30.` | `en-US` | The alarm is set for seven thirty. | `set` stands right before "for" and a zero stands before the hour. |
| `The alarm is set for 7:30.` | `en-US` | stays as written | No zero stands before the hour. |
| `The party is 12/31.` | `en-US` | The party is twelve thirty-firsts. | With no word such as `on` before it, a month and a day read as a fraction. |
| `The ratio is 09:20.` | `en-GB` | stays as written | A number with a leading zero near a word of `ratio_words` can be a ratio or a clock time, so it stays as written. `The ratio is 9:20.` reads "nine to twenty". |
| `The angle is 6′2″.` | `en-GB` | stays as written | Near a word of `angle_words` the marks are minutes and seconds of arc, not feet and inches. |
| `It cost -$10-20.` | `en-US` | stays as written | A sign before the symbol leaves open whether it belongs to both numbers. |
| `It ended 2-2.` | `en-GB` | stays as written | A score needs a word of `score_words` in the three words before it. |
| `It costs $23,88.` | `en-US` | stays as written | A decimal comma reads only next to `€`, the currency that CLDR writes with the comma in German, Spanish, French and Italian. |
| `I will march 5 2020 miles.` | `en-US` | I will March fifth twenty twenty miles. | A month name in lowercase reads as a month before a day and a year, so that `july 25 2012` reads as a date. The verb `march` before two numbers also reads as a date. |
| `Under Jan II Corps attacked.` | `en-GB` | Under Jan the Second Corps attacked. | A name of `regnal_names` reads its numeral anywhere, also in the name of a ship, a club or a military unit. Jan is the name of three kings of Poland and also the short form of January. |

The limits that English shares with Portuguese are on the [Money, units and symbols](../money-units-and-symbols.md#limits) page.

## Edge cases

These cases come from tests that feed the library unusual text. A reader of ordinary prose rarely meets them.

### Letter names in English phonemizers

A letter reads by the name that Wikipedia, "English alphabet", gives from the Oxford English Dictionary, with `zed` in `en-GB` and `zee` in `en-US`. C reads `see`, another spelling of its name, because the English phonemizer misaki has no `cee` in its American lexicon. An address reads the same names.

`a`, the name of A, reads as the article inside a phrase, so `nine a em` and `a at bee dot com` read the article in every English phonemizer measured. Before a full stop, espeak-ng and misaki read `a` as the letter name, as in `u ess a.` for `the USA.`. The other spelling `ay` reads as "aye", the name of I, in espeak-ng, so the table keeps `a`.

| Written | Spoken (`en-US`, `LETTERS` on) |
| --- | --- |
| `Call the BBC at 9 AM.` | Call the bee bee see at nine a em. |
| `Mail a@b.com now.` | Mail a at bee dot com now. |
| `I live in the USA.` | I live in the u ess a. |

### Addresses on a second pass

A word of a spoken address can become the key or the context of another form on a second pass, so the second pass changes the first. Five rules cause it:

| Written | Spoken (`en-GB`) | Second pass (`en-GB`) | Why |
| --- | --- | --- | --- |
| `See a@b.etc.` | See a at bee dot etc. | See a at bee dot et cetera. | The last label and the full stop after it form an abbreviation. |
| `Write x.com@ 9:30` | Write ex dot com at 9:30 | Write ex dot com at nine thirty | A final `@` reads "at", and a second pass takes it as the time word of a time after it. Only spaces or punctuation can stand between them. |
| `Write x.com@ (9:30)` | Write ex dot com at (9:30) | Write ex dot com at (nine thirty) | The same holds inside brackets. |
| `See example.com/May 05 for details.` | See example dot com slash May 05 for details. | See example dot com slash May fifth for details. | A month name as the first or the last label of an address forms a date with the digits next to it. |
| `On 05 May@x.com we met.` | On 05 May at ex dot com we met. | On the fifth of May at ex dot com we met. | The same rule, with the month name as the first label. |
| `Pay 2,51 €m.www.x.in` | Pay 2,51 € em dot double-u double-u double-u dot ex dot i en | Pay two euros and fifty-one cents em dot double-u double-u double-u dot ex dot i en | A currency sign that starts an address stays as written in its reading. The first pass keeps the number before it, because the sign touches the letter after it. The reading puts a space after the sign, and a second pass reads the number and the sign as money. |
| `No.00 €1,000.www.x.in` | No.00 € one , zero zero zero dot double-u double-u double-u dot ex dot i en | No.zero euros one , zero zero zero dot double-u double-u double-u dot ex dot i en | The same rule, with a digit after the sign. |
| `Chapter XIV٢http://x` | Chapter XIV two aitch tee tee pee colon slash slash ex | Chapter Fourteen two aitch tee tee pee colon slash slash ex | An address keeps a Roman numeral as written, and a second pass reads it. |

### Currency signs next to other text

| Written | Tag | Spoken | Second pass | Why |
| --- | --- | --- | --- | --- |
| `x@€ 08` | `en-GB` | ex at € 08 | ex at eight euros | A currency sign at the start or the end of an address stays as written in the address, and a second pass reads it with the number next to it. |
| `x@₦ 08` | `en-GB` | ex at ₦ 08 | ex at eight Nigerian nairas | The same holds for the signs of the CLDR currencies. |
| `$0–0USD+2$` | `en-US` | `$0–0USD+two dollars` | zero dollars to zero dollars+two dollars | A money range whose last amount ends in a letter code, with a joiner and a digit after it, stays as written, and the amount after the joiner reads. |
| `€2 07946001800` | `en-GB` | two euros zero seven nine four six zero zero one eight zero zero | two euros zero seven nine four six zero zero one eight zero zero | An amount right before a run of digits that starts with `0` reads, and the run reads digit by digit after it. |
| `USD20 07946001800` | `en-GB` | twenty dollars zero seven nine four six zero zero one eight zero zero | twenty dollars zero seven nine four six zero zero one eight zero zero | The same rule. |

With the `LETTERS` form on, an amount before a symbol and digits reads, and the symbol and the digits read after it:

| Written | Spoken (`en-US`, `LETTERS` on) | Second pass (`en-US`, `LETTERS` on) |
| --- | --- | --- |
| `US$0 0∇2` | zero dollars zero nabla two | zero dollars zero nabla two |

The edge cases that English shares with Portuguese are on the [Money, units and symbols](../money-units-and-symbols.md#limits) and [Addresses, letters and emoji](../addresses-letters-and-emoji.md#edge-cases) pages.

## Rules and sources

The rules of this section and the sources that support them are those that `text2spoken/lang/en.py` follows.

### Number words

Number words come from CLDR RBNF. American English writes no "and" in the whole part of a number, and British English writes "one hundred and one" (Wikipedia, "English numerals"), so each variety names its rule set. The design page, `design.md#design-5-4`, gives the measured reason for each speller.

### Mixed numbers

A mixed number reads its whole part, "and", and its fraction: Wikipedia, "Fraction", Mixed numbers: "The mixed number 2+3/4 is spoken two and three quarters or two and three fourths", "with the integer and fraction portions connected by the word and". A numerator 1 over 2 or 4 reads "a": Wikipedia, "English numerals", Fractions and decimals: "Fractions together with an integer are read as follows": "one and a half", "six and a quarter", "seven and five eighths". Every other fraction reads as a fraction alone reads, as "two and one-third".

### Unit words

Unit words come from CLDR 49 (`cldr-units-full`, the `long` patterns of en-GB and en). A symbol that cannot be a plain word, such as `km/h`, `°C` or `µm`, reads with no list. `unit_symbols` names the symbols made only of letters that read as units: the SI symbols `kg`, `g`, `mg`, `km`, `m`, `cm`, `mm` and `ml`, and `mph`, `MHz`, `GHz` and `MB`. Other CLDR symbols are also words or letters of running text, so `1 in 3`, `Plan 2 A` and `29 GB golds` read no unit. `GB` names Great Britain as often as gigabytes (`design.md#design-4-7`), and `ft.` names "featuring" in a music credit, as in `Maroon 5 ft. Cardi B`.

`extra_units` holds the units of recipes, distances and timers: `mi`, `ft`, `yd`, `lb`, `oz`, `sq ft`, `tsp`, `tbsp`, `hr`, `min`, `sec`, `h`, `°` and `¢`, with the plural spellings that Wiktionary gives. They read as the CLDR 49 en names of the units. They stand outside `unit_symbols`, because a symbol of that list blocks a year in any case, and `In 2010 SEC rules changed` writes a name. `L` reads only after a decimal, because `1200 L St` writes a street. `ft` before a capital stays as written, as the [limits](#limits) say.

A unit or a currency between a determiner and a noun is singular when the next word can be part of a noun phrase, unless a determiner other than `a` or `an` stands before the number and the word ends in `-ed` or `-ing`. A price in pounds and pence keeps the plural, for which no source gives a singular: Wikipedia, "Compound modifier": "When a numeral and a noun are used in a compound modifier that precedes a noun, the noun in the modifier takes the singular form". A height in feet and inches reads "six foot two": Wiktionary, "foot": "in some contexts, foot itself may be used ("he is six foot two")".

### Dates, times and labels

The abbreviations of the months and the days are those of CLDR 49 en and en-GB, with `Tues`, `Weds`, `Thur` and `Thurs` from Wiktionary. A colon time reads after `it's` or `it is`, with a zero before the hour, and in a range of two times. After "for", a colon time reads only with a zero before the hour and a word such as `set` or `scheduled` right before "for", as the [limits](#limits) show. A ratio and a verse, `16:9` and `3:16`, write none of these.

A number of three or four digits after a noun of `label_nouns` names a room, a flight or a road. Wikipedia, "English numerals", gives the American reading in pairs, "One-oh-one", "One-ten" and "Three-ninety-four", and the British reading of a bus by its digits, "One-one-oh". It gives the British column for a bus only, so `en-GB` reads a number of three digits after "bus" and "route" by its digits, and `Room 101` as a cardinal. Four digits after these two nouns read in pairs in both varieties. The same page reads a score as its two numbers, "two-two", and 1–0 as "one-nil" in British English and "one-nothing" in American English.

### Ratios and clock durations

`Ratio` reads the shape of a screen with "by" (Wikipedia, "Aspect ratio (image)": 4:3 is "generally named Four-by-Three") and any other ratio with "to" (Wikipedia, "Ratio": "the ratio of A to B"). `ColonDuration` reads `1:23:45` as hours, minutes and seconds after a word of `span_words`, near a word of `duration_words` or `record_words`, and in `his time was 1:23:45`. A clock time with seconds says the day period before them: `At 14:05:30` is "At two oh five PM and thirty seconds".

### Streets, saints and winds

`Street` reads the types of street of `street_types`, a part of Appendix C1 of USPS Publication 28, after the name of a street, and `St.` as "Saint" before a capitalised name (Wiktionary, "St."). A type that is another word too, such as `Dr.`, needs a word of `street_leads` or a house number before the name. `Ct` needs a house number or "on", "down", "along" or "off", because `from Stamford Ct` names Connecticut. The full stop of a type ends the sentence only before a word of `sentence_openers`. `WindPoint` reads the sixteen points of the compass (Wikipedia, "Points of the compass") beside a word of `wind_words` or after a word of `heading_words`.

### Currencies

Currency names and currency symbols come from CLDR 49 (`cldr-numbers-full`, `currencies.json` of en-GB, en-001 and en), and a symbol with a currency sign reads with no list: `R$ 500` reads as "five hundred Brazilian reals" and `₹50` "fifty Indian rupees". `currency_symbols` names the ISO 4217 codes that read, as in `CHF 20` and `20 EUR`. The `currencies` table replaces a CLDR name that carries the country. CLDR names USD "US dollar", GBP "British pound" and JPY "Japanese yen", and the CLDR 49 en annotations name the signs `$` "dollar", `£` "pound" and `¥` "yen", so these currencies read "dollar", "pound" and "yen". The table also assigns a shared sign. CLDR 49 en gives USD the symbol `$` and JPY the symbol `¥`, but en-001, the parent of en-GB, writes `US$` and `JP¥`, and en-GB shares the narrow `$` and `¥` between currencies. The en symbol and the en annotation name keep `$` for the dollar and `¥` for the yen in en-GB. en-US reads `US$`, the symbol of USD in CLDR en-001 and root, as the dollar too.

### Abbreviations and the decimal comma

`Prof.` reads as "Professor" also where no name follows it, as in `The Prof. arrived.`: Wiktionary, "Prof.", gives an English noun, with the plural `Profs.`, that abbreviates Professor (after the Collins English Dictionary). A decimal comma before or after `€`, as in `23,88 €`, reads in both varieties, because CLDR 49 writes the euro with that comma in de, es, fr and it, and an en group has three digits.

### Addresses

Under the say-as `address`, a street suffix reads as its primary name, a direction as its word, and a secondary unit as its word, all from USPS Publication 28 (July 2006): Appendix C1 "Street Suffix Abbreviations", Appendix B "Geographic Directional" and Appendix C2 "Secondary Unit Designators". The Publication has no rule for "St" as a saint, so `St` reads as "Saint" before a capitalised word of the street name and "Street" at its end. A form in capitals that Appendix B lists as a state code stays as written after a comma or before a ZIP code.

### Characters

A character that no other form claims reads by its CLDR 49 annotation name (`cldr-annotations-full` and `cldr-annotations-derived-full`): `©` reads as "copyright", `→` "right-pointing arrow" and `¶` "paragraph mark".

### E-mail and web addresses

An e-mail or web address reads the name of each symbol. Wiktionary gives each name: "@" is "at" ("@", sense 2: the separator in an e-mail address, "at" the domain name), "." is "dot" ("dot", usage note: "In email addresses and URLs, it is conventionally read aloud as 'dot'"), "-" is "dash" ("dash", sense 1.1: "A hyphen or minus sign"), and "_", "/", ":", "~", "#", "?", "=", "&" and "+" are "underscore", "slash", "colon", "tilde", "hash", "question mark", "equals", "ampersand" and "plus" (the entries of the same names, and "hash", sense 3: "The # symbol"). The Wiktionary example "en.wiktionary.org", read aloud "E-N-dot-wiktionary-dot-org", spells the two-letter label and reads the longer labels as words. A letter reads by the name that Wikipedia, "English alphabet", Letter names, gives from the Oxford English Dictionary, with "zed" in British and "zee" in American English. C reads "see", another spelling of its name, because misaki, an English phonemizer, has no "cee" in its American lexicon (Wiktionary, "see", Etymology 3, Noun: "Alternative form of cee; the name of the Latin script letter C/c."). A keeps "a". English phonemizers read "a" inside a phrase as the article, but espeak-ng and misaki read it as the letter name before a full stop, as in "u ess a.". The other spelling "ay" reads as /aɪ/, the name of I, in espeak-ng.

### Runs of capital letters

A run of capital letters reads by the `LETTERS` form (`design.md#design-4-6`) when the caller turns the form on. A run that splits into English syllables stays as written, and any other run reads letter by letter. The syllable sets are the spellings of the clusters in Wikipedia, "English phonology", Phonotactics, a secondary source: it gives English "clusters of up to three consonants in the syllable onset and up to four consonants in the syllable coda" (citing Hansen 2004, p. 91), and its onset and coda tables carry a "Citation needed" mark. An onset is one of "All single-consonant phonemes except /ŋ/", or a cluster of the onset table, spelled as in its example words: play, blood, clean, glove, prize, bring, tree, dream, crowd, green, twin, dwarf, quick, floor, sleep, friend, three, shrimp, what, swoon, thwart, speak, stop, skill, smile, snow, sphere, split, sclera, spring, street, scream and square. The /sk/ of "sclera" and "scream" is spelled sc, so sc is an onset too. The letter x spells /ks/, which is no onset ("xylophone" begins with /z/), so x is no onset. A coda is one of "The single consonant phonemes except /h/, /w/, /j/", or a cluster of the coda table, spelled as in help, bulb, belt, hold, milk, belch, harp, orb, fort, beard, mark, morgue, arch, golf, solve, wealth, else, Welsh, dwarf, carve, north, Mars, marsh, film, kiln, arm, born, snarl, jump, tent, end, lunch, pink, sing, triumph, month, bronze, left, crisp, lost, ask, opt, act, fifth, depth, lapse, klutz, width, box, next and horst. The section above the coda table says: "Most (in theory, all) of the following except those that end with the sibilants /s/, /z/, /ʃ/, /ʒ/, /tʃ/ or /dʒ/ can be extended with /s/ or /z/ representing the morpheme -s/-z." So each coda that does not end in s, z, x, sh or ch also takes an s, as in the ds of AIDS, the rts of SPORTS and the nts of EVENTS. The tables give r and its clusters "in rhotic varieties" only, but en-GB writes the r that it does not say, so r stays a coda letter. ch, sh, th and ng spell one consonant each (Wikipedia, "English orthography": "chin", "shin", "thing", "strength"). The vowels are a, e, i, o and u, and the spellings with w and y in the table "Combinations of vowel letters" of Wikipedia, "English orthography", which "includes ⟨h, w, y⟩ when they represent vowel sounds": y as in myth and sky, aw as in flaw, ew as in dew, and ow as in owl. The rule reads CIA, IRS, USA, IBS and IDS as words, and Wiktionary spells them letter by letter: CIA /ˌsiːˌaɪˈeɪ/, IRS /ˈaɪ.ɑɹ.ɛs/, USA /juː ɛs ˈeɪ/, IBS /aɪ.biːˈɛs/ and IDS /aɪ diː ɛs/. So `letter_runs` holds them.

### Roman numerals

A Roman numeral reads only where a rule below gives its reading, and every other numeral stays as written: a capitalised word alone does not tell a title of a work, a product or a council from a name, so `Apollo XIII`, `Vatican II`, `Rocky II` and `Start IV fluids` keep the numeral. On every path but a noun of `roman_nouns`, the value is at most 30.

### Regnal numbers

A regnal number reads "the" and the ordinal: `Henry VIII` reads as "Henry the Eighth". Wikipedia, "Roman numerals", Modern use: "Names of monarchs and popes, e.g. Elizabeth II of the United Kingdom, Pope Leo XIV. These are referred to as regnal numbers and are usually read as ordinals; e.g. II is pronounced "the second"." The BBC News style guide, "royalty", writes the numeral: "We use Roman numerals with names (eg: Henry VIII, Charles III)". A regnal number follows a regnal title and a name, as in `King Charles III`, or a name of `regnal_names`. Only spaces part the title, the name and the numeral, or one mark of `apposition_marks` parts the title from a name of `regnal_names`, as an apposition does in `the Holy Roman Emperor, Henry V`, `our king [Charles I]` and `Kaiser (Emperor) Wilhelm I`. The marks are the comma, the parentheses, the square brackets, the straight and curly quotes, and the guillemets `«` and `»`, which Wikipedia, "Guillemet", calls "Double chevrons used as quotation marks". A single quote, `'` or `’`, parts them only when it opens a quote, with a space before it and the name after it, as in `the emperor 'Pedro I'`. Wikipedia, "Quotation mark": "The closing or right single quotation mark is identical in form to the apostrophe", and Wikipedia, "English possessive", says that a singular noun ending in -s is "also spelled by adding only an apostrophe". So in `the princess' Charles I danced with` the apostrophe parts nothing, and the pronoun stays. The pronoun stays in `the title of king, Which I conceive` and `a queen / Best I've` too, and a colon, a slash, a dash, two marks or a mark before a name outside `regnal_names` leave the numeral as written. `Coretta Scott King, Malcolm X` reads as "Malcolm the Tenth", because the surname King is also a title and Malcolm is the name of four kings of Scotland. The regnal titles are those that Wikipedia, "Regnal number", names: "kings, queens regnant, popes, and rarely princes and princesses", with Saint, Emperor, Empress, Tsar and Tsarina. `regnal_names` holds the names that carry a regnal number in the Wikipedia lists of English monarchs, Scottish monarchs, French monarchs, Frankish kings, Spanish monarchs, popes, Holy Roman emperors, Russian emperors and Byzantine emperors, in their English form, such as Adrian, the name of six popes (Wikipedia, "List of popes": "Adrian I" to "Adrian VI"), so `Adrian IV` reads as "Adrian the Fourth". It also holds the Spanish forms of the Spanish list, such as Isabel ("Isabel II, la de los Tristes Destinos"), the German forms of the German and Austrian emperors (Wilhelm, Franz and Karl), Konrad, the German form of four German kings (German Wikipedia, "Liste der römisch-deutschen Herrscher": "Konrad I" to "Konrad IV"), and Valentinian, the name of two Roman emperors of the West (Wikipedia, "Valentinian II" and "Valentinian III"). It holds the names as they stand in the Wikipedia lists of Polish (Jan, Władysław, Stanisław), Hungarian (Béla, also written Bela, and Ladislaus), Bosnian (Tvrtko), Portuguese (João, Maria, Pedro), Swedish (Gustav, Carl), Danish (Christian), Armenian (Tiridates, Tigranes), Mercian (Ceolwulf), Spartan (Cleomenes), Sri Lankan (Parakramabahu) and Jordanian (Abdullah) monarchs, of the pharaohs (Amenhotep) and of the rulers of Bavaria (Welf), and in the Wikipedia articles on the monarchs of Jerusalem (Baldwin) and Cambodia (Jayavarman), the Kabakas of Buganda (Mutesa), the Grand Princes of Kiev (Vladimir), the tlatoque (Moctezuma), the Duchy of Masovia (Siemowit), Lazica (Tzath), Huahine (Tehaapapa), the Chalukya and Pallava dynasties (Kirtivarman, Vikramaditya, Narasimhavarman), the Achaemenid Empire (Darius, Artaxerxes) and the Indo-Greek Kingdom (Menander).

### Generational suffixes

A generational suffix from II to IV reads the ordinal too: `Hank Williams III` reads as "Hank Williams the Third". Wikipedia, "Name suffix": "he can use the II suffix, which is pronounced "the second"". The suffix follows exactly two words, a given name of `text2spoken/data/en/given_names.json` and a surname of `text2spoken/data/en/surnames.json`, and no capitalised word comes before them in the clause, so `Mary Jane Smith III` and `Grace Hopper Building II` stay as written. The given-name file holds 6,515 names: the union of the 1,000 names of each sex with the most births in each year from 1900 to 2020, in the baby-name data of the US Social Security Administration. The surname file holds the 1,000 most frequent surnames of the 2010 US census, in capitals. Both are public-domain records, and `scripts/extract_names.py` writes the two files. Many given names are also words, such as Star, Golden and Major, so a title of a work can start with one. The surname check keeps the numeral of such a title: `Star Trek II`, `Golden Axe III` and `Peter Pan II` stay as written. A title of a work, a company, a product or a place can also be built from a given name and a surname of the two lists, and such a name reads as a person: `Harry Potter IV`, `Morgan Stanley III` and `Forest Hill III` read "the Fourth" and "the Third". The text alone does not tell this class from a person.

### Numerals after a series noun

After a noun of `roman_nouns`, which names a series, a numeral reads as a cardinal: `World War II` reads as "World War Two", `Super Bowl LVII` "Super Bowl Fifty-Seven" and `chapter IV` "chapter four". The BBC News style guide, "World War": "write out World War One and World War Two". Wikipedia, "Roman numerals", Modern use, lists "Book volume and chapter numbers, as well as the several acts within a play", "The Super Bowl, the annual championship game of the National Football League (e.g. Super Bowl XLII; Super Bowl 50 was a one-time exception", and says that "grade IX" is "sometimes seen for grade 9". Wikipedia, "Star Wars (film)", gives the subtitle "Episode IV – A New Hope" and the draft title "Adventures of the Starkiller, Episode One: The Star Wars", and the citations of Wikipedia, "Roman numerals", number the parts of a book of Caesar as "Book II, Section 4". So `roman_nouns` holds chapter, volume, book, act, grade, episode and section, the names "World War" and "Super Bowl", and, by a ruling of the maintainer, part, phase, class, level, stage, type and war. The cardinal takes a capital on each word after a capitalised noun, as the BBC writes "World War Two".

### Numerals of one letter

A numeral of one letter reads only after a regnal title and a name, as in `King Henry V`, and after a noun of two words, as in `World War I`. So `the book I read` keeps its pronoun, and `Malcolm X` stays as written: Malcolm is also the name of four kings of Scotland. The word before the numeral reads it only when spaces alone part them. A word of `function_words` in any case, such as the `The` that starts a sentence, reads no numeral.

### Numerals that are also words

`roman_words` holds the numerals that are also an initialism or a word, from the same measurement as `pt.py` (FLORES+ devtest and "meio milhão de frases", judged in `knowledge/wiki/audits/text2spoken-langs/letters-limits/evidence/roman-runs.tsv`) and from Wiktionary, which gives each one an English sense: CC ("init of carbon copy"), CD ("initialism of compact disc"), CDI ("capacitor discharge ignition"), CDL ("commercial driver's licence"), CI ("cochlear implant"), CL ("light cruiser"), CM ("chief minister"), CML ("capital market line"), CV ("curriculum vitae"), DC ("District of Columbia"), DIV ("div": "A section"), DL ("download"), MC ("master of ceremonies"), MCI ("mild cognitive impairment"), MD ("Maryland"), MDC ("Metropolitan Detention Center"), MI ("Michigan"), MIX ("mix": "To stir together"), ML (Wikipedia, "Mercedes-Benz M-Class": "ML" badging, "e.g. ML 320"), MM ("Master of Music"), MV ("motor vehicle"), MX ("mail exchanger") and XL ("extra large"). After a noun of `roman_nouns`, a numeral of `roman_words` reads only after a noun of `roman_letter_nouns`, and only when no word in lowercase follows it, because the word that follows a size or an initialism names the thing it qualifies: `Chapter XL.` and `Super Bowl XL Champions` read the numeral, and `chapter XL now`, `Grade XL size`, `type MX record` and `class MV Tacoma` stay as written. `roman_letter_nouns` holds the nouns of `roman_nouns` whose members take numbers and never letters, as in `pt.py`: chapter, volume, book, act and episode, the parts of a work that Wikipedia, "Roman numerals", and Wikipedia, "Star Wars (film)", number, and war, "World War" and "Super Bowl". The other nouns label their members with letters too, so after them a numeral of `roman_words` is a label as often as a number, and it stays as written, as in `He drove a Class CL.` and `See Section DIV.`. A count over the 1.8 million lines of wikitext-103 found a capital letter alone (B, E, F, G or H) as a label after class (76 times), type (39), part (12), phase (9), grade (6), section (5) and stage (3), as in `Class B`, `Type B service areas` and `Section B`, and the ruling for `nível` in `pt.py` gives levels. It found volume once (`Volume F` of the International Tables for Crystallography), and chapter, book, act and episode never (the count is in `knowledge/wiki/audits/text2spoken-langs/letters-limits/followup-r3/letter-labels.txt`). Any other numeral after a noun of `roman_nouns` reads with no cap, as `Super Bowl LVII`.

### Clauses in capitals

In a clause in capitals, a two-letter run of `letter_words` reads as a word, so `DO NOT ENTER` keeps `DO`, and `IF IT IS` keeps each word. A clause in capitals is the text between two marks of a clause, a full stop, a comma, a semicolon, a colon, a bracket, a quote or the edge of the text, where every word with a letter is in capitals, and that holds two words or more. A word is a run that reads as a word, so a code that reads letter by letter, such as `AGR` in `AO 1334 AGR`, does not count. English has no word lexicon in the stack of this library, so `letter_words` is its only word check. Wiktionary gives each word a part of speech of its English section: "do", "is", "be", "go" and "am" are verbs, "no" and "my" determiners, "to", "in", "on", "at", "of", "up" and "by" prepositions, "it", "we", "me" and "he" pronouns, "so", "or", "as" and "if" conjunctions, and "an" an article. "us" is a pronoun too, and it stays out of the set, because `US` names the United States in a text in capitals as often as the pronoun. The capitals alone "I", a pronoun, and "A", an article, are words of `letter_words` too, so `I DO` and `I AM ON IT` keep each word. Outside a text in capitals, a run of two letters reads letter by letter, so `TV` and `PC` are spelled. A Roman numeral right after a word of `letter_words` does not read, because a numeral follows a name or a noun, so `IF XIV` keeps `XIV` as a run.

### Digits in a run

The digits of a run read as a cardinal when the letters read as a word, as in `COVID19` ("COVID nineteen"), or when they are one to three digits with no leading zero, as in `B52` ("bee fifty-two") and `M25` ("em twenty-five"). No usage source gives the reading of a road name such as `M25`, so this reading is a ruling of the maintainer.

### Units joined to digits

Digits joined to a CLDR unit symbol of two capital letters or more read as a measure, as in `10GB` ("ten gigabytes"), because a run of capitals that touches digits is no word of running text. `unjoined_symbols` holds `CD`, the CLDR en symbol of the carat, because a `2CD` set holds two compact discs (Wiktionary, "CD": "initialism of compact disc"). It holds `ML`, the CLDR symbol of the megalitre, because CLDR also names `mL` the millilitre, so `ML` in capitals may be either unit, and `2ML` stays as written.

---
[← Greek](el.md) · [Home](../index.md) · [Basque →](eu.md)
