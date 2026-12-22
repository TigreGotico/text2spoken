# Greek

<!-- agent-hint
covers: what the Greek file reads, its varieties, options, sources and limits.
source: text2spoken/lang/el.py, tests/data/el.tsv
generated: no
verify: `python scripts/check_doc_page.py docs/languages/el.md`
see: en.md, ../how-it-reads.md
-->

The file `text2spoken/lang/el.py` reads Greek. It needs no extra, because its number words come from the CLDR spell-out rules.

## What it reads

The file reads cardinals, with a minus, percentages, common fractions, numeric dates and lexicon entries. A number takes the gender and the case of the noun that it counts: 1, 3, 4, 13, 14, the hundreds from 200 and 1000 change. With no noun, or before a word that the file does not know, a number takes the neuter, the form of counting. The genders come from a list of Greek nouns and adjectives, with their inflected forms, taken from the English Wiktionary.

| Written | Tag | Spoken |
| --- | --- | --- |
| `Έχω 3 βιβλία.` | `el-GR` | Έχω τρία βιβλία. |
| `Έχω 3 γάτες.` | `el-GR` | Έχω τρεις γάτες. |
| `Υπάρχει 1 σκύλος εδώ.` | `el-GR` | Υπάρχει ένας σκύλος εδώ. |
| `Έχω 1 σκύλο.` | `el-GR` | Έχω έναν σκύλο. |
| `Υπάρχουν 1234 γυναίκες εδώ.` | `el-GR` | Υπάρχουν χίλιες διακόσιες τριάντα τέσσερις γυναίκες εδώ. |
| `Η βιβλιοθήκη έχει 1.234 βιβλία.` | `el-GR` | Η βιβλιοθήκη έχει χίλια διακόσια τριάντα τέσσερα βιβλία. |
| `Υπάρχουν 200 μεγάλες γάτες εδώ.` | `el-GR` | Υπάρχουν διακόσιες μεγάλες γάτες εδώ. |
| `Η τιμή των 3 βιβλίων είναι υψηλή.` | `el-GR` | Η τιμή των τριών βιβλίων είναι υψηλή. |
| `Θα σου τηλεφωνήσω στις 3 περίπου.` | `el-GR` | Θα σου τηλεφωνήσω στις τρεις περίπου. |
| `Ήρθαν 3 και 4 γυναίκες.` | `el-GR` | Ήρθαν τρεις και τέσσερις γυναίκες. |
| `Διαπιστώθηκαν 267 ακόμη θάνατοι.` | `el-GR` | Διαπιστώθηκαν διακόσιοι εξήντα επτά ακόμη θάνατοι. |
| `ΕΧΩ 3 ΓΥΝΑΙΚΕΣ` | `el-GR` | ΕΧΩ τρεις ΓΥΝΑΙΚΕΣ |
| `Είναι 3 και 5 λεπτά.` | `el-GR` | Είναι τρεις και πέντε λεπτά. |
| `Την Παρασκευή 24 και το Σάββατο 25.` | `el-GR` | Την Παρασκευή είκοσι τέσσερις και το Σάββατο είκοσι πέντε. |
| `Η τάξη 3 Γυμνασίου.` | `el-GR` | Η τάξη τρία Γυμνασίου. |
| `Γεννήθηκε στην Αθήνα το 1956.` | `el-GR` | Γεννήθηκε στην Αθήνα το χίλια εννιακόσια πενήντα έξι. |
| `Η 1 Μαΐου είναι αργία.` | `el-GR` | Η πρώτη Μαΐου είναι αργία. |
| `Μέτρησα ως το 4.` | `el-GR` | Μέτρησα ως το τέσσερα. |
| `Η θερμοκρασία ήταν -5 σήμερα.` | `el-GR` | Η θερμοκρασία ήταν μείον πέντε σήμερα. |
| `Αυξήθηκε κατά 20%.` | `el-GR` | Αυξήθηκε κατά είκοσι τοις εκατό. |
| `Αύξηση 2,5%.` | `el-GR` | Αύξηση δύο κόμμα πέντε τοις εκατό. |
| `Περίμενα 1/2 ώρα.` | `el-GR` | Περίμενα μισή ώρα. |
| `Έφαγε τα 3/4 της πίτας.` | `el-GR` | Έφαγε τα τρία τέταρτα της πίτας. |
| `Το 1/60 του συνόλου.` | `el-GR` | Το ένα εξηκοστό του συνόλου. |
| `Πέρασαν 2 1/2 ώρες.` | `el-GR` | Πέρασαν δυόμισι ώρες. |
| `Πήρε 3 1/2 κιλά.` | `el-GR` | Πήρε τριάμισι κιλά. |
| `Πέρασαν 1 1/2 ώρα.` | `el-GR` | Πέρασαν μιάμιση ώρα. |
| `Απόσταση 13 1/2 χιλιομέτρων.` | `el-GR` | Απόσταση δεκατρεισήμισι χιλιομέτρων. |
| `Η συνάντηση είναι στις 12/03/2024.` | `el-GR` | Η συνάντηση είναι στις δώδεκα Μαρτίου δύο χιλιάδες είκοσι τέσσερα. |

The file finds the noun in the words after the number. It skips up to two adjectives, the forms of the pronoun άλλος, the adverb ακόμη or ακόμα, and a second number after `ή`, `και`, `έως`, `ως`, `μέχρι` or `με`, as in `3 ή 4 γυναίκες` and `3 ως 1.000 άντρες`. A word that is a noun and an adjective, as νέα, counts as the adjective when the next word agrees with it. A word in capitals, or a word typed with no accent, finds its accented form. A number before `η ώρα`, `και μισή` or `και 5 λεπτά` is an hour, and takes the feminine of ώρα. A number after a weekday name, with no noun after it, is a day of the month, and takes the feminine of ημέρα. An article right before the number, as `τα`, `τις` or `στους`, gives the gender when no noun follows, and it decides when it and the noun disagree. A form that is only accusative or only genitive gives its case, as `σκύλους` and `βιβλίων`. A number above 1 takes the genitive only from a genitive plural, which ends in -ων. A genitive singular after it, as in `η τάξη 3 Γυμνασίου`, names a class and not a counted noun, so the number takes the neuter. A day before a month name takes the feminine of ημέρα, and day 1 reads πρώτη.

A percentage reads its number in the neuter, the gender that CLDR gives "τοις εκατό". A decimal before a percent sign reads the integer, "κόμμα" and each written digit, as the CLDR 49 RBNF rule `x.x: << κόμμα >>` reads it. The example table shows `2,5%`. A half agrees with the noun after it, as μισό κιλό and μισή ώρα. Any other fraction reads its numerator in the neuter and the name of its denominator, a neuter noun: "ένα τρίτο", "τρία τέταρτα". The names are the one-word fraction names of the English Wiktionary appendix "Greek numerals", for the denominators 2 to 12, 20, 60, 70, 80 and 100. A fraction with a denominator up to 12 may also be a day and a month, and one with 60, 70 or 80 the number of a law with its year, as in `Νόμος 14/60`. So these read only after a neuter article, as in `τα 3/4`, before a genitive, as in `1/4 της ώρας`, or, for a half, before a noun. A whole number up to 20 and a half read as one word, as the entry "-μισι" of the Λεξικό της κοινής νεοελληνικής builds it: -μισι after a vowel and -ήμισι after a consonant, as in δυόμισι, εξίμισι, δωδεκάμισι and δεκατρεισήμισι. The neuter of 3, 4, 13 and 14 takes -μισι, as in τριάμισι κιλά, and one and a half reads ενάμισι, μιάμιση or ενάμισης. A numeric date reads day, month and year, with the month name of CLDR in the genitive and no weekday. When both of the first two fields are 12 or below, the day comes first, as in the CLDR date formats of `el`.

## Varieties

| Tag | Decimal mark | Group mark |
| --- | --- | --- |
| `el-GR` (the default variety) | Comma | Full stop |

The marks come from CLDR. `el` serves every Greek tag.

## Options

| Option | Values | Default (`el-GR`) |
| --- | --- | --- |
| `date_order` | changes nothing | - |
| `clock` | changes nothing | - |
| `minute_style` | changes nothing | - |
| `decimal_mark` | changes nothing | - |
| `scale` | changes nothing | - |
| `default_gender` | `feminine`, `masculine`, `neuter` | `neuter` |
| `phone_regions` | changes nothing | - |
| `register` | changes nothing | - |

`default_gender` sets the gender of a number with no noun, or with a noun that the file does not know:

| Written | Tag | Spoken | Spoken (`default_gender=FrozenMap({"el": GrammaticalGender.FEMININE})`) |
| --- | --- | --- | --- |
| `Μου έστειλε 3 emails.` | `el-GR` | Μου έστειλε τρία emails. | Μου έστειλε τρεις emails. |

## Rules and sources

The rules of this section and the sources that support them are those that `text2spoken/lang/el.py` follows.

### Cardinals and gender

Cardinals come from the CLDR RBNF rule sets of `el` (`design.md#design-5-4`): `spellout-cardinal-masculine`, `spellout-cardinal-feminine` and `spellout-cardinal-neuter`. A number takes the gender of the noun that it counts. The words that change are 1 (ένας, μία, ένα), 3 (τρεις, τρία), 4 (τέσσερις, τέσσερα), 13 and 14, the hundreds from 200 (διακόσιοι, διακόσιες, διακόσια) and 1000 (χίλιοι, χίλιες, χίλια). From 2000 up the thousands are the feminine noun χιλιάδες, and the number before it takes the feminine in every gender, as the rule `2000: ←%spellout-cardinal-feminine← χιλιάδες` says: `3000` reads as "τρεις χιλιάδες". Wikipedia, "Modern Greek grammar", Numerals: "The numerals one, three and four are declined irregularly. Other numerals such as διακόσιοι [...] and χίλιοι [...] are declined regularly like adjectives."

A number with no noun reads the neuter. The `el` rule set `spellout-numbering` is `0: =%spellout-cardinal-neuter=;`, and UTS #35, Part 3, "Rule-Based Number Formatting", defines that rule set as "the default used when there is no context for the number. Usually this is used for counting without reference to a noun". The English Wiktionary, "δεκατρείς", Usage notes: "When counting, use the "numeral noun", neuter δεκατρία", and "δεκατέσσερις" says the same of δεκατέσσερα. A number before a word that the lists below do not hold reads the same neuter, and `default_gender` changes it.

### Gender of the noun

The gender of a noun comes from `data/wiktionary/el_nouns.json`, which `scripts/extract_el_nouns.py` makes from the categories "Greek masculine nouns", "Greek feminine nouns" and "Greek neuter nouns" of the English Wiktionary, with the inflected forms of each noun, singular and plural, by case. So `3 βιβλία` reads as "τρία βιβλία", `3 γυναίκες` "τρεις γυναίκες" and `200 σκύλοι` "διακόσιοι σκύλοι". The noun may come after adjectives: Wikipedia, "Modern Greek grammar": "Within the noun phrase, adjectives commonly precede the noun", with "the usual order ένα νέο βιβλίο". The same page says "Adjectives agree with nouns in gender, case and number", so an adjective form of the category "Greek adjectives" gives the gender too, when no noun of the list follows it: `3 μεγάλα κουτάκια` reads as "τρία". Between two numbers a word of `number_links` stands, and both numbers count the noun after the second: `3 ή 4 γυναίκες` reads as "τρεις ή τέσσερις γυναίκες".

### Articles

The article before a number agrees with the same noun (Wikipedia, "Modern Greek grammar", Articles: "The article agrees with the noun it modifies"), and `articles` gives its genders from the table of definite articles on that page. The forms with σε are contractions, as the English Wiktionary, "στις", says: "contraction of σε τις". The article decides when no noun follows, as in `στις 5` and `το 1956`. When the article and the noun disagree, the article decides, because the noun lists also hold forms of other words. A phrase that leaves more than one gender open reads the default gender when that gender is one of them, and else the masculine: `οι 200` reads as "διακόσιοι", and so does `200 γιατροί`, a noun of both genders that the English Wiktionary heads `{{el-noun|m|g2=f}}`, masculine first.

### Case of the noun

The case of the noun form changes the number, by the rules of CLDR 49 (`release-49/common/rbnf/el.xml`): `spellout-cardinal-masculine-accusative` gives "έναν", the hundreds in "-κόσιους" and "χίλιους", and the genitive rule sets give "ενός", "μιας", "τριών", "τεσσάρων", the hundreds in "-κοσίων", "χιλίων", "χιλιάδων" and "εκατομμυρίων". The feminine and the neuter accusative are the nominative ("0: =%spellout-cardinal-feminine=;"). `case_words` holds these words. A noun form that is only accusative or only genitive gives its case, as `σκύλους` and `βιβλίων`. A form that is also nominative reads the nominative. An article gives no case alone, because a year after a genitive article keeps its nominative, as in `του 1998`.

A number above 1 counts a plural noun, and only a genitive plural gives it the genitive. Every genitive plural ends in -ων, and no genitive singular does, in the noun tables Ο1 to Ο53 of the Λεξικό της κοινής νεοελληνικής (Triantafyllidis Foundation, on the Portal for the Greek Language, "Ουσιαστικά"), as Ο25 "ώρα ώρας [...] ώρες ωρών" and Ο38 "βουνό βουνού [...] βουνά βουνών". So a genitive form with no -ων after such a number names no counted noun, and the number reads with no noun: `η τάξη 3 Γυμνασίου` reads as "τρία". The same dictionary, "τρεις", gives the plural genitive: "Ένα παιδί τριών χρόνων".

### Numbers that join and words between

Two numbers that και joins count the same noun, as with ή: the numbers are adjectives, "τρεις -εις -ία [...] αριθμτ. επίθ. απόλ." (Λεξικό της κοινής νεοελληνικής, "τρεις"). The walk to the noun skips the adverb ακόμη or ακόμα, which may stand before the noun: "Θα χρειαστώ λίγα ~ τετράδια" ("ακόμη", 2, ποσοτικό). It reads the pronoun άλλος as an adjective: "άλλος -η -ο [...] αντων. αόρ. (βλ. Ε3) [...] με λειτουργία επιθέτου ή ουσιαστικού" ("άλλος"), and `pronoun_adjectives` holds its forms by the table Ε3 of the dictionary, whose masculine row is "άσπρος άσπρου άσπρο άσπρε άσπροι άσπρων άσπρους άσπροι". A noun form that is also an adjective, as νέα, the news, and νέα, new, is an adjective when the word after it agrees with it: `1 νέα μεγάλη τσάντα` reads as "μία".

### Hours and weekdays

A number is an hour of the clock, and counts the feminine ώρα, before the words of `hour_phrases`, where # stands for a number: "Να έρθει στις ~ (η ώρα). Είναι ~ (η ώρα.)" ("τρεις"), "Η ώρα είναι μία / δύο / τρεις και μισή" ("μισός") and "Η ώρα είναι δώδεκα και τρία λεπτά" ("λεπτό" 2). So `Είναι 3 και 5 λεπτά` reads as "τρεις". A number after a weekday name, with no noun after it, is the day of the month, as in the CLDR 49 date formats of `el` `full` "EEEE d MMMM y" and `MEd` "E d/M". It counts the feminine ημέρα, as before a month name: "Στις ~ του μηνός, την τρίτη ημέρα του μήνα" ("τρεις"). `weekdays` holds the CLDR 49 format wide day names.

### Capitals

Text in capitals writes no accent: Wikipedia, "Greek diacritics", Position in letters: "In uppercase (all-caps), accents and breathings are eliminated". So each form of more than one vowel group of the noun and adjective lists is also found with no accent, as `ΓΥΝΑΙΚΕΣ` and `μερες` find γυναίκες and μέρες. A word of one vowel group, as `οι`, finds only its own form, so that an article stays an article.

### Days before a month name

A day before a month name counts the feminine ημέρα, the day of the month, and day 1 is its ordinal: Βικιλεξικό, "Πρωτομαγιά": "η πρώτη ημέρα του Μαΐου". `month_names` holds the genitive month names of CLDR 49, `el`, format wide and abbreviated. So `4 Ιουνίου` reads as "τέσσερις Ιουνίου" and `1 Μαΐου` "πρώτη Μαΐου".

### Corrections of the RBNF data

The RBNF data of unicode-rbnf writes "χίλιάδες" with two accents, "εννενήντα" with two ν and 13 as "δεκατρεις" with no accent. The core table `data/rbnf_corrections.json` gives the right words and their sources, and `RbnfSpeller` reads it (`design.md#design-5-4`).

### Minus

A minus reads "μείον", the word of the RBNF rule `-x: μείον >>;`. As in the other files, the hyphen of `5-10` and `A-5` is no minus. Money, measures and an ordinal with a full stop stay as written, as for a language with no file (`design.md#design-6-1`), and so does an amount with a minus, as `-50 €` and `€ -50`.

### Percentages

A percentage reads its number and "τοις εκατό", the unit pattern of `concentr-percent` in the CLDR units of `el`, which gives the unit the neuter gender: `20%` reads as "είκοσι τοις εκατό" and `-5%` "μείον πέντε τοις εκατό". A decimal before it reads by the rule `x.x: << κόμμα >>` of `spellout-cardinal-neuter` (CLDR 49, common/rbnf/el.xml): the integer, κόμμα and each written digit, as RBNF reads 2.25 "δύο κόμμα δύο πέντε". So `2,5%` reads as "δύο κόμμα πέντε τοις εκατό". A per mille sign and two percentages that a dash joins stay as written.

### Fractions

A fraction reads when its denominator has a one-word name in the English Wiktionary appendix "Greek numerals", Fraction column: 2 to 12, 20, 60, 70, 80 and 100. The Λεξικό της κοινής νεοελληνικής gives the names of 60, 70 and 80 as nouns: "το εξηκοστό, το ένα από τα εξήντα ίσα μέρη ενός συνόλου" ("εξηκοστός"), "το εβδομηκοστό, το ένα από τα εβδομήντα ίσα μέρη ενός συνόλου: Μου ανήκουν τα τριάντα εβδομηκοστά του οικοπέδου" ("εβδομηκοστός") and "το ογδοηκοστό, το ένα από τα ογδόντα ίσα μέρη ενός συνόλου" ("ογδοηκοστός"). The half is the adjective μισός, which agrees with its noun (English Wiktionary, "μισός": "μισή ώρα", half an hour; "μισό": "μισό κιλό κρασί"). Any other name is a neuter noun, as "τρίτο", plural "τρίτα", and "τέταρτο", plural "τέταρτα" (English Wiktionary), so its numerator reads in the neuter: `1/3` reads as "ένα τρίτο" and `3/4` "τρία τέταρτα". The plural of each name is the neuter plural of its ordinal adjective in -ος. Any other fraction stays as written.

A fraction with a denominator up to 12 may be a day and a month: the CLDR 49 date formats of `el` write `d/M/yy` (short) and `d/M` (`Md`). With no mark of a fraction, such a form stays as written (`design.md#design-10`), as do a score and a count of tries. The marks are a neuter article before it, as the fraction is a neuter noun ("Το μισό αριθμητικά γράφεται ως 1/2 ή 0,5", Λεξικό της κοινής νεοελληνικής, "μισός"); a genitive article or noun after it, the whole that it divides ("Ένα τέταρτο της ώρας", "ώρα" 1); and, for 1/2, a noun after it ("Μισό μέτρο / κιλό. Μισή ώρα.", "μισός"). So `Έφαγε τα 3/4 της πίτας` reads and `στις 3/8` stays as written. The same marks decide for 60, 70 and 80, which follow the number of a law or a decree as a two-digit year, as in `Νόμος 14/60`, and a ratio, as in `40/60`. A denominator with a leading zero, as in `03/09`, has no name, so such a form stays as written too.

### Half numbers

A whole number up to 20 and a half are one word. The Λεξικό της κοινής νεοελληνικής, "-μισι": "-μισι [misi], όταν το α' συνθετικό λήγει σε φωνήεν & -ήμισι [ímisi], όταν το α' συνθετικό λήγει σε σύμφωνο : β' συνθετικό σε σύνθεση με τα απόλυτα αριθμητικά συνήθ. ως το είκοσι· προσδίδει στο οποιουδήποτε γένους ουσιαστικό που προσδιορίζει την έννοια του αριθμητικού αυξημένη κατά μισή μονάδα: οκτώ ~ : Εργασία οκτώ ~ ωρών· δεκατρεισήμισι: Απόσταση δεκατρεισήμισι χιλιομέτρων· τρεισήμισι και τριά ~ , τεσσερισήμισι και τεσσερά ~". Before -μισι, the CLDR cardinal takes the accent on its last syllable, as in τεσσεράμισι (Λεξικό, "τεσσερά ~"; Βικιλεξικό, "τεσσεράμισι"), δωδεκάμισι and οκτώμισι (Βικιλεξικό, "-μισι") and εξίμισι (Βικιλεξικό, "εξίμισι", after Μπαμπινιώτης: "γράφεται εξίμισι (εξί - μισι), όπως τα ενάμισι, δυόμισι, πεντέμισι"). The Λεξικό allows that accent on επτά and εννέα: "επτά- [...] όταν κατά τη σύνθεση ο τόνος ανεβαίνει στο α' συνθετικό" ("επτα-"), and the same for "εννεά-". The English Wiktionary gives τρεισήμισι ("g=m|g2=f|neuter|τριάμισι") and τεσσερισήμισι ("g=m|g2=f|neuter|τεσσεράμισι"), so the neuter of 3, 4, 13 and 14 takes -μισι after τρία and τέσσερα. The genitive of these numbers is one form for each gender, as τριών, and the Λεξικό writes δεκατρεισήμισι with the neuter χιλιομέτρων, so the genitive takes -ήμισι. One and a half declines: "ενάμισης μιάμιση ενάμισι [...] αριθμτ. επίθ. : ένας και μισός: ~ χρόνος. Μιάμιση ώρα. Ενάμισι μέτρο. Σε διάστημα ενάμιση χρόνου / μιάμισης ώρας / ενάμισι έτους" ("ενάμισης"). `halves` holds these words by gender and case. The masculine accusative of ενάμισης and a whole number above 20, where the Λεξικό names no word, stay as written.

### Numeric dates

A numeric date reads day, month and year, as the CLDR long date format of `el`, `d MMMM y`, writes it, with the month name of `months`, CLDR 49 format wide, in the genitive. The day is the feminine ημέρα, as above, and the year reads in the neuter, as a number with no noun. The date adds no weekday. The core resolves the order: a field above 12 is the day, and when both fields are 12 or below the day comes first, as in the CLDR short date format `d/M/yy`. The decimal mark is the comma and the group mark the full stop (CLDR 49 number symbols of `el`), so `1.234` reads as one number. A decimal stays as written.

### Ordinals

The file claims no ordinal in plain text. A say-as ordinal (`design.md#design-17-5`) reads through the ordinal rule sets of `el`, `spellout-ordinal-masculine`, `-feminine` and `-neuter`, in the default gender, the neuter: `3` reads as "τρίτο". 

## Sources

The number words come from the CLDR RBNF rule sets of `el`. The case words come from the accusative and genitive rule sets of CLDR 49. Two words take the spelling of CLDR 49 and of the English Wiktionary, `χιλιάδες` and `ενενήντα`, and `δεκατρείς` takes the spelling of the English Wiktionary. The core table `text2spoken/data/rbnf_corrections.json` holds them with their sources. The gender of a noun comes from `text2spoken/data/wiktionary/el_nouns.json`. The script `scripts/extract_el_nouns.py` makes that file from the categories "Greek masculine nouns", "Greek feminine nouns", "Greek neuter nouns" and "Greek adjectives" of the English Wiktionary (CC BY-SA 4.0). The inflected forms come from the Wiktextract dump at kaikki.org. The `source` field of that file names both. The word of a percentage and its gender come from the CLDR units of `el` (`concentr-percent`), and the month names and the order of a date from the CLDR Gregorian calendar of `el`. The fraction names come from the English Wiktionary appendix "Greek numerals" and the entries "μισός", "μισό", "τρίτο" and "τέταρτο". The rules of agreement cite Wikipedia, "Modern Greek grammar", UTS #35 and the English Wiktionary. The section Rules and sources names the entry of each rule.

Six rules cite the Λεξικό της κοινής νεοελληνικής of the Triantafyllidis Foundation, on the Portal for the Greek Language. They are the rules of `και`, άλλος, ακόμη, the hour, the day after a weekday name and the genitive singular. The rule of a word in capitals cites Wikipedia, "Greek diacritics".

Each test row in `tests/data/el.tsv` names a source for its reading. No native speaker has checked any row.

## Limits

Greek leaves these forms as written, or reads them as shown:

| Written | Tag | Spoken | Limit |
| --- | --- | --- | --- |
| `Κοστίζει 5 €.` | `el-GR` | stays as written | Money and measures stay as written, as in a language with no file. |
| `Η τιμή είναι 100 €-5%.` | `el-GR` | stays as written | A per mille sign, two percentages that a dash joins, and a percentage that a symbol touches, as in `100 €-5%`, stay as written. |
| `Ένα κομμάτι 1/16 της ίντσας.` | `el-GR` | stays as written | A fraction whose denominator has no one-word name stays as written. |
| `Αποφασίστηκε στις 3/8.` | `el-GR` | stays as written | A fraction that may be a day and a month, with no article, genitive or noun that marks a fraction, stays as written. So do a law number with its year, as `Νόμος 14/60`, a ratio, as `40/60`, a score and a fraction with a leading zero, as in `(03/09)`. |
| `Πέρασαν 21 1/2 ώρες.` | `el-GR` | stays as written | A whole number above 20 and a half stays as written: the Λεξικό builds the word "usually up to twenty" ("συνήθ. ως το είκοσι"). So does a masculine accusative of one and a half, as in `1 1/2 χρόνο`. |
| `Το υπόλοιπο είναι -50 €.` | `el-GR` | stays as written | An amount with a minus stays as written too. |
| `Πήρε 3,5 κιλά.` | `el-GR` | stays as written | The file reads a decimal only before a percent sign. |
| `Μένω στον 2ο όροφο.` | `el-GR` | stays as written | The file reads no ordinal. |
| `Ήρθαν 200 γιατροί.` | `el-GR` | Ήρθαν διακόσιοι γιατροί. | A noun of two genders, as γιατροί, reads the masculine. When all the doctors are women, the feminine διακόσιες is right. |
| `Ήρθαν 200 φοιτητές.` | `el-GR` | Ήρθαν διακόσιοι φοιτητές. | A form that is nominative and accusative reads the nominative. After a verb that takes an object, as in `Είδα 200 φοιτητές`, the accusative διακόσιους is right. |
| `Οι σελίδες 5-10 λείπουν.` | `el-GR` | stays as written | A hyphen between two numbers writes a range, and the file holds no range word. |

---
[← Catalan](ca.md) · [Home](../index.md) · [English →](en.md)
