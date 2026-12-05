"""Spanish: es-ES, the default variety, es-419, es-MX, es-AR, es-US, and the American varieties that write a decimal
comma: es-CO, es-CL, es-UY, es-VE, es-EC, es-BO, es-PY and es-CR.

Number words come from numtag: cardinals with the feminine `una` and `-ientas` before a feminine noun, ordinals,
and fractions such as "un veintiunavo" (Diccionario panhispánico de dudas, DPD, entries «uno» and «fraccionarios»).
The file adds the apocope `un` and `veintiún` before a masculine noun (DPD «uno», 2.2). It writes its own decimals,
because the DLE entry «coma» (1.b) reads the decimal part as a number after one `cero` for each leading zero:
"trescientos veinticinco coma ochenta y cinco".

The words of a numeric date come from `chronologia.spoken` (design section 5.4): day, `de`, month, `de`, year, with
`uno` for the first day in Spain and `primero` in America (DPD «fecha», 1.a, 2.b and 3.c; «primero», 3).

A mixed number of a half reads the whole part, `y` and `medio`, as `2 1/2` reads "dos y medio" (Wiktionary, "y
medio": "(after a number) and a half"). The half agrees with the noun that it counts, and the noun stands between
the whole part and the half: Wikipedia, "Fracción", Fracción mixta, «Una cucharadita y media de...». So with no
noun the whole part and the half take the gender of `default_gender`, and `2 1/2 horas` stays as written. No
source gives the reading of a mixed number of another fraction, so it stays as written.

An abbreviation reads as its full word (DPD «abreviatura», 3: "deben leerse reponiendo la forma plena de la palabra
abreviada"). A noun abbreviation that an integer other than one counts reads as the plural of that word, so `21 vol.`
reads "veintiún volúmenes". No source states this rule. The file infers it from three passages: the full word of DPD
«abreviatura», 3; the plural noun after such a number in the examples of DPD «uno», 2.2 ("Tengo veintiún años",
"treinta y una novelas"); and the plural forms of DPD «plural», 1.1 and 1.7.a ("ciclamen, pl. ciclámenes"). The
integer counts the abbreviation only when spaces alone stand between them and no digit follows the abbreviation, as
one does in a locator such as `pág. 45`. A pronoun such as `Ud.` counts no number, because a cardinal quantifies a
noun (DPD «ordinales», 1) and `usted` is a personal pronoun (DPD «usted», 1).

The varieties differ in the decimal mark (DPD «punto», 4.4; CLDR per region), the currency of `$` (DPD, appendix 4),
the reading of `#` (DPD, appendix 4), the reading of the first day of the month (DPD «primero», 3) and of a whole
percentage (DPD «ciento», 3).

The long scale reads to 10**42. Wiktionary es names each long-scale word: «cuatrillón» ("igual a un millón de
trillones (escala larga); es decir, diez elevado a veinticuatro"), «quintillón» ("igual a un millón de cuatrillones; es
decir, diez elevado a treinta") and «sextillón» ("de un millón de quintillones; o sea, diez elevado a treinta y seis").
A variety with the decimal point reads a decimal comma next to `€`, as in `23,88 €`, because CLDR 49 es
writes the euro with that comma (`#,##0.00 ¤`).

An ordinal in digits takes a full stop before its raised letters: "En cambio, no debe omitirse nunca el punto
abreviativo que ha de preceder a las letras voladas dentro de la abreviatura" (RAE-ASALE, Ortografía de la lengua
española, 2010, chapter V, 3.2.2 «Formación»; the same section gives "1.º por primero, 2.ª por segunda"). The form
without the full stop, `1º` and `1ª`, is common in running text, and a reader says the same word for both forms, so
`1º` reads "primero" as `1.º` does. A `º` after a number also writes a degree in running text, as in "Precalentar el
horno a 180º." (design section 10: a form with two readings and no deciding context stays as written). So `\\d+º`
reads as the ordinal only in a context that a degree does not take: a singular masculine determiner before it
(`el 2º piso`), `de` and a month name after it (`el 1º de mayo`), or a legal division word before it
(`artículo 6º`). In every other context it stays as written, as `Quedó 1º en la carrera.` and `Hace 25º hoy.` do.
`25ºC` and `25 ºC` read as a temperature, because the unit `ºC` claims first. `\\d+ª` writes no degree, so it
reads as the ordinal in every context.

A masculine singular ordinal takes the apocope before its noun: "Los ordinales primero y tercero se apocopan en las
formas primer y tercer cuando preceden a un sustantivo masculino, aunque entre ambos se interponga otra palabra; esta
apócope también se produce cuando forman parte de ordinales complejos" (DPD «ordinales», 4), and `primero` "Toma
siempre la forma apocopada primer cuando, antepuesto, modifica a un sustantivo masculino singular" (DPD «primero»,
1.a). A capital letter does not change the noun: «ordinales», 8 writes "21.er Congreso de Cirugía Pediátrica", so `El
21.º Congreso` reads "vigesimoprimer". A singular noun can end in `s`, as `mes`, `lunes` and `país` do, so `El 3.º
mes` reads "tercer". An ordinal can also follow its noun: "pueden ir antepuestos o pospuestos al sustantivo [...]
Acabo de terminar el capítulo segundo" (DPD «ordinales», 1). There it takes no apocope, so `Artículo 1.º Objeto.`
reads "primero". The word after a comma is not the noun that the ordinal precedes, so `El 3.º, premiado.` reads
"tercero".

The raised letter gives the gender: the feminine is written "sustituyendo la º volada por una ª de la misma clase"
(DPD «ordinales», 1, note to the table). A determiner agrees with the same noun, as in "la 23.ª edición" (DPD
«ordinales», 8). So `la 12.º generación` writes a feminine determiner and a masculine mark. No source chooses one of
them, and the ordinal stays as written (design section 10).

A Roman numeral after `siglo` or `siglos`, or after a masculine name of `roman_names`, reads as an ordinal up to ten and as a
cardinal above it (DPD «números», 2.3 e, f): `siglo II` reads "siglo segundo", `Juan XXIII` "Juan veintitrés" and
`siglo XXI` "siglo veintiuno". A numeral that `y` or `o` joins to one after `siglos` belongs to the noun, so `los siglos
XIX y XX` reads "los siglos diecinueve y veinte". No source gives a feminine name an ordinal, so `Isabel II` stays as written.
"""
from __future__ import annotations

import re
from collections.abc import Iterator, Sequence
from dataclasses import dataclass, replace

from text2spoken.core import parsers
from text2spoken.core.language import LanguageSpec, Request, Variety, drop_affixes, plural_category
from text2spoken.core.numbers import written_amount
from text2spoken.core.recognizers import Abbreviation as CoreAbbreviation
from text2spoken.core.recognizers import (PHONE_PLANS, SHARED, Telephone, numbers_in, signed, speak_decimal,
                                          speak_expression, speak_lexicon, speak_mixed_half, speak_roman,
                                          speak_telephone)
from text2spoken.core.spans import Features, Span, SpanContext
from text2spoken.core.spellers import NumtagSpeller, bounded_integer, spell_digits
from text2spoken.core.times import day_hour, twelve_hour
from text2spoken.core.tokens import Token, is_bounded, is_word_char, next_visible
from text2spoken.errors import DeclinedReading
from text2spoken.params import FrozenMap, Form, GrammaticalGender, READING_OPTIONS, freeze

M, F = GrammaticalGender.MASCULINE, GrammaticalGender.FEMININE

MONTHS = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre",
          "noviembre", "diciembre"]
"""Month names with a lowercase initial (DPD «fecha», 2.a)."""

MONTH_VARIANTS = ["setiembre"]
"""Other written forms of a month name: `setiembre` is the preferred form in Costa Rica, Paraguay, Peru and
Uruguay (DPD «septiembre», 1)."""

_INITIAL = re.compile("[A-ZÁÉÍÓÚÑ][.] $")

DATA = freeze({
    "fraction_denominators": ("1000",),
    "number_marks": {"Latn": [{"decimal": ".", "group": ","}, {"decimal": ",", "group": "."}]},
    "defaults": {"date_order": "DMY", "clock": "24h", "minute_style": "number", "decimal_mark": ",",
                 "scale": "long"},
    "sign_words": {"-": "menos", "+": "más"},
    "decimal_words": {",": "coma", ".": "punto"},
    "digit_words": ["cero", "uno", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve"],
    "leads": {"-": ""},
    "mixed_word": "y",
    "mixed_half": {"feminine": "media", "other": "medio"},
    "range_word": "a",
    "range_marks": ["-", "–"],
    "clock_marks": [{"mark": ":", "seconds": False, "needs": "evidence"},
                    {"mark": ".", "seconds": False, "needs": "evidence"},
                    {"mark": "h", "seconds": False, "needs": "none"}],
    "time_words": ["la", "las"],
    "time_symbols": [" h", "h"],
    "day_periods": {"am": ["a. m.", "a.m."], "pm": ["p. m.", "p.m."]},
    "day_period_words": {"madrugada": "de la madrugada", "mañana": "de la mañana", "mediodía": "del mediodía",
                         "tarde": "de la tarde", "noche": "de la noche"},
    "minute_phrases": {"0": "en punto", "15": "y cuarto", "30": "y media"},
    "minutes_to": {"form": "{hour} menos {minutes}", "quarter": "cuarto"},
    "months": MONTHS,
    "month_variants": MONTH_VARIANTS,
    "first_of_month": "cardinal",
    "currencies": {
        "EUR": {"symbols": ["€"], "one": "euro", "other": "euros", "many": "de euros", "gender": "masculine",
                "minor": {"one": "céntimo", "other": "céntimos"}},
        "USD": {"symbols": ["$", "US$"], "one": "dólar", "other": "dólares", "many": "de dólares",
                "gender": "masculine", "minor": {"one": "centavo", "other": "centavos"}},
        "GBP": {"symbols": ["£"], "one": "libra", "other": "libras", "many": "de libras", "gender": "feminine",
                "minor": {"one": "penique", "other": "peniques"}},
    },
    "scales": {"millones": "millones", "millón": "millón", "billones": "billones", "billón": "billón"},
    "percent": {"signs": ["%"], "position": "after", "word": "por ciento", "whole": "cien por cien"},
    "spaced_unit_symbols": ["s"],
    "units": {
        "kg": {"one": "kilogramo", "other": "kilogramos", "many": "de kilogramos", "gender": "masculine"},
        "g": {"one": "gramo", "other": "gramos", "many": "de gramos", "gender": "masculine"},
        "mg": {"one": "miligramo", "other": "miligramos", "many": "de miligramos", "gender": "masculine"},
        "µg": {"one": "microgramo", "other": "microgramos", "many": "de microgramos", "gender": "masculine"},
        "μg": {"one": "microgramo", "other": "microgramos", "many": "de microgramos", "gender": "masculine"},
        "t": {"one": "tonelada", "other": "toneladas", "many": "de toneladas", "gender": "feminine"},
        "km": {"one": "kilómetro", "other": "kilómetros", "many": "de kilómetros", "gender": "masculine"},
        "m": {"one": "metro", "other": "metros", "many": "de metros", "gender": "masculine"},
        "cm": {"one": "centímetro", "other": "centímetros", "many": "de centímetros", "gender": "masculine"},
        "mm": {"one": "milímetro", "other": "milímetros", "many": "de milímetros", "gender": "masculine"},
        "l": {"one": "litro", "other": "litros", "many": "de litros", "gender": "masculine"},
        "L": {"one": "litro", "other": "litros", "many": "de litros", "gender": "masculine"},
        "dl": {"one": "decilitro", "other": "decilitros", "many": "de decilitros", "gender": "masculine"},
        "cl": {"one": "centilitro", "other": "centilitros", "many": "de centilitros", "gender": "masculine"},
        "ml": {"one": "mililitro", "other": "mililitros", "many": "de mililitros", "gender": "masculine"},
        "mL": {"one": "mililitro", "other": "mililitros", "many": "de mililitros", "gender": "masculine"},
        "mg/ml": {"one": "miligramo por mililitro", "other": "miligramos por mililitro",
                  "many": "de miligramos por mililitro", "gender": "masculine"},
        "km/h": {"one": "kilómetro por hora", "other": "kilómetros por hora", "many": "de kilómetros por hora",
                 "gender": "masculine"},
        "h": {"one": "hora", "other": "horas", "many": "de horas", "gender": "feminine"},
        "min": {"one": "minuto", "other": "minutos", "many": "de minutos", "gender": "masculine"},
        "s": {"one": "segundo", "other": "segundos", "many": "de segundos", "gender": "masculine"},
        "m²": {"one": "metro cuadrado", "other": "metros cuadrados", "many": "de metros cuadrados",
               "gender": "masculine"},
        "°C": {"one": "grado Celsius", "other": "grados Celsius", "many": "de grados Celsius",
               "gender": "masculine"},
        "ºC": {"one": "grado Celsius", "other": "grados Celsius", "many": "de grados Celsius",
               "gender": "masculine"},
        "°F": {"one": "grado Fahrenheit", "other": "grados Fahrenheit", "many": "de grados Fahrenheit",
               "gender": "masculine"},
        "Hz": {"one": "hercio", "other": "hercios", "many": "de hercios", "gender": "masculine"},
    },
    "roman_nouns_after": ["siglo", "siglos"],
    "roman_feminine_nouns": [],
    "roman_article_numerals": [],
    "roman_nouns_before": [],
    "roman_names": ["Alejandro", "Alfonso", "Benedicto", "Carlos", "Clemente", "Eduardo", "Enrique", "Felipe",
                    "Fernando", "Francisco", "Gregorio", "Guillermo", "Inocencio", "Jaime", "Jorge", "Juan", "León",
                    "Luis", "Pablo", "Pedro", "Pío", "Ramiro", "Ricardo", "Sancho", "Urbano"],
    "roman_ordinal_limit": 10,
    "dimension_marks": ["x", "×"],
    "dimension_word": "por",
    "operators": {"+": "más", "−": "menos", "×": "por", "÷": "entre", "=": "igual a"},
    "phone_words": ["teléfono", "teléfonos", "tel", "tfno", "móvil", "celular", "llama", "llame", "llamá", "llamar",
                    "marca", "marque", "fax"],
    "short_codes": ["061", "062", "091", "092", "112", "911"],
    "list_links": ["y", "o"],
    "phone_shapes": ["6[0-9]{2} [0-9]{3} [0-9]{3}", "7[1-9][0-9] [0-9]{3} [0-9]{3}"],
    "phone_unit_shapes": ["(?:[(]0[0-9]*[)]|0[0-9]*)(?: [0-9]+)+"],
    "phone_kept_shapes": ["[1-9][0-9]{0,2}(?: [0-9]{3})+"],
    "no_phone_shapes": ["(?:1[0-9]{3}|20[0-9]{2})-(?:1[0-9]{3}|20[0-9]{2})"],
    "titles": {"Sr.": "señor", "Sra.": "señora", "Srta.": "señorita", "Dr.": "doctor", "Dra.": "doctora",
               "D.": "don", "D.ª": "doña", "Dña.": "doña", "Prof.": "profesor", "Prof.ª": "profesora",
               "Lic.": "licenciado", "Ing.": "ingeniero", "Gral.": "general", "Mons.": "monseñor"},
    "abbreviations": {"etc.": "etcétera", "p. ej.": "por ejemplo", "Ud.": "usted", "Uds.": "ustedes",
                      "Vd.": "usted", "Vds.": "ustedes", "pág.": "página", "págs.": "páginas", "art.": "artículo",
                      "cap.": "capítulo", "vol.": "volumen", "tel.": "teléfono", "admón.": "administración",
                      "avda.": "avenida", "Avda.": "avenida"},
    "abbreviation_plurals": {"pág.": "páginas", "art.": "artículos", "cap.": "capítulos", "vol.": "volúmenes",
                             "tel.": "teléfonos", "admón.": "administraciones", "avda.": "avenidas",
                             "Avda.": "avenidas"},
    "sentence_final": ["etc."],
    "number_abbreviations": {"n.º": "número", "N.º": "número", "núm.": "número", "nro.": "número"},
    "symbols": {"%": "percent", "$": "money", "€": "money", "£": "money", "°": "measure", "×": "measure"},
    "ordinal_marks": {"ª": "feminine", "º": "masculine", ".º": "masculine", ".ª": "feminine", ".er": "apocope",
                      ".ᵉʳ": "apocope", "er": "apocope", ".os": "masculine plural", ".as": "feminine plural"},
    "degree_marks": ["º"],
    "ordinal_leads": ["el", "al", "del", "su", "este", "cada", "artículo", "art.", "inciso"],
    "ordinal_determiners": ["el", "al", "del", "su", "este", "cada"],
    "feminine_determiners": ["la"],
    "ordinal_follows": ["de"],
    "function_words": ["a", "al", "ante", "bajo", "con", "contra", "de", "del", "desde", "durante", "en", "entre",
                       "hacia", "hasta", "para", "por", "según", "sin", "sobre", "tras", "y", "e", "o", "u", "ni",
                       "que", "pero", "sino", "porque", "como", "cuando", "si", "el", "la", "los", "las", "lo",
                       "un", "una", "unos", "unas", "se", "me", "te", "nos", "le", "les", "su", "sus", "mi", "mis",
                       "es", "son", "era", "eran", "fue", "fueron", "hay", "había", "hubo", "ha", "han", "hace",
                       "hacía", "ya", "no", "más", "menos", "muy", "también", "hoy", "ayer", "mañana", "ahora",
                       "después", "antes", "luego", "aquí", "allí", "entonces", "casi", "solo", "además", "apenas",
                       "pues", "mientras", "quizás", "jamás", "atrás", "detrás", "demás"],
    "year_words": ["en", "año", "desde", "hasta", "del"],
    "noun_gender": {"día": "masculine", "días": "masculine", "mapa": "masculine", "mapas": "masculine",
                    "problema": "masculine", "problemas": "masculine", "sistema": "masculine",
                    "sistemas": "masculine", "tema": "masculine", "temas": "masculine", "programa": "masculine",
                    "programas": "masculine", "idioma": "masculine", "idiomas": "masculine",
                    "planeta": "masculine", "planetas": "masculine", "avión": "masculine",
                    "aviones": "masculine", "camión": "masculine", "camiones": "masculine",
                    "mano": "feminine", "manos": "feminine", "foto": "feminine", "fotos": "feminine",
                    "noche": "feminine", "noches": "feminine", "calle": "feminine", "calles": "feminine",
                    "clase": "feminine", "clases": "feminine", "parte": "feminine", "partes": "feminine",
                    "vez": "feminine", "veces": "feminine", "ley": "feminine", "leyes": "feminine",
                    "mujer": "feminine", "mujeres": "feminine", "flor": "feminine", "flores": "feminine",
                    "imagen": "feminine", "imágenes": "feminine", "red": "feminine", "redes": "feminine"},
    "gender_suffixes": {"a": "feminine", "as": "feminine", "ción": "feminine", "ciones": "feminine",
                        "sión": "feminine", "siones": "feminine", "ión": "feminine", "iones": "feminine",
                        "dad": "feminine", "dades": "feminine", "tad": "feminine", "tades": "feminine",
                        "tud": "feminine", "tudes": "feminine", "umbre": "feminine", "umbres": "feminine"},
    "tonic_a": ["agua", "águila", "ala", "alma", "arma", "área", "aula", "hacha", "hambre", "hada"],
    "patterns": {"expression": "[-−+]?[0-9]+(?: ?[+−×÷=] ?[-−+]*[0-9]+)+"},
})

_PARTED = "es_ordinal_parted"
"""Request memo key: the start of each ordinal that a mark parts from the next word."""

AMERICA = {"first_of_month": "ordinal", "percent": {"whole": "ciento por ciento"}, "leads": {"#": "número"},
           "minutes_to": {"form": "{minutes} para {article} {hour}", "quarter": "un cuarto"}}
"""What every American variety changes: `primero` for the first day of the month (DPD «primero», 3), `ciento por
ciento` for a whole percentage (DPD «ciento», 3), `número` for `#`, which DPD appendix 4 marks as American, and
`para` after the half hour (DPD «hora», 2.1.1: "en el español americano, se emplea la fórmula un cuarto para en lugar
de menos cuarto"; "se expresan primero los minutos, seguidos de la preposición para y la indicación de la hora
siguiente (veinte para las tres, cinco para las cuatro, etc.)"). The euro cent is `céntimo` in every variety (DPD
«euro», 3)."""

CHRONOLOGIA_VARIETIES = frozenset({"es-ES", "es-MX", "es-AR", "es-CO", "es-US"})
"""The varieties whose dates chronologia writes. Every other American variety reads the date of `AMERICA_DATES`."""

AMERICA_DATES = "es-MX"
"""The tag of the date reading of an American variety that chronologia has no block for. DPD «primero», 3 names
America as a whole, and the es-MX block of chronologia follows that sentence."""

POINT = {"decimal_mark": "."}
"""The decimal point and the group comma of CLDR `es_419`, which `es_MX`, `es_US` and the other American locales
with no symbols of their own take."""

DOLLAR_SIGN_ONLY = {"USD": {"symbols": ["US$"]}}
"""Where `$` can be a peso, only `US$` reads as the dollar."""


def _peso(code: str) -> dict:
    return {code: {"symbols": ["$"], "one": "peso", "other": "pesos", "many": "de pesos", "gender": "masculine",
                   "minor": {"one": "centavo", "other": "centavos"}}}


VARIETIES = (
    Variety("es-ES"),
    Variety("es-419", freeze({**AMERICA, "defaults": POINT, "currencies": DOLLAR_SIGN_ONLY})),
    Variety("es-MX", freeze({**AMERICA, "defaults": POINT, "currencies": {**DOLLAR_SIGN_ONLY, **_peso("MXN")}})),
    Variety("es-AR", freeze({**AMERICA, "currencies": {**DOLLAR_SIGN_ONLY, **_peso("ARS")}})),
    Variety("es-US", freeze({**AMERICA, "defaults": POINT})),
    Variety("es-CO", freeze({**AMERICA, "currencies": DOLLAR_SIGN_ONLY})),
    Variety("es-CL", freeze({**AMERICA, "currencies": {**DOLLAR_SIGN_ONLY, **_peso("CLP")}})),
    Variety("es-UY", freeze({**AMERICA, "currencies": {**DOLLAR_SIGN_ONLY, **_peso("UYU")}})),
    Variety("es-VE", freeze({**AMERICA, "currencies": DOLLAR_SIGN_ONLY})),
    Variety("es-EC", freeze(AMERICA)),
    Variety("es-BO", freeze({**AMERICA, "currencies": DOLLAR_SIGN_ONLY})),
    Variety("es-PY", freeze({**AMERICA, "currencies": DOLLAR_SIGN_ONLY})),
    Variety("es-CR", freeze({**AMERICA, "currencies": DOLLAR_SIGN_ONLY})),
)
"""`$` is the peso of Argentina, Chile, Mexico and Uruguay, and the dollar of the United States, Puerto Rico and
Ecuador (DPD, appendix 4). `es-419` covers both, so `$` stays as written there, and `US$` reads as the dollar. `$`
also stays as written in the other comma varieties, because appendix 4 does not name it for them.

CLDR gives `es_419` the decimal point, and `es_CO`, `es_CL`, `es_UY`, `es_VE`, `es_EC`, `es_BO`, `es_PY` and
`es_CR` the decimal comma of `es`, so each of these has a variety. They read the point as the group mark, as `es`
does; CLDR gives `es_CR` a space, and a run grouped with spaces stays as written (design section 4.3)."""


def apocope(words: str) -> str:
    """`un` and `veintiún` before a noun (DPD «uno», 2.2: "Tengo veintiún años")."""
    *head, last = words.split()
    last = {"uno": "un", "una": "un", "veintiuno": "veintiún", "veintiuna": "veintiún"}.get(last, last)
    return " ".join([*head, last])


LARGEST = 10**42
"""The first number that stays as written. Wiktionary es names each long-scale word up to 10**36: «quintillón», "un
millón de cuatrillones; es decir, diez elevado a treinta", and «sextillón», "un millón de quintillones; o sea, diez
elevado a treinta y seis"."""


def _below_largest(digits: str) -> None:
    value = bounded_integer(digits)
    if value is None or value >= LARGEST:
        raise DeclinedReading(f"{len(digits)} digits reach 10**42, which this file leaves as written")


class SpanishSpeller:
    """numtag cardinals, ordinals and fractions, with the decimals of this file."""

    def __init__(self):
        self.numtag = NumtagSpeller({M: "masculine", F: "feminine"})

    def cardinal(self, digits: str, features: Features, request: Request) -> str:
        """The bare form, or the feminine: a masculine noun takes the apocope from `apocope`."""
        _below_largest(digits)
        return self.numtag.cardinal(digits, Features(gender=F if features.gender is F else None), request)

    def ordinal(self, digits: str, features: Features, request: Request) -> str:
        _below_largest(digits)
        return self.numtag.ordinal(digits, Features(gender=features.gender or M), request)

    def year(self, digits: str, features: Features, request: Request) -> str:
        return self.cardinal(digits, Features(), request)

    def decimal(self, integer: str, fraction: str, features: Features, request: Request) -> str:
        """The decimal part reads as a number, after one `cero` for each leading zero (DLE «coma», 1.b)."""
        rest = fraction.lstrip("0")
        parts = ["cero"] * (len(fraction) - len(rest)) + ([self.cardinal(rest, Features(), request)] if rest else [])
        mark = request.data["decimal_words"][request.params.decimal_mark or request.data["defaults"]["decimal_mark"]]
        return " ".join([self.cardinal(integer or "0", Features(), request), mark, *parts])

    def fraction(self, numerator: str, denominator: str, features: Features, request: Request) -> str:
        """The numerator as a cardinal and the denominator as a fraction noun, which is masculine (DPD
        «fraccionarios»: "un tercio", "dos tercios", "un veintiunavo", "cincuentaiseisavo")."""
        _below_largest(numerator)
        _below_largest(denominator)
        return self.numtag.fraction(numerator, denominator, Features(), request)


SPELLER = SpanishSpeller()


def noun_gender(word: str, data) -> GrammaticalGender | None:
    """The gender of a noun from the exception table, else from its ending."""
    lower = word.lower()
    if lower in data["noun_gender"]:
        return GrammaticalGender(data["noun_gender"][lower])
    for suffix in sorted(data["gender_suffixes"], key=len, reverse=True):
        if lower.endswith(suffix):
            return GrammaticalGender(data["gender_suffixes"][suffix])
    return None


@dataclass(frozen=True)
class Agreement:
    gender: GrammaticalGender | None
    noun: str | None

    def read(self, digits: str, request: Request) -> str:
        """The cardinal before its noun: feminine, or the apocope before a masculine noun or before a feminine
        noun with a stressed /a/ (DPD «uno», 2.2 and 2.3). With no noun, the full form (DPD «ciento», 3)."""
        tonic = self.noun is not None and self.noun.lower() in request.data["tonic_a"]
        words = SPELLER.cardinal(digits, Features(gender=F if self.gender is F and not tonic else None), request)
        return apocope(words) if self.noun is not None and (self.gender is not F or tonic) else words


def _is_year(span: Span, before: Sequence[str], data) -> bool:
    digits = span.fields.get("digits", "")
    return (span.end - span.start == 4 and len(digits) == 4 and 1000 <= int(digits) <= 2099
            and bool(before) and before[-1].lower() in data["year_words"])


def _bare_hour(span: Span, before: Sequence[str], data) -> bool:
    """A whole number from 0 to 24 right after `la` or `las` names an hour (DPD «hora», 2.2: the numbers from 0 to
    23, and 24:00 for the end of the day)."""
    if span.form is not Form.CARDINAL or span.fields["sign"] or not before or before[-1] not in data["time_words"]:
        return False
    value = bounded_integer(span.fields["digits"])
    return value is not None and value <= 24


def _expansions(data) -> dict[str, str]:
    """The word of each one-word abbreviation of the `abbreviations` table, by the context word that the
    abbreviation gives: `págs` reads `páginas`."""
    return {key.rstrip("."): word for key, word in data["abbreviations"].items() if " " not in key}


def agreement(span: Span, context: SpanContext) -> Agreement:
    """The hint, else the noun after the number, else the default gender of the params (design section 5.6). A
    capitalised word is a name and no counted noun, and a year after a year word counts nothing. A number other
    than 1 counts a plural noun, so a word with no final `s` after it, such as the verb in `200 pesa`, is no
    counted noun. An abbreviation of the `abbreviations` table counts as its full word, which may write no plural:
    `300 págs.` reads "trescientas páginas" and `1 admón.` reads "una administración" (DPD «uno», 2.3). An
    abbreviation that can end a sentence, such as `etc.`, closes a list and counts nothing, so `Vimos 1, etc.` reads
    "uno" (2.2). With no noun, an hour after `la` or `las` is feminine: "a la una de la tarde" (DPD «hora», 2.1),
    "Son las cero horas" (5.2)."""
    data = context.request.data
    first = context.after[0] if context.after else ""
    noun = first if first[:1].islower() and first.isalpha() and first not in data["function_words"] else None
    if noun is not None and f"{noun}." in data["sentence_final"]:
        noun = None
    counted = span.fields.get("digits") or span.fields.get("high") or span.fields["numerator"]
    expansion = _expansions(data).get(noun)
    if expansion is not None:
        noun = None if _is_year(span, context.before, data) else expansion
    elif noun is not None and (_is_year(span, context.before, data)
                               or (bounded_integer(counted) != 1 and not noun.endswith("s"))):
        noun = None
    if context.hint is not None and context.hint.gender is not None:
        return Agreement(context.hint.gender, noun)
    if noun is not None:
        return Agreement(noun_gender(noun, data) or M, noun)
    if _bare_hour(span, context.before, data):
        return Agreement(F, None)
    return Agreement(context.request.params.default_gender.get(LANGUAGE.code), None)


def _plain_cardinal(digits: str, request: Request) -> str:
    return SPELLER.cardinal(digits, Features(), request)


def _amount(amount: FrozenMap, request: Request, agree: Agreement | None = None) -> str:
    """A decimal or a whole amount; a whole amount agrees with its noun."""
    if amount["fraction"]:
        words = SPELLER.decimal(amount["integer"], amount["fraction"], Features(), request)
    elif agree is not None:
        words = agree.read(amount["integer"] or "0", request)
    else:
        words = _plain_cardinal(amount["integer"] or "0", request)
    return signed(words, amount["sign"], request)


def _first_of_month(span: Span, after: Sequence[str], data) -> bool:
    """`1` before `de` and a month name, as in `el 1 de mayo`."""
    return (span.fields["digits"] == "1" and not span.fields["sign"] and len(after) >= 2 and after[0] == "de"
            and after[1].lower() in (*data["months"], *data["month_variants"]))


def speak_cardinal(span: Span, context: SpanContext) -> str:
    """A lead word of "" stands for a space; digits with a leading zero, which only a lead admits, read one by
    one, and a number after a lead names a label, so it takes no agreement.

    The first day of a month written with its name reads as a numeric date does: `primero` in America (DPD
    «primero», 3). A round million before its noun takes `de`, as the CLDR plural category `many` gives for units
    and currencies: "un millón de habitantes" (DLE «millón», 1.a)."""
    fields, request = span.fields, context.request
    digits = fields["digits"]
    if fields["lead"]:
        if len(digits) > 1 and digits[0] == "0":
            words = spell_digits(digits, request)
        else:
            words = _plain_cardinal(digits, request)
        lead = request.data["leads"][fields["lead"]]
        return f"{lead} {words}" if lead else f" {words}"
    if request.data["first_of_month"] == "ordinal" and _first_of_month(span, context.after, request.data):
        return SPELLER.ordinal(digits, Features(gender=M), request)
    agree = agreement(span, context)
    words = agree.read(digits, request)
    if agree.noun is not None and plural_category(request, digits) == "many":
        words += " de"
    return signed(words, fields["sign"], request)


def speak_ordinal(span: Span, context: SpanContext) -> str:
    """The marker gives the gender and the number. `1.er`, and a masculine singular ordinal before its noun, take
    the apocope; the module docstring gives the rule for what counts as the noun."""
    request, data = context.request, context.request.data
    kind = data["ordinal_marks"][span.fields["marker"]]
    gender = F if kind.startswith("feminine") else M
    words = SPELLER.ordinal(span.fields["digits"], Features(gender=gender), request)
    if kind.endswith("plural"):
        return " ".join(word + "s" for word in words.split())
    first = context.after[0] if context.after else ""
    lead = context.before[-1] if context.before else ""
    determined = lead.lower() in data["ordinal_determiners"]
    leads = data["ordinal_leads"]
    postposed = not determined and (lead.lower() in leads or f"{lead.lower()}." in leads)
    if determined:
        shaped = first.islower() or first.istitle() or (first.isupper() and lead.isupper())
    else:
        shaped = first.islower() and not first.endswith("s")
    noun = first.lower()
    parted = span.start in request.memo.get(_PARTED, ())
    before_noun = (shaped and not postposed and not parted and first.isalpha() and len(first) > 1
                   and noun not in data["function_words"] and f"{noun}." not in data["sentence_final"]
                   and noun_gender(noun, data) is not F)
    if kind == "apocope" or (gender is M and before_noun):
        *head, last = words.split()
        words = " ".join([*head, last[:-1] if last.endswith(("primero", "tercero")) else last])
    return words


def speak_fraction(span: Span, context: SpanContext) -> str:
    """`1/2` before a noun is `medio` or `media`, which agrees with it (DPD «fraccionarios», 2: "media
    tortilla"); in other places `un medio` (DPD «fraccionarios», 3.a)."""
    fields, request = span.fields, context.request
    if fields["whole"]:
        return speak_mixed_half(span, context)
    agree = agreement(span, context)
    if fields["numerator"] == "1" and fields["denominator"] == "2" and agree.noun is not None:
        words = "media" if agree.gender is F else "medio"
    else:
        words = SPELLER.fraction(fields["numerator"], fields["denominator"], Features(), request)
    return signed(words, fields["sign"], request)


def speak_range(span: Span, context: SpanContext) -> str:
    request = context.request
    high = agreement(span, context).read(span.fields["high"], request)
    return f"{_plain_cardinal(span.fields['low'], request)} {request.data['range_word']} {high}"


def speak_date(span: Span, context: SpanContext) -> str:
    """The date words of chronologia: "uno de mayo de dos mil veinticuatro" in Spain, "primero de mayo de ..." in
    America."""
    fields = span.fields
    tag = context.request.variety.tag
    try:
        return parsers.spoken_date(tag if tag in CHRONOLOGIA_VARIETIES else AMERICA_DATES, day=fields["day"],
                                   month=fields["month"], year=fields["year"])
    except ValueError as error:
        raise DeclinedReading(f"chronologia reads no date {fields['day']}/{fields['month']}: {error}") from error


def _day_period(hour: int) -> str:
    """The part of the day of a 24-hour hour (DPD «hora», 2.1 and 2.1.2). The DPD bounds the afternoon and the
    night by sunset; this file puts that bound at 20:00, so `8.30 p. m.` is "de la noche"."""
    if hour == 0 or hour >= 20:
        return "noche"
    if hour <= 5:
        return "madrugada"
    if hour <= 11:
        return "mañana"
    return "mediodía" if hour == 12 else "tarde"


def _hour(hour: int, request: Request) -> str:
    """An hour is feminine, as `la una`, `las veintiuna` (DPD «hora», 5.2)."""
    return SPELLER.cardinal(str(hour), Features(gender=F), request)


def _twenty_four(fields: FrozenMap, request: Request) -> bool:
    """`12:31` to `12:59` and `1:31` to `1:59` keep the 24-hour reading, because the next hour does not agree
    with the written article: "las 12:45" is not "la una", "la 1:45" is not "las dos"."""
    hour, minute = fields["hour"], fields["minute"]
    twelve = 1 <= hour <= 12 and minute and not (hour in (1, 12) and minute > 30) and not fields["suffix"]
    return fields["period"] is None and request.params.minute_style != "phrase" and not twelve


def speak_time(span: Span, context: SpanContext) -> str:
    """The 24-hour model reads the hour and the minutes as numbers: "las once treinta horas" for `11:30 h`, and
    the symbol `h` reads `horas` except after `la una` (DPD «hora», 5.4). A full hour reads `horas`: "a las
    diecinueve horas" (DPD «hora», 3.d).

    An hour from 1 to 12 with minutes and no `h` is the 12-hour model of DPD «hora», 2.1.1: up to the half the
    minutes follow `y` ("las dos y diez"), after it `menos` and the next hour ("tres menos veinte"), or in America the
    minutes, `para` and the next hour with its article ("veinte para las tres"), from `minutes_to`.

    A written `a. m.` or `p. m.`, or `minute_style="phrase"`, gives the 12-hour model of DPD «hora», 2.1: `y
    cuarto`, `y media`, `menos cuarto`, `y diez`, `menos veinte`, and the part of the day."""
    request = context.request
    data = request.data
    fields = span.fields
    hour, minute, period = fields["hour"], fields["minute"], fields["period"]
    if _twenty_four(fields, request):
        words = [_hour(hour, request)]
        if minute:
            words.append(_plain_cardinal(str(minute), request) if minute >= 10
                         else f"cero {_plain_cardinal(str(minute), request)}")
        if hour != 1 and (fields["suffix"] or not minute):
            words.append("horas")
        return " ".join(words)
    hour = day_hour(hour, period)
    face = twelve_hour(hour)
    phrase = data["minute_phrases"].get(str(minute))
    if minute == 0:
        words = [_hour(face, request)] if period is not None else [_hour(face, request), phrase]
    elif minute <= 30:
        words = [_hour(face, request), phrase or f"y {_plain_cardinal(str(minute), request)}"]
    else:
        face = twelve_hour(hour + 1)
        to = data["minutes_to"]
        minutes = to["quarter"] if minute == 45 else _plain_cardinal(str(60 - minute), request)
        reading = to["form"].format(hour=_hour(face, request), article="la" if face == 1 else "las", minutes=minutes)
        article = fields["prefix"]
        words = [reading[0].upper() + reading[1:] if article[:1].isupper() else reading]
    if period is not None or hour == 0 or hour >= 13:
        words.append(data["day_period_words"][_day_period(hour)])
    return " ".join(words)


def speak_money(span: Span, context: SpanContext) -> str:
    """The amount agrees with the currency, "veintiún euros", "veintiuna libras". Two decimals are the minor
    unit, after `con`. A scale word takes `de` before the currency: "un millón de euros" (DLE «millón», 1.a), "dos
    billones de euros" (DLE «billón», 1.a, m.: "Un millón de millones")."""
    request = context.request
    fields = span.fields
    currency = request.data["currencies"][fields["currency"]]
    agree = Agreement(GrammaticalGender(currency["gender"]), currency["other"])
    amount = FrozenMap({**fields["amount"], "sign": ""})
    integer, fraction = amount["integer"] or "0", amount["fraction"]
    if fields["scale"]:
        scale = request.data["scales"][fields["scale"]]
        amount = FrozenMap({**amount, "fraction": fraction.rstrip("0")})
        words = f"{_amount(amount, request, Agreement(M, scale))} {scale} de {currency['other']}"
    elif len(fraction) == 2:
        major = f"{agree.read(integer, request)} {currency[plural_category(request, integer)]}"
        cents = str(int(fraction))
        minor = f"{Agreement(M, 'centavo').read(cents, request)} {currency['minor'][plural_category(request, cents)]}"
        if int(fraction) == 0:
            words = major
        else:
            words = minor if bounded_integer(integer) == 0 else f"{major} con {minor}"
    else:
        words = f"{_amount(amount, request, agree)} {currency[plural_category(request, written_amount(amount))]}"
    return signed(words, fields["amount"]["sign"], request)


def speak_measure(span: Span, context: SpanContext) -> str:
    """The last amount agrees with the unit: "treinta y un kilos", "veintiuna toneladas" (DPD «uno», 2.3)."""
    request = context.request
    amounts = span.fields["amount"]
    amounts = amounts if isinstance(amounts, tuple) else (amounts,)
    unit = request.data["units"][span.fields["unit"]]
    for amount in amounts:
        _below_largest(amount["integer"] or "0")
    words = unit[plural_category(request, written_amount(amounts[-1]))]
    agree = Agreement(GrammaticalGender(unit["gender"]), words)
    link = request.data["range_word" if span.fields["relation"] == "range" else "dimension_word"]
    read = [_amount(a, request) for a in amounts[:-1]] + [_amount(amounts[-1], request, agree)]
    return f"{f' {link} '.join(read)} {words}"


def speak_percent(span: Span, context: SpanContext) -> str:
    """`por ciento` after the full number, "el treinta y uno por ciento"; a whole is `cien por cien` in Spain
    and `ciento por ciento` in America (DPD «ciento», 3)."""
    request = context.request
    amount = span.fields["amount"]
    percent = request.data["percent"]
    if amount["integer"] == "100" and not amount["fraction"] and not amount["sign"]:
        return percent["whole"]
    return f"{_amount(amount, request)} {percent['word']}"


def speak_abbreviation(span: Span, context: SpanContext) -> str:
    """An abbreviation reads as the full word (DPD «abreviatura», 3). A title abbreviation has a capital, while
    the word is lowercase (DPD «abreviatura», 8.c), so the word takes a capital only where a clause starts. Any
    other abbreviation keeps the case of its first letter. A noun abbreviation that `CountedAbbreviation` claims
    reads the plural: `2 tel.` reads "dos teléfonos"."""
    data = context.request.data
    key = span.fields["key"]
    for table in ("titles", "abbreviations", "number_abbreviations"):
        word = data[table].get(key)
        if word is not None:
            if table == "abbreviations" and span.recognizer == CountedAbbreviation.name:
                word = data["abbreviation_plurals"][key]
            capital = not context.before if table == "titles" else key[0].isupper()
            return word[0].upper() + word[1:] if capital else word
    raise LookupError(f"no abbreviation {key!r} for {context.request.tag}")


@dataclass(frozen=True)
class Clock:
    """The shared clock recognizer, with the symbol `h` after the time as evidence, as in `17:30 h` (DPD «hora»,
    4.c). The symbol joins the span when a space or the time itself comes before it and no letter after it."""
    name: str = "time_clock"
    form: Form = Form.TIME

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        clock = SHARED["time_clock"]
        spans = {span.start: span for span in clock.find(text, tokens, request)}
        symbols = Variety(request.variety.tag,
                          FrozenMap({**request.variety.data, "time_suffixes": request.data["time_symbols"]}))
        with_symbol = Request(request.tag, symbols, request.language, request.params, request.memo)
        for span in clock.find(text, tokens, with_symbol):
            if span.fields["suffix"] or span.start not in spans:
                spans[span.start] = span
        return iter(sorted((self._with_article(span, text, request) for span in spans.values()),
                           key=lambda span: span.start))

    @staticmethod
    def _with_article(span: Span, text: str, request: Request) -> Span:
        """A `minutes_to` form that places the article takes the written article into the span, as `las 2:40`
        reads "veinte para las tres"."""
        fields = span.fields
        if ("{article}" not in request.data["minutes_to"]["form"] or fields["minute"] <= 30
                or _twenty_four(fields, request)):
            return span
        head = text[:span.start]
        words = head.split()
        if not words or not head.endswith(" ") or words[-1].lower() not in request.data["time_words"]:
            return span
        return replace(span, start=len(head.rstrip()) - len(words[-1]),
                       fields=FrozenMap({**fields, "prefix": words[-1]}))


@dataclass(frozen=True)
class Ordinal:
    """`1.º`, `2.ª`, `1.er`, `3.os`: a whole number and a marker of the `ordinal_marks` table (DPD «abreviatura»,
    5.b: `n.º`, letters written high). `1ª` and `3er` with no full stop read as the ordinal too. A marker of
    `degree_marks` also writes a degree, so `1º` reads as the ordinal only in the contexts of `_ordinal_context`. A
    masculine marker after a word of `feminine_determiners`, as in `la 12.º generación`, stays as written."""
    name: str = "ordinal"
    form: Form = Form.ORDINAL

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        marks = sorted(request.data["ordinal_marks"], key=len, reverse=True)
        for number in numbers_in(text, request):
            if number.sign or number.fraction is not None or (number.start and is_word_char(text[number.start - 1])):
                continue
            marker = next((m for m in marks if text.startswith(m, number.end)), None)
            if marker is None or not is_bounded(text, number.start, number.end + len(marker)):
                continue
            if marker in request.data["degree_marks"] and (bounded_integer(number.integer) == 0
                    or not _ordinal_context(text, number.start, number.end + len(marker), request)):
                continue
            end = number.end + len(marker)
            before = text[max(0, number.start - 20):number.start]
            last = before.split()[-1].lower() if before.strip() else ""
            contradicted = (request.data["ordinal_marks"][marker] == "masculine" and before[-1:].isspace()
                            and last in request.data["feminine_determiners"])
            if not (text[end:end + 1].isspace() and next_visible(text, end).isalpha()):
                request.memo.setdefault(_PARTED, set()).add(number.start)
            yield Span(number.start, end, Form.ORDINAL,
                       FrozenMap({"digits": number.integer, "marker": marker, "prefix": "", "suffix": "",
                                  "script": number.script}), recognizer=self.name, keep=contradicted)


@dataclass(frozen=True)
class NamedEuroAmount:
    """`1234,25 euros`: a number with two decimals and the word `euro` or `euros` after one space reads as an amount
    of euros and céntimos, "mil doscientos treinta y cuatro euros con veinticinco céntimos" (DPD «números», e). The
    DPD gives this reading only for the euro."""
    name: str = "named_euro"
    form: Form = Form.MONEY

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for number in numbers_in(text, request):
            if number.sign or number.fraction is None or len(number.fraction) != 2:
                continue
            word = re.match(r" (euros?)", text[number.end:])
            if word is None or (number.start and is_word_char(text[number.start - 1])):
                continue
            end = number.end + word.end()
            if end < len(text) and is_word_char(text[end]):
                continue
            yield Span(number.start, end, Form.MONEY,
                       FrozenMap({"amount": number.amount(), "currency": "EUR", "written_symbol": word.group(1),
                                  "scale": "", "prefix": "", "suffix": ""}), recognizer=self.name)


def _ordinal_context(text: str, start: int, end: int, request: Request) -> bool:
    """Whether a word of `ordinal_leads` stands right before text[start:end], or a word of `ordinal_follows` stands
    right after it with only spaces between and a month name after it, as in `el 1º de mayo`."""
    before = re.search(r"(?:^|\s)(\S+)\s+$", text[:start])
    after = re.match(r"\s+(\w+)\s+(\w+)(?!\w)", text[end:])
    return bool((before and before.group(1).lower() in request.data["ordinal_leads"])
                or (after and after.group(1).lower() in request.data["ordinal_follows"]
                    and after.group(2).lower() in (*request.data["months"], *request.data["month_variants"])))


@dataclass(frozen=True)
class CountedAbbreviation:
    """A key of `abbreviation_plurals` that an integer other than one counts, as in `21 vol.`. Only spaces stand
    between the integer and the key, so a comma, a bracket or a full stop ends the count, as in `Ver cap. 2, pág.
    10`. No digit follows the key, as one does in a locator such as `vol. 3`."""
    name: str = "counted_abbreviation"
    form: Form = Form.ABBREVIATION

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        numbers = numbers_in(text, request)
        for key in request.data["abbreviation_plurals"]:
            position = text.find(key)
            while position != -1:
                end = position + len(key)
                number = max((n for n in numbers if n.end <= position), key=lambda n: n.end, default=None)
                if (number is not None and text[number.end:position].isspace()
                        and not next_visible(text, end).isdigit()
                        and number.fraction is None
                        and not (number.start and is_word_char(text[number.start - 1]))
                        and is_bounded(text, position, end) and _counts(number.integer, request)):
                    yield Span(position, end, Form.ABBREVIATION, FrozenMap({"key": key}), recognizer=self.name)
                position = text.find(key, end)


def _counts(digits: str, request: Request) -> bool:
    """Whether an integer takes a plural noun: its CLDR plural category is not `one`."""
    value = bounded_integer(digits)
    return value is not None and plural_category(request, str(value)) != "one"


def _after_initial(text: str, position: int, titles) -> bool:
    """Whether an initial that stays as written comes right before `position`, as `J.` does in `J. D. Salinger`. A
    title that this pass reads is no such initial, so `D. D. Palmer` reads both titles, and a second pass, which sees
    "Don don Palmer", reads the same. The chain of initials before `position` is read from its left end."""
    chain = []
    while (match := _INITIAL.search(text, max(position - 3, 0), position)) is not None:
        chain.append(match.start())
        position = match.start()
    after = False
    for start in reversed(chain):
        end = start + 2
        after = not (text[start:end] in titles and is_bounded(text, start, end)
                     and next_visible(text, end).isupper() and not after)
    return after


@dataclass(frozen=True)
class Abbreviation(CoreAbbreviation):
    """The shared abbreviations (DPD, appendix 2). `D.` after an initial, as in `J. D. Salinger`, is an initial too."""

    def refuses(self, text: str, position: int, table: str, data) -> bool:
        return table == "titles" and _after_initial(text, position, data["titles"])


LANGUAGE = LanguageSpec(
    code="es",
    serves=(),
    cldr_aliases=(),
    varieties=VARIETIES,
    data=DATA,
    recognizers=(SHARED["lexicon"], Telephone(declines=True), SHARED["date_numeric"], Clock(), Telephone(),
                 SHARED["money"], NamedEuroAmount(),
                 SHARED["kept_money"], SHARED["percent"], SHARED["measure"], SHARED["expression"], SHARED["fraction"],
                 SHARED["range"], Ordinal(), SHARED["roman"], CountedAbbreviation(), Abbreviation(), SHARED["decimal"],
                 SHARED["cardinal"]),
    verbalizers={
        Form.LEXICON: speak_lexicon, Form.DATE: speak_date, Form.TIME: speak_time,
        Form.TELEPHONE: speak_telephone, Form.MONEY: speak_money, Form.PERCENT: speak_percent,
        Form.MEASURE: speak_measure, Form.EXPRESSION: speak_expression, Form.FRACTION: speak_fraction,
        Form.RANGE: speak_range, Form.ORDINAL: speak_ordinal, Form.ROMAN: speak_roman,
        Form.ABBREVIATION: speak_abbreviation,
        Form.DECIMAL: speak_decimal, Form.CARDINAL: speak_cardinal,
    },
    writers=("numtag", parsers.DATES),
    spellers={Form.CARDINAL: SPELLER, Form.ORDINAL: SPELLER, Form.DECIMAL: SPELLER, Form.FRACTION: SPELLER},
    attach=drop_affixes,  # the one suffix, the time symbol `h`, is a word of the time reading
    genders=frozenset({M, F}),
    default_gender=M,
    animacies=frozenset(),
    noun_classes=frozenset(),
    numeral_systems=frozenset(),
    context_words=True,
    options={
        "date_order": frozenset({"DMY", "MDY", "YMD"}),
        "clock": frozenset({"24h"}),
        "minute_style": frozenset({"number", "phrase"}),
        "decimal_mark": frozenset({",", "."}),
        "scale": frozenset({"long"}),
        "default_gender": frozenset({"masculine", "feminine"}),
        "phone_regions": frozenset(PHONE_PLANS),
    },
    not_applicable=frozenset({"register"}) | frozenset(READING_OPTIONS),
)
