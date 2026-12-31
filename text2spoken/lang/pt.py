"""Portuguese: pt-PT, the default variety, and pt-BR. Every other `pt-*` tag reads the variety that
`linguatag.closest_lang` gives it, so `pt-AO` and `pt-MZ` read pt-PT.

The module reads cardinals, ordinals, decimals, fractions, ranges, dates, clock times, money, units,
Roman numerals, e-mail and web addresses, runs of capital letters, titles and symbols. Number words
come from numtag and dates from chronologia, both read with the variety tag; unit and currency names come
from CLDR 49. pt-PT follows the official norm: the long scale, "dezanove", "catorze" and lowercase month
names. pt-BR reads "quatorze" and the short scale.

The gender of a number comes from a determiner right before it, else from the noun that it counts (tables,
the tugalex lexicon and the endings of `gender_suffixes`), else from `default_gender`.

The rules and their sources are in docs/languages/pt.md.
"""
from __future__ import annotations

import json
import re
import string
from bisect import bisect_left, bisect_right
from collections.abc import Callable, Iterable, Iterator, Sequence
from dataclasses import dataclass, replace
from functools import cache, lru_cache
from importlib.resources import files

from text2spoken.core import parsers
from text2spoken.core.color import speak_color
from text2spoken.core.currencies import currency_name, currency_table
from text2spoken.core.dates import is_valid
from text2spoken.core.electronic import speak_electronic
from text2spoken.core.language import LanguageSpec, Request, Variety, drop_affixes, lexicon_entries, plural_category
from text2spoken.core.letters import Letters, capital_clauses, speak_letters
from text2spoken.core.numbers import SIGNS, Number, number_marks, written_amount
from text2spoken.core.recognizers import Abbreviation as CoreAbbreviation
from text2spoken.core.recognizers import Cardinal as CoreCardinal
from text2spoken.core.recognizers import Decimal as CoreDecimal
from text2spoken.core.recognizers import Measure as CoreMeasure
from text2spoken.core.recognizers import Money as CoreMoney
from text2spoken.core.recognizers import (GAPS, PHONE_PLANS, SHARED, Telephone, TimeClock, amount_words,
                                          digit_run_matches, numbers_in, signed, speak_decimal, speak_expression,
                                          speak_lexicon, speak_percent, speak_telephone)
from text2spoken.core.recognizers import speak_fraction as core_speak_fraction
from text2spoken.core.spans import (Features, Span, SpanContext, Word, clause_breaks, clause_window,
                                    context_words)
from text2spoken.core.spellers import NumtagSpeller, bounded_integer, spell_digits
from text2spoken.core.symbols import speak_emoji, speak_symbol
from text2spoken.core.times import clock_fields, day_hour
from text2spoken.core.tokens import Token, digit_script, fold_digits, is_bounded, is_word_char, one_digit_set
from text2spoken.core.units import cldr_data, joined_table, unit_reading, unit_table
from text2spoken.errors import DeclinedReading
from text2spoken.lang import _pt_electronic
from text2spoken.lang._pt_data import (BIBLE_BOOKS, FUNCTION_WORDS, GENDER_SUFFIXES, NOUN_GENDER)
from text2spoken.params import FrozenMap, Form, GrammaticalGender, READING_OPTIONS, freeze

MASCULINE, FEMININE = GrammaticalGender.MASCULINE, GrammaticalGender.FEMININE
MONTHS = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro",
          "novembro", "dezembro"]
_MONTH = "(" + "|".join(f"[{m[0]}{m[0].upper()}]{m[1:]}" for m in MONTHS) + ")"

DATA = freeze({
    **_pt_electronic.ELECTRONIC,
    "number_marks": {"Latn": [{"decimal": ",.", "group": "."}, {"decimal": ".", "group": ","}]},
    "decimal_word": "vírgula",
    "point_word": "ponto",
    "point_version_words": ["versão", "atualização", "v"],
    "point_section_words": ["artigo", "art.", "cláusula", "secção", "seção", "capítulo", "cap.", "alínea", "ponto",
                            "figura", "fig.", "gráfico", "tabela", "quadro", "anexo", "item", "itens", "subitem",
                            "subitens", "n.º", "nº", "rcl"],
    "bible_books": BIBLE_BOOKS,
    "sign_words": {"-": "menos", "+": "mais"},
    "digit_words": ["zero", "um", "dois", "três", "quatro", "cinco", "seis", "sete", "oito", "nove"],
    "leads": {"#": "número", "-": ""},
    "range_word": "a",
    "range_marks": ["-", "–"],
    "clock_marks": [{"mark": ":", "seconds": False, "needs": "evidence"},
                    {"mark": "h", "seconds": False, "needs": "none", "closes_hour": True}],
    "time_words": ["às", "as", "à", "pelas", "das", "até", "desde", "são", "é", "começa", "começam", "termina",
                   "terminam", "abre", "fecha", "parte", "chega", "chegam", "sai"],
    "point_time_words": ["às", "das", "pelas"],
    "point_one_words": ["à"],
    "point_article_prepositions": {"as": ["até", "desde", "após", "para", "entre"]},
    "amount_words": ["vezes", "valores", "pp.", "p.p."],
    "plural_time_verbs": {"são": "é"},
    "singular_time_verbs": {"é": "são"},
    "time_verb_adverbs": ["já", "agora", "ainda"],
    "plural_verb_openers": ["já", "agora", "ainda", "não", "hoje", "então"],
    "article_time_verbs": ["começa", "começam", "termina", "terminam", "abre", "fecha", "parte", "chega", "chegam",
                           "sai"],
    "time_suffixes": ["h"],
    "time_units": {"h": {"one": "hora", "other": "horas"}},
    "time_contractions": {"às": {"0": "à", "1": "à", "12": "ao"}, "à": {"0": "à", "1": "à", "12": "ao"},
                          "as": {"0": "a", "1": "a", "12": "o"}, "das": {"0": "da", "1": "da", "12": "do"},
                          "da": {"0": "da", "1": "da", "12": "do"}, "pelas": {"0": "pela", "1": "pela", "12": "pelo"}},
    "time_article_prepositions": {"as": ["entre", "desde", "após", "até", "para", "sobre", "contra", "sem"]},
    "range_articles": {"da": {"one": "à", "other": "às"}, "das": {"one": "à", "other": "às"}},
    "day_periods": {"am": ["a.m."], "pm": ["p.m."]},
    "dimension_marks": ["x", "×"],
    "dimension_word": "por",
    "operators": {"+": "mais", "−": "menos", "×": "vezes", "=": "igual a"},
    "months": MONTHS,
    "currencies": {
        "EUR": {"minor": {"one": "cêntimo", "other": "cêntimos"}},
        "BRL": {"one": "real", "other": "reais", "minor": {"one": "centavo", "other": "centavos"}},
        "USD": {"symbols": ["$"], "one": "dólar", "other": "dólares", "minor": {"one": "cêntimo", "other": "cêntimos"}},
        "GBP": {"one": "libra", "other": "libras"},
        "JPY": {"symbols": ["¥"], "one": "iene", "other": "ienes"},
        "UAH": {"one": "hryvnia ucraniana", "other": "hryvnias ucranianas"},
    },
    "currency_symbols": ["EUR", "USD", "BRL", "GBP", "JPY", "CHF"],
    "symbol_names": {"§": "parágrafo"},
    "scales": {"mil": "mil", "milhão": "milhão de", "milhões": "milhões de", "bilhão": "bilhão de",
               "bilhões": "bilhões de", "bilião": "bilião de", "biliões": "biliões de",
               "trilhão": "trilhão de", "trilhões": "trilhões de", "trilião": "trilião de",
               "triliões": "triliões de"},
    "symbols_before_only": ["$"],
    "percent": {"signs": ["%"], "position": "after", "word": "por cento"},
    "fraction_denominators": ("1000",),
    "label_nouns": ["página", "folha", "casa", "apartamento", "quarto", "cabine", "poltrona", "sala", "porta",
                    "figura", "fig", "tabela", "linha", "fila", "lugar", "número"],
    "plural_labels": {"a páginas": "feminine", "a folhas": "feminine"},
    "year_words": ["em", "desde", "até", "de"],
    "hour_periods": ["manhã", "tarde", "noite", "madrugada"],
    "number_links": ["vezes", "vírgula"],
    "letter_label_nouns": ["vitamina", "grupo", "classe"],
    "honorific_refusing_next": ["a", "as", "o", "os"],
    "mixed_word": "e",
    "mixed_half": {"feminine": "meia", "other": "meio"},
    "half_noun": "metade",
    "half_of_words": ["de", "do", "da", "dos", "das"],
    "unit_symbols": ["kg", "g", "mg", "km", "m", "cm", "mm", "l", "ml", "cl", "cL", "dl", "dL", "h", "min", "s",
                     "W", "V", "A", "Hz", "MHz", "GHz", "MB", "GB", "TB", "pol."],
    "unit_aliases": {"KB": "kB", "pol": "pol.", '"': "pol.", "″": "pol."},
    "extra_units": {
        "Wh": {"names": {"one": "{0} watt-hora", "other": "{0} watts-hora"}, "gender": "masculine"},
        "mAh": {"names": {"one": "{0} miliampere-hora", "other": "{0} miliamperes-hora"}, "gender": "masculine"},
        "kbps": {"names": {"one": "{0} kilobit por segundo", "other": "{0} kilobits por segundo"},
                 "gender": "masculine"},
        "Mbps": {"names": {"one": "{0} megabit por segundo", "other": "{0} megabits por segundo"},
                 "gender": "masculine"},
        "Gbps": {"names": {"one": "{0} gigabit por segundo", "other": "{0} gigabits por segundo"},
                 "gender": "masculine"},
    },
    "single_letter_units": ["A", "V", "W"],
    "single_letter_word_units": ["A"],
    "unit_letter_labels": ["nota", "turma", "bloco", "sala", "página", "pág.", "folha", "quarto", "apartamento",
                           "apto.", "andar", "piso", "lote", "casa", "porta", "número", "n.º", "nº", "fila", "lugar",
                           "cabine", "grupo", "classe", "tipo", "categoria", "nível", "fase", "módulo", "zona",
                           "secção", "seção", "setor", "sector", "vitamina", "série", "voo", "linha", "via", "versão",
                           "modelo", "edifício", "torre", "entrada", "plataforma", "cais", "loja", "banca", "mesa",
                           "questão", "pergunta", "alínea", "artigo", "anexo", "ponto", "tamanho", "exame", "opção",
                           "resposta", "respostas", "item", "terminal", "portão"],
    "electric_words": ["carregador", "carregadores", "bateria", "baterias", "pilha", "pilhas", "fonte", "fontes",
                       "adaptador", "adaptadores", "transformador", "transformadores", "tensão", "tensões",
                       "voltagem", "corrente", "correntes", "amperagem", "alimentação", "tomada", "tomadas",
                       "fusível", "fusíveis", "disjuntor", "disjuntores", "cabo", "cabos", "motor", "motores",
                       "lâmpada", "lâmpadas", "led", "leds", "inversor", "inversores", "circuito", "circuitos",
                       "consumo", "elétrico", "elétrica", "elétricos", "elétricas", "usb", "powerbank",
                       "alternador", "gerador", "geradores"],
    "street_words": ["rua", "r.", "avenida", "av.", "travessa", "tv.", "praça", "praceta", "estrada",
                     "alameda", "calçada", "beco", "rodovia", "rod.", "viela"],
    "line_power_symbols": ["km", "m", "cm", "mm"],
    "unjoined_symbols": ["ML"],
    "spaced_unit_symbols": ["s"],
    "decimal_unit_symbols": ["L"],
    "phone_words": ["telefone", "tel", "telemóvel", "telemóveis", "ligue", "ligar", "liga", "telefona", "fax",
                    "contacto", "contato", "celular"],
    "short_codes": ["112", "190", "192", "193", "199"],
    "list_links": ["e", "ou"],
    "phone_shapes": [],
    "phone_unit_shapes": ["[29][0-9]{2} [0-9]{3} [0-9]{3}"],
    "phone_kept_shapes": ["[1-9][0-9]{0,2}(?: [0-9]{3})+"],
    "no_phone_shapes": ["(?:1[0-9]{3}|20[0-9]{2})-(?:1[0-9]{3}|20[0-9]{2})"],
    "function_words": FUNCTION_WORDS,
    "color_words": ["cor", "cores"],
    "colors": {"000000": "preto", "0000ff": "azul", "008000": "verde", "ff0000": "vermelho", "ffff00": "amarelo",
               "ffffff": "branco"},
    "titles": {"Sr.": "Senhor", "Sra.": "Senhora", "Sr.ª": "Senhora", "Dr.": "Doutor", "Dra.": "Doutora",
               "Dr.ª": "Doutora", "D.ª": "Dona", "Prof.": "Professor", "Eng.": "Engenheiro",
               "Srs.": "Senhores", "Sras.": "Senhoras", "Sr.as": "Senhoras", "Eng.ª": "Engenheira",
               "Prof.ª": "Professora", "Ex.mo": "Excelentíssimo", "Ex.ma": "Excelentíssima",
               "Ex.mos": "Excelentíssimos", "Ex.mas": "Excelentíssimas", "Exmo.": "Excelentíssimo",
               "Exma.": "Excelentíssima", "Exmos.": "Excelentíssimos", "Exmas.": "Excelentíssimas"},
    "abbreviations_any_case": ["sr.", "sra.", "dr.", "dra.", "prof.", "eng."],
    "title_determiners": {
        "Sr.": ["o", "ao", "do", "no", "pelo", "um", "num", "dum"],
        "Sra.": ["a", "à", "da", "na", "pela", "uma", "numa", "duma"],
        "Sr.ª": ["a", "à", "da", "na", "pela", "uma", "numa", "duma"],
        "Srs.": ["os", "aos", "dos", "nos", "pelos", "uns", "nuns", "duns"],
        "Sras.": ["as", "às", "das", "nas", "pelas", "umas", "numas", "dumas"],
        "Sr.as": ["as", "às", "das", "nas", "pelas", "umas", "numas", "dumas"],
    },
    "honorific_before_name": {"D.": {"masculine": "Dom", "feminine": "Dona"}},
    "honorific_agreeing_titles": {"sr.": "masculine", "senhor": "masculine", "sra.": "feminine", "senhora": "feminine",
                                  "sr.ª": "feminine", "srª": "feminine"},
    "address_forms": {"V. Ex.ª": "Vossa Excelência", "V. Exa.": "Vossa Excelência",
                      "VV. Ex.as": "Vossas Excelências", "V. Exas.": "Vossas Excelências",
                      "S. Ex.ª": "Sua Excelência", "SS. Ex.as": "Suas Excelências", "SS. Exas.": "Suas Excelências"},
    "capital_abbreviations": {"R.": "Rua", "vs.": "versus"},
    "road_leads": ["endereço:", "end.:", "end:", "local:", "morada:", "localização:", "sede:", "logradouro:"],
    "abbreviations": {"Lx.": "Lisboa", "Av.": "Avenida", "av.": "avenida", "etc.": "et cetera", "Lda.": "limitada",
                      "Ltda.": "limitada", "S.A.": "ésse á"},
    "digit_labels": {"2D": "dois dê", "3D": "três dê", "4D": "quatro dê", "3G": "três gê", "4G": "quatro gê",
                     "5G": "cinco gê", "4K": "quatro capa", "8K": "oito capa"},
    "sentence_final": ["etc.", "Lda.", "Ltda.", "S.A.", "Lx."],
    "number_abbreviations": {"n.º": "número", "N.º": "Número", "tel.": "telefone", "Tel.": "Telefone",
                             "n.os": "números", "N.os": "Números", "cap.": "capítulo", "Cap.": "capítulo",
                             "pág.": "página", "Pág.": "página", "séc.": "século", "Séc.": "século"},
    "ordinal_marks": {"º": "masculine", "ª": "feminine"},
    "roman_masculine_names": ["Lula", "Nicholas", "Godzilla"],
    "regnal_titles": ["D", "D.ª", "Dom", "Dona", "rei", "rainha", "papa", "imperador", "imperatriz", "príncipe",
                      "princesa", "infante", "infanta"],
    "century_words": ["século", "séculos"],
    "roman_ordinal_limit": 10,
    "roman_nouns": {"classe": "feminine", "capítulo": "masculine", "volume": "masculine", "tomo": "masculine",
                    "artigo": "masculine", "cláusula": "feminine", "parte": "feminine", "livro": "masculine",
                    "título": "masculine", "secção": "feminine", "seção": "feminine", "canto": "masculine",
                    "ato": "masculine", "acto": "masculine", "cena": "feminine", "fase": "feminine",
                    "grupo": "masculine", "nível": "masculine", "categoria": "feminine", "guerra mundial": "feminine"},
    "roman_words": ["CC", "CD", "CDI", "CDL", "CI", "CL", "CM", "CML", "CV", "DC", "DL", "MC", "MCI", "MD", "MDC",
                    "MI", "MIX", "ML", "MM", "MV", "MX", "XL"],
    "roman_letter_nouns": ["capítulo", "volume", "tomo", "livro", "parte", "ato", "acto", "cena", "título", "artigo",
                           "secção", "seção", "canto", "cláusula"],
    "determiners": {"as": "feminine", "das": "feminine", "nas": "feminine", "pelas": "feminine", "às": "feminine",
                    "à": "feminine", "os": "masculine", "dos": "masculine", "nos": "masculine", "pelos": "masculine",
                    "destas": "feminine", "dessas": "feminine", "daquelas": "feminine", "destes": "masculine",
                    "desses": "masculine", "daqueles": "masculine", "outra": "feminine", "outras": "feminine",
                    "outro": "masculine", "outros": "masculine"},
    "noun_gender": NOUN_GENDER,
    "compound_noun_gender": {"capital social": "masculine", "capitais sociais": "masculine",
                             "capital de risco": "masculine", "capitais de risco": "masculine",
                             "capital de giro": "masculine", "capitais de giro": "masculine"},
    "currency_noun_gender": {"taka": "masculine", "takas": "masculine", "córdoba": "masculine",
                             "córdobas": "masculine"},
    "gender_suffixes": GENDER_SUFFIXES,
    "symbols": {"%": "percent", "€": "money", "$": "money", "°": "measure", "×": "measure"},
    "letter_names": {**_pt_electronic.ELECTRONIC["letter_names"], "ç": "cê cedilhado"},
    "letter_words": ["A", "E", "O", "À", "É", "DA", "DO", "AO", "NO", "NA", "OS", "AS", "ÀS", "UM", "EM", "DE", "SE",
                     "OU", "EU", "TU", "ME", "TE", "LHE", "VI", "LI"],
    "letter_vowels": [*"aeiouáéíóúâêôàãõ"],
    "letter_onsets": [*"bcçdfghjlmnpqrstvxz", "ch", "lh", "nh",
                      *(first + second for first in "pbcgtdfv" for second in "lr")],
    "letter_codas": [*"lrszxmn", "ns"],
    "letter_free_consonants": [*"bcçdfgjklmnpqrstvwxz"],
    "letter_runs": {"EUA": "letters", "APPO": "letters", "OCDE": "letters", "ANS": "letters", "ONS": "letters"},
    "patterns": {
        "date_named": "([0-9][0-9]?) de " + _MONTH + "(?: de ([0-9][0-9][0-9][0-9]))?",
        "expression": "[-−+]?[0-9]+(?: ?[+−×=] ?[-−+]*[0-9]+)+",
    },
})

DEFAULTS = {"date_order": "DMY", "clock": "24h", "minute_style": "number", "decimal_mark": ","}

VARIETIES = (
    Variety("pt-PT", freeze({"defaults": {**DEFAULTS, "scale": "long"},
                             "space_group_money": True,
                             "space_group_count": True,
                             "colors": {"808080": "cinzento"},
                             **_pt_electronic.VARIETIES["pt-PT"]})),
    Variety("pt-BR", freeze({
        "defaults": {**DEFAULTS, "scale": "short"},
        "space_group_money": True,
        **_pt_electronic.VARIETIES["pt-BR"],
        "roman_noun_ordinal_limits": {"artigo": 9},
        "titles": {"Profa.": "Professora"},
        "label_abbreviations": {"Apto.": "apartamento"},
        "digit_labels": {"4K": "quatro cá", "8K": "oito cá"},
        "colors": {"808080": "cinza"},
        "currencies": {"USD": {"minor": {"one": "centavo", "other": "centavos"}}},
    })),
)

_SCALE_WORD = re.compile("[a-z]+(?:ão|ões)")
_INITIAL = re.compile("[A-ZÀ-Ý]\\.")
_READS_IN_ONE = re.compile("(?:1|[XLC]I)$")
"""A number whose reading can end in `um` or `uma`, which is an article of `title_determiners` on a second pass."""


def at_variety(request: Request) -> Request:
    """The request with the tag of its variety, so that `pt-US`, which reads pt-BR, gets the Brazilian words and
    plural rules, and `pt-AO` gets those of pt-PT."""
    return request if request.tag == request.variety.tag else replace(request, tag=request.variety.tag)


class PortugueseSpeller:
    """numtag, read with the variety tag and the gender of the noun."""

    def __init__(self):
        self.numtag = NumtagSpeller({MASCULINE: "masculine", FEMININE: "feminine"})

    def cardinal(self, digits: str, features: Features, request: Request) -> str:
        gender = FEMININE if features.gender is FEMININE else MASCULINE
        return self.numtag.cardinal(digits, Features(gender=gender), at_variety(request))

    def ordinal(self, digits: str, features: Features, request: Request) -> str:
        """From 2000 up, the first element is a cardinal: `2022.º` reads `dois milésimo vigésimo segundo` (Teyssier,
        Manual de Língua Portuguesa, p. 183)."""
        gender = FEMININE if features.gender is FEMININE else MASCULINE
        return self.numtag.ordinal(digits, Features(gender=gender), at_variety(request))

    def decimal(self, integer: str, fraction: str, features: Features, request: Request) -> str:
        """The decimals as one number with their written zeros: `1,80` reads "um vírgula oitenta" and `1,05` "um
        vírgula zero cinco". A decimal part of zeros only reads one `zero`: `1,00` reads "um vírgula zero"."""
        if fraction.strip("0"):
            return self.numtag.decimal(integer, fraction, Features(), at_variety(request))
        return " ".join([self.cardinal(integer or "0", Features(), request), request.data["decimal_word"],
                         request.data["digit_words"][0]])

    def decimal_part(self, fraction: str, request: Request) -> str:
        """The digits after the decimal mark: each leading zero as `zero`, and the rest as a cardinal."""
        rest = fraction.lstrip("0")
        zeros = [request.data["digit_words"][0]] * (len(fraction) - len(rest))
        return " ".join([*zeros, self.cardinal(rest, Features(), request)] if rest else zeros)

    def fraction(self, numerator: str, denominator: str, features: Features, request: Request) -> str:
        """`um meio`, `três quartos`, `dois onze avos`, and the one-word ordinal where the denominator has one:
        `três vigésimos`, `sete milésimos` (Ciberdúvidas 3242, 11493, 35323). A field with a leading zero, as in
        `01/02`, may be a day and a month, so the fraction stays as written."""
        if numerator.startswith("0") or denominator.startswith("0"):
            raise DeclinedReading("a fraction with a leading zero may be a day and a month")
        return self.numtag.fraction(numerator, denominator, Features(), at_variety(request))


SPELLER = PortugueseSpeller()


def _cardinal(digits: str, request: Request, gender: GrammaticalGender | None = None) -> str:
    return SPELLER.cardinal(digits, Features(gender=gender), request)


def _plural(request: Request, written: str) -> str:
    return plural_category(at_variety(request), written)


def _counted(forms: FrozenMap, request: Request, written: str) -> str:
    """The word of `forms` for the plural category of the written number: `hora` or `horas`."""
    return forms.get(_plural(request, written), forms["other"])


_PARTITIVES = ("das", "dos", "destas", "destes", "dessas", "desses", "daquelas", "daqueles")


def _listed_gender(word: str, data: FrozenMap) -> str | None:
    """The gender that the tables name: `currency_noun_gender` for the word as written, then `noun_gender` for the
    word or its lower case. A currency noun matches only in lower case, because the word with a capital is a proper
    noun, as the city Córdoba is."""
    return data["currency_noun_gender"].get(word) or data["noun_gender"].get(word) \
        or data["noun_gender"].get(word.lower())


def _compound_gender(after: Sequence[str], data: FrozenMap) -> GrammaticalGender | None:
    """The gender that `compound_noun_gender` gives the longest compound of three or two words at the start of
    `after`, in lower case."""
    words = [word.lower() for word in after[:3]]
    for size in (3, 2):
        entry = data["compound_noun_gender"].get(" ".join(words[:size])) if len(words) >= size else None
        if entry is not None:
            return GrammaticalGender(entry)
    return None


def _caller_gender(word: str, request: Request) -> GrammaticalGender | None:
    """The gender that the `noun_gender` parameter gives the word as written or its lower case."""
    caller = lexicon_entries(request.tag, request.params.noun_gender)
    return (caller.get(word) or caller.get(word.lower())) if caller else None


_LEXICON_GENDERS = {"m": MASCULINE, "f": FEMININE}


@cache
def _tugalex_noun_gender() -> Callable[[str], str | None] | None:
    """`TugaLexicon.get_noun_gender` of the `pt` extra, or None when `tugalex` is not installed. The first call
    imports it, and the answer stays for the process. A missing dependency of `tugalex` raises."""
    try:
        from tugalex import TugaLexicon
    except ModuleNotFoundError as error:
        if error.name != "tugalex":
            raise
        return None
    return TugaLexicon.get_noun_gender


@lru_cache(maxsize=4096)
def _lexicon_gender(word: str) -> GrammaticalGender | None:
    """The gender that `tugalex` gives the noun: masculine or feminine. A noun of both genders (`mf`) and an unknown
    word give None, so that the tables of this file decide."""
    lookup = _tugalex_noun_gender()
    return _LEXICON_GENDERS.get(lookup(word)) if lookup else None


def _gender_of(word: str, request: Request, lexicon: bool = True) -> GrammaticalGender | None:
    """The gender of a noun or a given name: `currency_noun_gender` for the word as written, then the `noun_gender`
    parameter for the word or its lower case, then the `noun_gender` table, then `tugalex` when installed and
    `lexicon` is true, then the endings of `gender_suffixes`. The lexicon lists a verb form that is also a noun, as
    `são` is "saint", so a probe for a noun after a number passes `lexicon=False`."""
    data = request.data
    if word.lower() in data["function_words"]:
        return None
    currency = data["currency_noun_gender"].get(word)
    if currency is not None:
        return GrammaticalGender(currency)
    given = _caller_gender(word, request)
    if given is not None:
        return given
    entry = _listed_gender(word, data)
    if entry is not None:
        return GrammaticalGender(entry)
    listed = _lexicon_gender(word) if lexicon else None
    if listed is not None:
        return listed
    for suffix, gender in data["gender_suffixes"]:
        if word.lower().endswith(suffix):
            return GrammaticalGender(gender)
    return None


_UNCOUNTED = ("year", "list", "reference", "label")


def _label_role(context: SpanContext) -> str | None:
    """`label` for a number after a noun of `label_nouns` or `roman_letter_nouns`, which names an item. The number
    counts the noun after it only when that noun is a plural, as `semanas` in `em casa 2 semanas`, and not a word of
    `function_words`, `label_nouns` or `roman_letter_nouns`. A number after `a páginas` or `a folhas` agrees with that
    noun (the module docstring gives the sources)."""
    data = context.request.data
    before = [word.lower() for word in context.before]
    if before and before[-1] in (*data["label_nouns"], *data["roman_letter_nouns"]):
        following = [word.lower() for word in context.after]
        if not following or not following[0].endswith("s") or following[0] in data["function_words"] \
                or following[0] in (*data["label_nouns"], *data["roman_letter_nouns"]):
            return "label"
    return None


def _counted_gender(context: SpanContext, role: str | None = None, one: bool = False,
                    run: int = 0) -> GrammaticalGender:
    """The gender of the noun that the number counts, or of the noun that the text leaves out.

    A number before `da tarde` and the other words of `hour_periods` counts the hours that the text leaves out. A
    number before a word of `number_links` and a second number reads in the masculine, unless a noun that the number
    counts follows the second number, and then `vezes` is the feminine noun that the number counts.

    A written `mil` after the number is not the noun: `mil` has two genders (Priberam, "mil": "quantificador
    numeral cardinal de dois géneros"), so `2 mil pessoas` takes the gender of `pessoas`, as `2000 pessoas` does. A
    partitive `das`, `dos` or a plural contraction of `de` and a demonstrative right after the number gives the
    gender, as in `1 das casas` and `2 destas maçãs`.

    A determiner of `determiners` right before the number comes first, then the gender of the noun (`_gender_of`),
    else the default. A singular determiner right after a number above 1, as in `2 outra vez`, gives no noun. After 1,
    the determiner opens the noun phrase that 1 counts and gives its gender, as in `1 outra casa`."""
    request = context.request
    data = request.data
    before = [word.lower() for word in context.before]
    if " ".join(before[-2:]) in data["plural_labels"]:
        return GrammaticalGender(data["plural_labels"][" ".join(before[-2:])])
    following = [word.lower() for word in context.after[:2]]
    if len(following) == 2 and following[0] == "da" and following[1] in data["hour_periods"]:
        return FEMININE
    if len(following) == 2 and following[0] in data["number_links"] and following[1].isdigit():
        third = context.after[2].lower() if len(context.after) > 2 else ""
        if not third or _gender_of(third, request, lexicon=False) is None:
            return MASCULINE
        # A noun that the number counts follows the second number, so `vezes` is the noun, not a factor.
    after = list(context.after)
    if after and after[0].lower() == "mil":
        after, run = after[1:], run - 1
    noun = after[0] if after else ""
    if noun.lower() in _PARTITIVES:
        return GrammaticalGender(data["determiners"][noun.lower()])
    determiner = data["determiners"].get(context.before[-1].lower()) \
        if context.before and role != "after_stop" else None
    # A singular determiner after the number opens its own noun phrase, as `outra vez` ("again"), so the number
    # counts no noun.
    singular_determiner = noun.lower() in data["determiners"] and not noun.lower().endswith("s")
    if singular_determiner and one:
        return GrammaticalGender(data["determiners"][noun.lower()])
    found = _compound_gender(after[:run], data) \
        or (_gender_of(noun, request) if noun and not singular_determiner else None)
    gender = (GrammaticalGender(determiner) if determiner else None) or found
    return gender or request.params.default_gender.get(LANGUAGE.code) or LANGUAGE.default_gender


def agreement(context: SpanContext, role: str | None = None, one: bool = False, run: int = 0) -> GrammaticalGender:
    """The gender of a number (design.md#design-5-6): the hint, then the masculine of a number that counts no noun,
    then the noun that it counts. The `role` is `year` or `list` when `Cardinal.find` found one (the module docstring
    gives the sources), and a number after a label noun has the role `label`."""
    if context.hint is not None and context.hint.gender is not None:
        return context.hint.gender
    if role not in _UNCOUNTED:
        role = _label_role(context) or role
    return MASCULINE if role in _UNCOUNTED else _counted_gender(context, role, one, run)


def speak_cardinal(span: Span, context: SpanContext) -> str:
    """A cardinal that agrees with its noun, with the sign and lead words of the data. A lead word of "" stands for
    a space. Digits with a leading zero, which only a lead admits, read one by one. A reading that ends in a scale
    word from `milhão` up takes `de` before the noun, because the scale word is a noun (Priberam, "milhão": "nome
    masculino"): `um milhão de pessoas`."""
    fields, request = span.fields, context.request
    digits = fields["digits"]
    if len(digits) > 1 and digits[0] == "0":
        after_mark = context.before and context.before[-1].lower() == request.data["decimal_word"]
        words = SPELLER.decimal_part(digits, request) if after_mark else spell_digits(digits, request)
    else:
        role = request.memo.get(_ROLES, {}).get(span.start)
        counted = request.memo.get(_SCALED_NOUNS, {}).get(span.start)
        run = 0 if counted else request.memo.get(_WORD_RUNS, {}).get(span.start, 0)
        words = _cardinal(digits, request, agreement(replace(context, after=(counted,)) if counted else context, role,
                                                         digits == "1", run))
        _check_pair(digits, context, role == "after_phone")
        if _SCALE_WORD.fullmatch(words.split()[-1]) and context.after \
                and context.after[0].lower() not in request.data["function_words"]:
            words += " de"
    words = signed(words, fields["sign"], request)
    if fields["lead"]:
        lead = request.data["leads"][fields["lead"]]
        words = f"{lead} {words}" if lead else f" {words}"
    return words


def _pair_digits(token: str, request: Request) -> str | None:
    """The digits of `token` when it is a number: all digits, or digits with the group mark of the variety between
    groups, as `10.000` and `400.000`. None when the token is no number. The group marks come from `number_marks`."""
    if token.isdigit():
        return token
    for _, _, group in number_marks(request.data, request.params.decimal_mark):
        if group and group in token and token.replace(group, "").isdigit():
            return token.replace(group, "")
    return None


def _first_of_pair_differs(digits: str, before: Sequence[str], after: Sequence[str], context: SpanContext) -> bool:
    """Whether the number `digits`, which `before` and `after` surround, is the first of a pair that a link word of
    `list_links` or the `range_word`, written as in the data, joins to a second number, as `1` in `de 1 a 3
    semanas`, and the noun after the second number gives it another reading. The far reading is computed only when a
    noun comes right after the second number: a word of `function_words`, a conjunction or a punctuation mark ends
    the pair, and then the pair does not decline."""
    request = context.request
    data = request.data
    if len(after) < 3 or _pair_digits(after[1], request) is None \
            or after[0] not in (*data["list_links"], data["range_word"]):
        return False
    if after[2].lower() in data["function_words"]:
        return False
    near = agreement(replace(context, before=tuple(before), after=tuple(after)))
    far = agreement(replace(context, before=(*before, digits, after[0]), after=tuple(after[2:])))
    return _cardinal(digits, context.request, near) != _cardinal(digits, context.request, far)


def _check_pair(digits: str, context: SpanContext, after_phone: bool = False) -> None:
    """Decline both numbers of a pair such as `de 1 a 3 semanas` or `entre 1 e 2 semanas` when the noun after the
    second number gives the first number another gender. No source gives the gender of the first number, so the
    pair stays as written. The second number declines too, so a second pass leaves the text unchanged. A number
    `after_phone` is no second number: the phone number before it reads digit by digit, so a second pass sees words
    there."""
    if context.hint is not None:
        return
    before, after = context.before, context.after
    first = _first_of_pair_differs(digits, before, after, context)
    if not first and not after_phone and len(before) > 1:
        second = _pair_digits(before[-2], context.request)
        if second is not None:
            first = _first_of_pair_differs(second, before[:-2], (before[-1], digits, *after), context)
    if first:
        raise DeclinedReading("the noun after the second number of the pair may give the first another gender")


def speak_ordinal(span: Span, context: SpanContext) -> str:
    """`1.º` and `1.ª`: the indicator gives the gender."""
    marker = span.fields["marker"][-1]
    gender = GrammaticalGender(context.request.data["ordinal_marks"][marker])
    return SPELLER.ordinal(span.fields["digits"], Features(gender=gender), context.request)


def _range_word(before: Sequence[str], high: str, request: Request) -> str:
    """`às` or `à` after `das` or `da` names the end of a span of time with its article, as in `das cinco às seis
    horas`. With no article before the range, `a` stays (Ciberdúvidas 22241: "de cinco a seis horas")."""
    articles = request.data["range_articles"].get(before[-1].lower()) if before else None
    return _counted(articles, request, high) if articles is not None else request.data["range_word"]


_PARTICIPLE_ENDINGS = ("ado", "ada", "ido", "ida")


def speak_fraction(span: Span, context: SpanContext) -> str:
    """`1/2` before a noun is the adjective `meio` or `meia`, which agrees with the noun (Priberam, "meio": "Que
    indica a metade de um todo"; Ciberdúvidas 1102: "meio-dia e meia hora"), so `1/2 xícara` reads "meia xícara" and
    `1/2 dia` "meio dia". The noun is a singular word of known gender (`_gender_of`). A plural, a participle in
    -ado, -ada, -ido or -ida, a function word and a word of unknown gender leave the reading of the core, as does any
    other fraction. Before "de", "do", "da", "dos" or "das" it is the noun "metade" (Priberam, "metade": "cerca de
    metade da população foi afectada pelas cheias"; "caminhou até metade do percurso"), so `1/2 do total` reads
    "metade do total"."""
    fields, request = span.fields, context.request
    noun = context.after[0] if context.after else ""
    if (not fields["whole"] and not fields["sign"] and (fields["numerator"], fields["denominator"]) == ("1", "2")
            and noun.lower() in request.data["half_of_words"]):
        return request.data["half_noun"]
    singular = noun[:1].isalpha() and not noun.lower().endswith(("s", *_PARTICIPLE_ENDINGS))
    gender = _gender_of(noun, request) if singular else None
    if fields["whole"] or gender is None or (fields["numerator"], fields["denominator"]) != ("1", "2"):
        return core_speak_fraction(span, context)
    halves = request.data["mixed_half"]
    return signed(halves.get(gender.value, halves["other"]), fields["sign"], request)


def speak_range(span: Span, context: SpanContext) -> str:
    request = context.request
    gender = agreement(context)
    low, high = (_cardinal(span.fields[end], request, gender) for end in ("low", "high"))
    hours = request.data["time_units"]["h"].values()
    of_hours = bool(context.after) and context.after[0] in hours
    word = _range_word(context.before, span.fields["high"], request) if of_hours else request.data["range_word"]
    return f"{low} {word} {high}"


def speak_date(span: Span, context: SpanContext) -> str:
    fields = span.fields
    try:
        return parsers.spoken_date(context.request.variety.tag, day=fields["day"], month=fields["month"],
                                   year=fields["year"])
    except ValueError as error:
        raise DeclinedReading(f"chronologia reads no date {fields['day']}/{fields['month']}: {error}") from error


def _day_point(fields: FrozenMap) -> int | None:
    """0 or 12 for a whole hour that reads "meia-noite" or "meio-dia": a clock with no `h` and no seconds. A `prefix`
    of None marks a time whose word before it stays as written and agrees with plural hours, a word of
    `time_contractions` or a verb of `plural_time_verbs`, so its hour reads the 24-hour form. A written `a.m.` or
    `p.m.` gives the hour of the 24-hour clock (Priberam, "a.m.": "antes do meio-dia"; "p.m.": "depois do meio-dia")."""
    hour = day_hour(fields["hour"], fields["period"])
    whole = fields["minute"] == 0 and not fields["second"] and not fields["suffix"] and fields["prefix"] is not None
    return hour if whole and hour in (0, 12) else None


def _contracted_word(prefix: str, hour: int, request: Request) -> str:
    """The word of `prefix` with the article of the noun at `hour`, and the white space after it as written. The
    word keeps the case of its first letter: `às` gives `à`, and `Às`, `À` and `ÀS` give `Ao` before "meio-dia"."""
    word = prefix.rstrip()
    if not word:
        return prefix
    article = request.data["time_contractions"][word.lower()][str(hour)]
    if word[0].isupper():
        article = article.capitalize()
    return article + prefix[len(word):]


def speak_time(span: Span, context: SpanContext) -> str:
    """`catorze e trinta` for `14:30`, `vinte e uma horas` for `21:00`, and `meia-noite` for `0:00`. A time that writes
    the hour symbol `h` reads its units, so `17h30` reads `dezassete horas e trinta minutos` (Ciberdúvidas 14648;
    Ciberdúvidas, O nosso idioma, article 3267: "às onze horas e trinta minutos"), and its seconds (Ciberdúvidas 14586:
    "vinte horas, trinta minutos e vinte e quatro segundos"). The parser gives words with no comma, so `17 h 34 min 25
    s` reads `dezassete horas trinta e quatro minutos e vinte e cinco segundos`. A written zero second is not read."""
    fields = span.fields
    request = context.request
    tag = request.variety.tag
    hour, minute = day_hour(fields["hour"], fields["period"]), fields["minute"]
    try:
        if _day_point(fields) is not None:
            reading = parsers.spoken_time(tag, hour, clock="12h", period=True)
        elif fields["suffix"]:
            reading = parsers.spoken_time(tag, hour, minute, fields["second"] or None, style="units")
        else:
            reading = parsers.spoken_time(tag, hour, minute)
    except ValueError as error:
        raise DeclinedReading(f"chronologia reads no time {hour}:{minute:02}: {error}") from error
    prefix = fields["prefix"] or ""
    verb = prefix.rstrip()
    if verb.lower() in request.data["article_time_verbs"]:
        contracted = hour == 1 or _day_point(fields) is not None
        return prefix + (request.data["time_contractions"]["às"][str(hour)] if contracted else "às") + " " + reading
    singular = request.data["plural_time_verbs"].get(verb.lower())
    if singular is not None:
        singular = singular.capitalize() if verb[0].isupper() else singular
        return singular + prefix[len(verb):] + reading
    plural = request.data["singular_time_verbs"].get(verb.lower())
    if plural is not None:
        if hour != 1 and _day_point(fields) is None:
            plural = plural.capitalize() if verb[0].isupper() else plural
            prefix = plural + prefix[len(verb):]
        return prefix + reading
    return _contracted_word(prefix, hour, request) + reading


def _currency(currency: FrozenMap, category: str) -> str:
    """The name of a currency in a plural category, with a small first letter. A number of the category `many`, a
    scale word from `milhão` up, takes `de` before the name, as it does before a unit: `um milhão de euros`."""
    name = currency_name(currency, category)
    name = name[:1].lower() + name[1:]
    return f"de {name}" if category == "many" and "many" not in currency else name


def speak_money(span: Span, context: SpanContext) -> str:
    """One or two decimals are the minor unit, when the currency names one: `2,50 €` and `2,5 €` read `dois euros e
    cinquenta cêntimos` (Ciberdúvidas 25561). A scale word that the text writes reads before the plural name: `dois
    milhões de reais`. The number agrees with the first word of the currency name, so `2 £` reads `duas libras`;
    before a scale word from `milhão` up it stays masculine, and before `mil` it agrees with the name: `duas mil
    libras`. A scale word that the data gives with plural forms agrees with the amount, by the CLDR plural category:
    `um milhão`, `dois milhões`, `1,5 milhões`."""
    request = context.request
    fields = span.fields
    amount = FrozenMap({**fields["amount"], "sign": ""})
    currency = currency_table(request)[fields["currency"]]
    gender = _gender_of(_currency(currency, "one").split()[0], request)
    integer, fraction = amount["integer"] or "0", amount["fraction"]
    if fields["scale"]:
        scale = request.data["scales"][fields["scale"]]
        if isinstance(scale, FrozenMap):
            scale = _counted(scale, request, written_amount(amount))
        number = amount_words(amount, request, Features(gender=gender if fields["scale"] == "mil" else None))
        words = f"{number} {scale} {_currency(currency, 'other')}"
    elif len(fraction) in (1, 2) and "minor" in currency:
        major = f"{_cardinal(integer, request, gender)} {_currency(currency, _plural(request, integer))}"
        cents = str(int(fraction.ljust(2, "0")))
        minor = f"{_cardinal(cents, request)} {currency['minor'][_plural(request, cents)]}"
        if int(fraction) == 0:
            words = major
        else:
            words = minor if bounded_integer(integer) == 0 else f"{major} e {minor}"
    else:
        category = _plural(request, written_amount(amount))
        words = f"{amount_words(amount, request, Features(gender=gender))} {_currency(currency, category)}"
    return signed(words, fields["amount"]["sign"], request)


def speak_measure(span: Span, context: SpanContext) -> str:
    """The number agrees with the gender of the unit in CLDR: `2 h` reads `duas horas`. CLDR gives no gender for
    some units, such as `area-square-inch`, and then the unit name is the noun that the number counts, so `2 in²`
    reads `duas polegadas quadradas`. A number of the category `many`, a scale word from `milhão` up, takes `de`
    before the unit, as in `um milhão de quilogramas`."""
    request = context.request
    amounts = span.fields["amount"]
    amounts = amounts if isinstance(amounts, tuple) else (amounts,)
    category = _plural(request, written_amount(amounts[-1]))
    pattern, gender = unit_reading(request, span.fields["unit"], category)
    if gender is None:
        gender = _gender_of(pattern.replace("{0}", "").split()[0], request)
    else:
        gender = GrammaticalGender(gender)
    if category == "many":
        pattern = pattern.replace("{0}", "{0} de", 1)
    link = request.data["range_word" if span.fields["relation"] == "range" else "dimension_word"]
    features = Features(gender=gender)
    return pattern.replace("{0}", f" {link} ".join(amount_words(a, request, features) for a in amounts))


@cache
def _honorific_names() -> dict[str, frozenset[str]]:
    """The lists of `text2spoken/data/pt/honorific_names.json`, read on first use, because importing a language file
    reads no file (contract clause 12). `feminine` holds the names of the IRN list of admitted given names that
    only Femininos lists and that do not end in -a; `masculine_a` holds those that only Masculinos lists and that
    end in -a."""
    path = files("text2spoken") / "data" / "pt" / "honorific_names.json"
    names = json.loads(path.read_text(encoding="utf-8"))
    return {key: frozenset(names[key]) for key in ("feminine", "masculine_a")}


def _honorific_gender(name: str, request: Request) -> GrammaticalGender:
    """The gender of the name after `D.`: the `noun_gender` parameter, then the IRN lists, then the ending -a for
    feminine; any other name reads masculine. Noun endings do not apply to names."""
    caller = _caller_gender(name, request)
    if caller is not None:
        return caller
    lists = _honorific_names()
    word = name.lower()
    if word in lists["masculine_a"]:
        return MASCULINE
    if word in lists["feminine"] or word.endswith("a"):
        return FEMININE
    return MASCULINE


def speak_abbreviation(span: Span, context: SpanContext) -> str:
    """A title keeps the case of the written form: `Dr.` reads `Doutor`, and `dr.` reads `doutor`. `D.` reads `Dom`
    or `Dona` by the gender of the name after it (Priberam, "D.": "Abreviatura de dom e de dona")."""
    data = context.request.data
    key = span.fields["key"]
    honorific = data["honorific_before_name"].get(key)
    if honorific is not None:
        name = context.after[0] if context.after else ""
        return honorific[context.request.memo.get("pt_honorific_agrees", {}).get(span.start)
                         or str(_honorific_gender(name, context.request))]
    words = _abbreviation_words(key, data)
    if words is None:
        raise LookupError(f"no abbreviation {key!r} for {context.request.tag}")
    return words


def _abbreviation_words(key: str, data: FrozenMap) -> str | None:
    titles = {**data["titles"], **{k.lower(): v.lower() for k, v in data["titles"].items()
                                   if k.lower() in data["abbreviations_any_case"]}}
    for table in (titles, data["abbreviations"], data["number_abbreviations"], data.get("label_abbreviations", {}),
                  data["digit_labels"], data["address_forms"], data["capital_abbreviations"]):
        if table.get(key) is not None:
            return table[key]
    return None


def _as_read(text: str, end: int, tokens: Sequence[Token], request: Request) -> str:
    """`text[:end]` with the abbreviations near its end written as they read, so that a rule that looks at the word
    before a number sees the same word on both passes, as `Rua` for the `R.` of `R. XV`."""
    found = _read_abbreviations(text, tokens, request)
    head = text[:end]
    for start, stop, words in reversed(found[bisect_left(found, (end - 64,)):bisect_left(found, (end,))]):
        if stop <= end:
            head = head[:start] + words + head[stop:]
    return head


def _abbreviation_before(text: str, position: int, tokens: Sequence[Token], request: Request) -> str | None:
    """The reading of the abbreviation that only white space parts from `position`, if one reads there."""
    found = _read_abbreviations(text, tokens, request)
    index = bisect_left(found, (position,)) - 1
    if index < 0 or not text[found[index][1]:position].isspace():
        return None
    return found[index][2]


def _read_abbreviations(text: str, tokens: Sequence[Token], request: Request) -> list[tuple[int, int, str]]:
    """The start, the end and the reading of each abbreviation of the text that reads, in text order."""
    found = request.memo.get("pt_read_abbreviations")
    if found is None:
        found = request.memo["pt_read_abbreviations"] = sorted(
            (span.start, span.end, _abbreviation_words(span.fields["key"], request.data) + span.trail)
            for span in Abbreviation().find(text, tokens, request)
            if span.fields["key"] not in request.data["honorific_before_name"])
    return found


def speak_roman(span: Span, context: SpanContext) -> str:
    """Ordinal up to `roman_ordinal_limit` and cardinal after it (Ciberdúvidas 14167, for kings and popes; 12370, for
    centuries; 11716, for the parts of a work; Vitória, Bueno and Cunha, for pt-BR, as the module docstring quotes).
    After `século` or a noun of `roman_nouns`, the reading takes the gender of the noun and a small letter, and so does
    each numeral of a list that follows it, as in `séculos XI, XII e XIII`. After a title and its full stop, which ends
    the context words, it takes the gender of the title that the recognizer keeps in the memo of the request, and a
    capital. After a name, it agrees with the name and takes a capital, as the name does. Between a singular article and
    a common noun, it takes the gender of both, which the recognizer keeps in the memo of the request, and a capital
    when the noun has one."""
    request = context.request
    data = request.data
    value = str(span.fields["value"])
    before = context.before
    last = before[-1] if before else ""
    noun = request.memo.get("pt_roman_series", {}).get(span.start) or _roman_noun(before, data["roman_nouns"])
    noun_after = request.memo.get("pt_roman_before_noun", {}).get(span.start)
    if noun_after is not None:
        gender, capital = noun_after
    elif noun in data["century_words"] or last.lower() in data["century_words"]:
        gender, capital = MASCULINE, False
    elif noun is not None:
        gender = _caller_gender(noun, request) or GrammaticalGender(data["roman_nouns"][noun])
        capital = False
    elif not before:
        title = request.memo.get("pt_roman_titles", {}).get(span.start, "")
        gender, capital = _title_gender(title, request), True
    else:
        gender, capital = _name_gender(before, request), True
    if span.fields["role"] == "ordinal":
        words = SPELLER.ordinal(value, Features(gender=gender), request)
    else:
        words = _cardinal(value, request)
    return words[0].upper() + words[1:] if capital else words


TELEPHONE = Telephone()
"""The shared telephone recognizer. Two years that a dash joins have no phone shape (`no_phone_shapes`), so
`Os telemóveis de 2010-2020` reads a range."""


@dataclass(frozen=True)
class Clock(TimeClock):
    """The times of the core, and two Portuguese forms that it leaves. One is the unit symbols `h`, `min` and `s` around
    the digits, spaced or not: `17 h`, `17h30 min`, `17h30min`, `17:30 h` (Ciberdúvidas 14648: "17h30 min"; "Considero
    perfeitamente aceitável 17:30 h") and `17 h 34 min 25 s` (Ciberdúvidas, O nosso idioma, article 3267: "às 17 h 34
    min 25 s"). The other is two times that a range mark joins, as in `das 9h-17h` and `das 9:00-17:00`, where the
    second time takes the article of the first (Ciberdúvidas 22241: "das cinco às seis horas"). A chain of three times
    or more stays as written. A time that writes `h` keeps it in the `suffix` field, so it reads its units.

    Before "meia-noite", "meio-dia" or a time in the hour 1, which reads "uma", a word of `time_contractions` right
    before the time takes the article of that noun, when only white space stands between them. The span then starts
    at the word and holds the word and the white space in its `prefix` field, and the reading writes the contracted
    word: `às 0:00` reads `à meia-noite`. The time span that starts at the digits follows it, with a `prefix` of
    None. It reads when a lexicon entry claims the word first, and then the word stays as written and the time reads
    its 24-hour form: `às zero horas`. A word with two characters right before it that are no white space, as in
    `5(às 0:00`, gives only that span, because the span at the word would wait on the digit that the word touches
    (design.md#design-4-2). So does a character between the word and the time, such as the `§` of `às § 0:00`, so that
    the span claims no character that another form reads. So does a word of `time_article_prepositions` with no
    preposition of its list right before it, as in `Almoçamos as 12:00`. In a range, the range word of the first
    time takes the article: `das 9:00-12:00` reads `das nove horas ao meio-dia`. A time that reads its own hour
    unit, a whole hour or a time with `h`, claims a `h` or `horas` right after it, and a `hora` after `1:00`, with
    only spaces or tabs between, so that the word is read once: `16:00 horas` reads `dezasseis horas`."""

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        own = [*self._ranges(text, tokens, request), *self._marked(text, request)]
        words = context_words(tokens, request.memo)
        day_ends = []
        for match in re.finditer("24:00", text):
            start, end = match.span()
            joined = text[end:end + 1] in (":", ".", ",") and text[end + 1:end + 2].isdigit()
            before = clause_window(text, words, start, end, -1, limit=1)
            if is_bounded(text, start, end) and not joined and before \
                    and before[0].lower() in request.data["time_words"]:
                day_ends.append(replace(self._time(start, "24", "00", ""), end=end))
        for span in (*self._symbols(text, request), *day_ends):
            if not any(span.start < other.end and other.start < span.end for other in own):
                own.append(span)
        for span in super().find(text, tokens, request):
            if not any(span.start < other.end and other.start < span.end for other in own):
                own.append(self._with_symbol(span, text))
        yield from self._contracted(text, tokens, sorted(own, key=lambda span: span.start), request)

    @staticmethod
    def _contracted(text: str, tokens: Sequence[Token], spans: list[Span], request: Request) -> list[Span]:
        contractions = request.data["time_contractions"]
        words = context_words(tokens, request.memo)
        out: list[Span] = []
        books = request.data["bible_books"]
        for span in spans:
            after = bisect_left(words, span.end, key=lambda word: word.start)
            before = bisect_right(words, span.start, key=lambda word: word.end)
            if after + 1 < len(words) and words[after].text == "de" and words[after + 1].text[:1].isupper() \
                    and words[after + 1].text.lower() in books \
                    and text[span.end:words[after + 1].start] == " de " and not text[:span.end].endswith(":00") \
                    and not (before and words[before - 1].text.lower() in ("às", "das")):
                continue
            index = bisect_right(words, span.start, key=lambda word: word.end)
            word = words[index - 1] if index else None
            verb = word is not None and word.text.lower() in request.data["plural_time_verbs"] \
                and not (span.fields["suffix"] or span.fields["period"])
            plural = verb and text[word.end:span.start].isspace()
            after = bisect_left(words, span.end, key=lambda word: word.start)
            hour_word = after < len(words) and re.fullmatch("[ \t]+", text[span.end:words[after].start]) is not None \
                and words[after].text.lower() in ("h", "hora", "horas")
            if verb and (not plural or hour_word):
                continue
            if hour_word:
                fields = span.fields
                one_hour = fields["minute"] == 0 and day_hour(fields["hour"], fields["period"]) == 1
                rest = text[words[after].end:].lstrip(" \t")
                hour_unit = fields["minute"] == 0 and not fields["second"] \
                    and (fields["suffix"] or day_hour(fields["hour"], fields["period"]) not in (0, 12)) \
                    and not rest[:1].isalnum()  # a word after «hora» names a time zone, which keeps it
                if (fields["suffix"] or fields["minute"] == 0) \
                        and (words[after].text.lower() != "hora" or one_hour or hour_unit):
                    span = replace(span, end=words[after].end)
                elif words[after].text.lower() == "horas":
                    span = replace(span, end=words[after].end, fields=FrozenMap({**fields, "suffix": "horas"}))
            spaced = word is not None and text[word.end:span.start].isspace() \
                and not (span.fields["suffix"] or span.fields["period"])
            verb = word.text.lower() if spaced else ""
            if verb in request.data["singular_time_verbs"]:
                previous = words[index - 2] if index > 1 else None
                subject = previous is not None and text[previous.end:word.start].isspace() \
                    and previous.text.lower() not in request.data["time_verb_adverbs"]
                if not subject and (span.fields["hour"] != 0 or _day_point(span.fields) is not None):
                    out.append(replace(span, start=word.start,
                                       fields=FrozenMap({**span.fields, "prefix": text[word.start:span.start]})))
                continue
            if verb in request.data["article_time_verbs"]:
                out.append(replace(span, start=word.start,
                                   fields=FrozenMap({**span.fields, "prefix": text[word.start:span.start]})))
                continue
            # Any time in the hour 1 reads "uma", which is singular.
            hour = 1 if day_hour(span.fields["hour"], span.fields["period"]) == 1 else _day_point(span.fields)
            if plural and hour == 1:  # the verb agrees with "uma", which is singular (Ciberdúvidas 37265)
                head = index - 1  # the first word of the chain of openers before the verb
                while head > 0 and text[words[head - 1].end:words[head].start].isspace() \
                        and words[head - 1].text.lower() in request.data["plural_verb_openers"]:
                    head -= 1
                if head > 0 and text[words[head - 1].end:words[head].start].isspace():
                    out.append(span)  # a subject before the verb: the verb agrees with it
                    continue
                out.append(replace(span, start=word.start,
                                   fields=FrozenMap({**span.fields, "prefix": text[word.start:span.start]})))
                continue
            if hour is None:
                out.append(span)
                continue
            if out and out[-1].end == span.start and out[-1].trail:
                forms = contractions.get(out[-1].trail.strip().lower())
                if forms is not None:
                    out = [replace(first, trail=f" {forms[str(hour)]} ") if first.end == span.start else first
                           for first in out]
                out.append(span)
                continue
            if plural:
                if hour != 0:
                    out.append(replace(span, fields=FrozenMap({**span.fields, "prefix": None})))
                continue
            if word is None or word.text.lower() not in contractions:
                out.append(span)
                continue
            edge = text[max(word.start - 2, 0):word.start]
            free = len(edge) < 2 or edge[0].isspace() or edge[1].isspace()
            needed = request.data["time_article_prepositions"].get(word.text.lower())
            previous = words[index - 2] if index > 1 else None
            governed = needed is None or hour == 1 or (previous is not None and previous.text.lower() in needed
                                          and text[previous.end:word.start].isspace())
            if free and governed and text[word.end:span.start].isspace():
                out.append(replace(span, start=word.start,
                                   fields=FrozenMap({**span.fields, "prefix": text[word.start:span.start]})))
            out.append(replace(span, fields=FrozenMap({**span.fields, "prefix": None})))
        return out

    @staticmethod
    def _with_symbol(span: Span, text: str) -> Span:
        if span.fields["suffix"] or "h" not in text[span.start:span.end]:
            return span
        return replace(span, fields=FrozenMap({**span.fields, "suffix": "h"}))

    def _time(self, start: int, hour: str, minute: str | None, symbol: str, second: str | None = None) -> Span | None:
        """The time span at `start`. A clock `24:00` is the end of the day, which is midnight: hour 0."""
        if (hour, minute, symbol, second) == ("24", "00", "", None):
            hour = "0"
        fields = clock_fields(hour, minute or "00", second)
        if fields is None:
            return None
        return Span(start, start, Form.TIME, FrozenMap({"hour": fields[0], "minute": fields[1], "second": fields[2],
                                                        "period": None, "suffix": symbol}),
                    recognizer=self.name)

    def _symbols(self, text: str, request: Request) -> Iterator[Span]:
        """`17 h`, `17h30 min`, `17h 30min`, `17 h 34 min 25 s` and `17:30 h`. Minutes after a space take `min`.
        The core reads `17h`, `17h30` and `17:30h`, so they are left to it."""
        hour, minute, second = (re.escape(unit) + "(?![^\\W\\d_])" for unit in ("h", "min", "s"))
        minutes = f"(?:([0-9][0-9])(?: ?{minute})?| ([0-9][0-9]) ?{minute})(?: ([0-9][0-9]) ?{second})?"
        pattern = re.compile(f"([0-9][0-9]?)(?: ?{hour}(?:{minutes})?|:([0-9][0-9]) {hour})")
        core_form = re.compile(f"[0-9][0-9]?{hour}(?:[0-9][0-9])?")
        for match in pattern.finditer(text):
            h, glued, spaced, seconds, colon = match.groups()
            if core_form.fullmatch(match.group()) or not is_bounded(text, *match.span()):
                continue
            if span := self._time(match.start(), h, glued or spaced or colon, "h", seconds):
                yield replace(span, end=match.end())

    def _marked(self, text: str, request: Request) -> Iterator[Span]:
        """`às 10.30`, `pelas 17.30 h`, `até à 1.30` and `entre as 9.30 e as 10.30`: a time with a full stop between
        the hour and the minutes, right after a word of `point_time_words`, a word of `point_one_words` before the
        hour 1, or a word of `point_article_prepositions` after one of its prepositions. The `as` after `e` reads
        when a time of this form ends right before `e`. A word or a sign after the time that shows an amount keeps it
        as written, as in `das 3.20 kg`, `às 2.30 t`, `das 2.30 anos` and `às 10.30 €`."""
        data, tag = request.data, request.variety.tag
        governed = data["point_article_prepositions"]
        words = "|".join([*data["point_time_words"], *data["point_one_words"], *governed])
        pattern = re.compile(f"(?<![\\w-])({words})[ \t]+([0-9][0-9]?)[.]([0-9][0-9])(?:( ?)h)?"
                             "(?![.,]?[0-9]|[^\\W\\d_])", re.IGNORECASE)
        last_end = None
        for match in pattern.finditer(text):
            word, hour, minute, gap = match.groups()
            word = word.lower()
            if word in data["point_one_words"] and int(hour) != 1:
                continue
            if word in governed:
                previous = re.search("([^\\W\\d_]+)([ \t]+)$", text[max(match.start() - 40, 0):match.start()])
                link = previous is not None and previous[1].lower() == "e" and last_end is not None \
                    and text[last_end:match.start() - len(previous[0])].isspace()
                if previous is None or not (previous[1].lower() in governed[word] or link):
                    continue
            rest = text[match.end():].lstrip(" \t")
            following = re.match("[^\\s,;:!?)\\]»”\"]*", rest)[0].rstrip(".").lower().replace("º", "°")
            units = [unit for unit in cldr_data(tag)["units"].values()
                     if not set(unit["symbols"]) & set(data["time_units"])]
            unit_words = {entry.lower() for unit in units for entry in (
                *unit["symbols"], *(name.replace("{0}", "").split()[0] for name in unit["names"].values()))}
            periods = [period for spellings in data["day_periods"].values() for period in spellings]
            amounts = {entry.lower().rstrip(".") for entry in (
                *data["scales"], *data["amount_words"],
                *(name for currency in currency_table(request).values()
                  for name in (currency["one"].split()[0], currency["other"].split()[0], *currency["symbols"])),
                *periods)}
            amounts |= unit_words - {entry.lower().replace(".", "")
                                     for entry in (*data["function_words"], *data["letter_words"], *periods)}
            if (following in amounts or following.rstrip("23²³") in amounts or following in data["percent"]["signs"]
                    or re.match(f"{data['percent']['word']}\\b", rest, re.IGNORECASE)):
                continue
            if span := self._time(match.start(2), hour, minute, "" if gap is None else "h"):
                last_end = match.end()
                yield replace(span, end=match.end())

    def _ranges(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        data = request.data
        time = "([0-9][0-9]?)(?:h([0-9][0-9])?|:([0-9][0-9]))"
        marks = "|".join(map(re.escape, data["range_marks"]))
        words = context_words(tokens, request.memo)
        time_words = frozenset(word.lower() for word in data["time_words"])
        pair = re.compile(f"{time}(?:{marks}){time}")
        for chain in re.finditer(f"{time}(?:(?:{marks}){time})+", text):
            if not is_bounded(text, *chain.span()):
                continue
            match = pair.fullmatch(text, *chain.span())
            if match is None:
                h, m, c = re.match(time, text[chain.start():]).groups()
                if first := self._time(chain.start(), h, m or c, "h" if c is None else ""):
                    yield replace(first, end=chain.end(), keep=True)
                continue
            h1, m1, c1, h2, m2, c2 = match.groups()
            before = clause_window(text, words, match.start(), match.end(), -1, limit=1)
            glued = c1 is None or c2 is None
            if not glued and not (before and before[0].lower() in time_words):
                continue
            first = self._time(match.start(), h1, m1 or c1, "h" if c1 is None else "")
            second_start = match.start(4)
            second = self._time(second_start, h2, m2 or c2, "h" if c2 is None else "")
            if first is None or second is None:
                continue
            word = _range_word(before, str(second.fields["hour"]), request)
            yield replace(first, end=second_start, trail=f" {word} ")
            yield replace(second, end=match.end())


@dataclass(frozen=True)
class Money(CoreMoney):
    """The money of the core. A `$` after the number is the cifrão of the escudo, which Portugal wrote to the right
    of the digits (Priberam, "cifrão": "antes do euro, indicava escudos, e escrevia-se à direita do algarismo"), so
    `100$` stays as written. A scale word may stand between the number and a symbol after it, so `180 mil €` reads
    "cento e oitenta mil euros" and `2 milhões €` "dois milhões de euros"."""
    scale_before_symbol: bool = True

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        before_only = request.data["symbols_before_only"]
        for span in super().find(text, tokens, request):
            symbol = span.fields["written_symbol"]
            written = text[span.start:span.end]
            first_digit = next(index for index, char in enumerate(written) if char.isdigit())
            yield replace(span, keep=True) if symbol in before_only and symbol not in written[:first_digit] else span


_SPACE_GROUPS = re.compile("[0-9]{1,3}(?:[ \u00a0\u202f][0-9]{3})+(?:,[0-9]{1,2})?")


@dataclass(frozen=True)
class SpacedMoney(Money):
    """`250 000 €`: a currency symbol next to digits in groups of three with a space between them, where the variety
    writes the space as its group mark. CLDR 49 pt-PT gives the no-break space as the group mark (`numbers.json`,
    `group`: U+00A0, currency format `#,##0.00 ¤`), and the SI Brochure, 9th edition, 5.4.4, divides the digits of a
    number into groups of three with a space. The claim order puts this recognizer before the telephone, which keeps a
    run of such groups as written. A run that the telephone reads, as in `+351 912 345 678 €`, is no amount."""
    name: str = "money_space_groups"

    def _amounts(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        """A sign before the digits reads with the amount, as before a symbol that comes first, and with the rule
        of a written number: no word character touches the sign. So `-1 500 €` and `−1 500 €` read "menos mil e
        quinhentos euros", and `+1 500 €` "mais mil e quinhentos euros"."""
        for span in super()._amounts(text, tokens, request):
            start = span.start
            if start and text[start].isdigit() and text[start - 1] in SIGNS \
                    and (start == 1 or not is_word_char(text[start - 2])):
                amount = FrozenMap({**span.fields["amount"], "sign": SIGNS[text[start - 1]]})
                span = replace(span, start=start - 1, fields=FrozenMap({**span.fields, "amount": amount}))
            yield span

    def numbers(self, text: str, tokens: Sequence[Token], request: Request) -> Sequence[Number]:
        if not request.data.get("space_group_money"):
            return ()
        phones = _phones(text, tokens, request)
        found = []
        for match in _SPACE_GROUPS.finditer(fold_digits(text)):
            start, end = match.span()
            if is_bounded(text, start, end) and one_digit_set(text[start:end]) \
                    and not _overlaps(phones, start, end):
                integer, _, fraction = re.sub("[ \u00a0\u202f]", "", match.group()).partition(",")
                found.append(Number(start, end, "", integer, fraction or None, digit_script(text[start:end])))
        return found


_SUPERSCRIPTS = {"2": "²", "3": "³"}


@dataclass(frozen=True)
class Measure(CoreMeasure):
    """The measures of the core, and a unit of `line_power_symbols` with its exponent on the line right after the
    number, as `80 m2` and `5cm3`, which read as `80 m²` and `5cm³`. A one-letter symbol of `single_letter_units`
    reads after a number unless a noun of `unit_letter_labels` stands before the number, as in `nota 5 A`; a symbol
    of `single_letter_word_units` also stays when a capital letter or a digit follows it, as in `DE 3 A 5`, or a word
    of `street_words` stands earlier in the sentence, as in `Rua das Flores, 12 A`. The inch
    sign `"` stays when it closes a quotation, and after a number with a prime, where it marks seconds, as in
    `15' 20"`. A `pol.` that ends a sentence keeps its full stop."""

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        data = request.data
        lined = _line_powers(data["line_power_symbols"]).sub(
            lambda match: match.group() if text[match.end():match.end() + 1].isalnum()
            else match.group(1) + _SUPERSCRIPTS[match.group(2)], text)
        for span in super().find(lined, tokens, request):
            unit = span.fields["unit"]
            if unit in data["single_letter_units"] and not _reads_letter_unit(text, span, unit, data):
                continue
            if unit == '"' and _closes_quotation(text, span.end - 1):
                continue
            if unit in ('"', "\u2033") and _follows_a_primed_number(text, span.start):
                continue
            if unit == "pol." and ((following := text[span.end:].lstrip()[:1]) == "" or following.isupper()):
                span = replace(span, trail=".")
            yield span


_PRIMES = ("'", "\u2019", "\u2032")
_BLANKS = " \t\n\r\u00a0\u2009\u202f"
_SENTENCE_STOP = re.compile(f"([^{_BLANKS}.!?]+)([.!?]+)(?:[{_BLANKS}]|$)")
_OTHER_QUANTITY = re.compile(f"[0-9][0-9.,]*[{_BLANKS}]?(?:kW|MW|mW|Wh|kWh|mAh|mA|Ah|kVA|VA|kHz|MHz|GHz|Hz|W|\u03a9)"
                             "(?:[^A-Za-z\u03a9]|$)")
_NUMBER_V = re.compile(f"[0-9][{_BLANKS}]?V(?:[^A-Za-z]|$)")
_NUMBER_A = re.compile(f"[0-9][{_BLANKS}]?A(?:[^A-Za-z]|$)")
_DECIMAL_END = re.compile(f"[0-9](?:,[0-9]+|[.][0-9]{{1,2}})[{_BLANKS}]*$")


def _follows_a_primed_number(text: str, start: int) -> bool:
    """Whether a digit and a prime stand before `start`, as in `15' 20`. A mark that closes a quotation is no
    prime."""
    head = text[:start].rstrip()
    return head.endswith(_PRIMES) and head[:-1].rstrip()[-1:].isdigit() \
        and not _closes_quotation(text, len(head) - 1, head[-1])


def _sentence(text: str, span: Span, street_words: Sequence[str]) -> str:
    """The sentence around the span. A full stop after an abbreviation of `street_words`, or after one letter other
    than the symbol itself, ends no sentence."""
    start, end = 0, len(text)
    for stop in _SENTENCE_STOP.finditer(text):
        word = stop[1]
        ends = (len(word) > 1 and (word + ".").lower() not in street_words) or stop.end(1) == span.end
        if not ends:
            continue
        if stop.end(2) <= span.start:
            start = stop.end(2)
        elif stop.start(2) >= span.end:
            end = stop.start(2)
            break
    return text[start:end]


def _electric_word_before(before: Sequence[str], electric_words: Sequence[str]) -> bool:
    """Whether one of the three words before the number is an electric word of the same sentence: `carregador de
    12 V`, `Carregador original, 12 V`, and not `Comprei um cabo. O 9 A venceu`."""
    for token in reversed(before[-3:]):
        if token[-1:] in ".!?":
            return False
        if any(part in electric_words for part in token.lower().strip(",;:()").split("-")):
            return True
    return False


def _reads_letter_unit(text: str, span: Span, unit: str, data: FrozenMap) -> bool:
    """The rule of the one-letter symbols is in docs/languages/pt.md."""
    before = text[:span.start].split()
    if before and before[-1].lower().strip(",;:") in data["unit_letter_labels"]:
        return False
    after = text[span.end:]
    if after[:1] == "." and after[1:2].isalpha():
        return False
    if unit == "W":
        return True
    sentence = _sentence(text, span, data["street_words"])
    named = _electric_word_before(before, data["electric_words"])
    evidence = (_DECIMAL_END.search(text[span.start:span.end - 1]) is not None
                or _OTHER_QUANTITY.search(sentence) is not None
                or (_NUMBER_V.search(sentence) is not None and _NUMBER_A.search(sentence) is not None)
                or named)
    if not evidence:
        return False
    if after[:1] == "." and after[1:3].strip()[:1].isupper() and not _OTHER_QUANTITY.search(sentence) and not named:
        return False
    if unit in data["single_letter_word_units"]:
        following = after[1:2] if after[:1] == " " else ""
        return not (following.isupper() or following.isdigit()
                    or any(word.lower().strip(",;:") in data["street_words"] for word in sentence.split()))
    return True


_FLAT_OWNERS = frozenset("no do ao pelo num neste nesse deste desse meu seu nosso".split())
_FLAT_WORDS = frozenset("""mobiliado cobertura térreo frente fundos duplex triplex bloco torre edifício condomínio
    reformado decorado""".split())


def _labels_a_flat(previous: str, after: Sequence[str]) -> bool:
    """Whether the word after `Apto.`, the head of `after`, labels a flat: a number, `nº`, or one capital letter
    with or without digits, as `12`, `B` and `B2`, or a word of `_FLAT_WORDS`, as in the title `Apto. Mobiliado`.
    Any other capitalised word starts a sentence after the adjective `Apto.`, and so does `A`, `O` or `E` before
    a lowercase word, as in `Apto. A prova foi fácil`, unless a word of `_FLAT_OWNERS` stands before `Apto.`."""
    if len(after) < 2:
        return False
    label = after[1].strip(string.punctuation + "«»“”‘’")
    if label[:1].isdigit() or label.lower() in ("nº", "n.º") or label.lower() in _FLAT_WORDS:
        return True
    if not (label[:1].isupper() and (len(label) == 1 or label[1:].isdigit())):
        return False
    starts_a_sentence = label in ("A", "O", "E") and len(after) > 2 and after[1] == label and after[2][:1].islower()
    return previous in _FLAT_OWNERS or not starts_a_sentence


def _closes_quotation(text: str, at: int, mark: str = '"') -> bool:
    """Whether the `mark` at `at` closes a quotation: its opening mark stands before it, and no `mark` closed it
    since. A straight mark opens a quotation at the start or after a space or a bracket."""
    opener = "\u2018" if mark == "\u2019" else mark
    opened = False
    for index, char in enumerate(text[:at]):
        if char == opener and (opener != mark or index == 0 or text[index - 1].isspace() or text[index - 1] in "(["):
            opened = True
        elif char == mark:
            opened = False
    return opened


@cache
def _line_powers(symbols: tuple[str, ...]) -> re.Pattern[str]:
    alternatives = "|".join(map(re.escape, sorted(symbols, key=len, reverse=True)))
    return re.compile(f"([0-9](?: |\u00a0)?(?:{alternatives}))([23])")


_GROUPED = "[1-9][0-9]{0,2}(?:[ \u00a0\u202f][0-9]{3})+"
_SPACED_NUMBER = re.compile(f"({_GROUPED})(?:,([0-9]+)((?:[ \u00a0\u202f][0-9]{{1,3}})*))?")
_NOUN_AFTER = re.compile("[ \u00a0]([a-zà-ÿ]+s)")
_SPACED_RANGE = re.compile(f"({_GROUPED})[-–]({_GROUPED})")


def _digits(written: str) -> str:
    return re.sub("[^0-9]", "", written)


def _phones(text: str, tokens: Sequence[Token], request: Request) -> list[Span]:
    """The telephone spans that read."""
    return [span for span in TELEPHONE.find(text, tokens, request) if not span.keep]


def _overlaps(phones: Sequence[Span], start: int, end: int) -> bool:
    """Whether a span of `phones`, which are in text order and do not overlap, shares a character with
    text[start:end]."""
    index = bisect_right(phones, start, key=lambda phone: phone.end)
    return index < len(phones) and phones[index].start < end


def _spaced(pattern: re.Pattern[str], text: str, tokens: Sequence[Token], request: Request) -> Iterator[re.Match[str]]:
    """The matches of `pattern` where the variety writes the space as its group mark (`space_group_money`), with no
    sign, digit or mark between digits next to them (`+351 912 000`, `1.200 000`), no digit and space before them
    (`3 1 500`), and no telephone run over them."""
    if not request.data.get("space_group_money"):
        return
    phones = _phones(text, tokens, request)
    for match in pattern.finditer(fold_digits(text)):
        start, end = match.span()
        after = text[end:end + 2]
        if not is_bounded(text, start, end) or (start and text[start - 1] in "+-−–(.,") \
                or (start > 1 and text[start - 1] in " \u00a0\u202f" and text[start - 2].isdigit()) \
                or (after[:1] and after[:1] in ".,:/-–" and after[1:2].isdigit()) \
                or not one_digit_set(text[start:end]):
            continue
        if not _overlaps(phones, start, end):
            yield match


_ROLES = "pt_roles"
_SCALED_NOUNS = "pt_scaled_nouns"
_WORD_RUNS = "pt_word_runs"
# The words after a number that only spaces part, so that a mark ends a compound of `compound_noun_gender`.
_WORD_RUN = re.compile("(?:[ \u00a0]+[^ \t\n\u00a0,;:.!?()]+){0,4}")
_AFTER_SCALE = re.compile("[ \u00a0]+mil[ \u00a0]+e[ \u00a0]+[0-9]+[ \u00a0]+([^ \t\n\u00a0,;:.!?()]+)")
_YEAR_MARKS = frozenset(",:)")
_FOUR_DIGITS = re.compile("[0-9]{4}")
_WORD_BEFORE = re.compile("([^ \t\n\u00a0,;:.!?()]+)[ \u00a0]+$")
_WORD_AFTER = re.compile("[ \u00a0]*([^ \t\n\u00a0,;:.!?()\\-–—]*)")
_LIST_MARK = re.compile(" *[-–—.)] ")
_STOP_BEFORE = re.compile("([^ \t\n\u00a0,;:.!?()]+)[.][ \t\n\u00a0]+$")
_ONE_WORD = re.compile("[,;:.!?)]*[ \t\n\u00a0]+[^ \t\n\u00a0,;:.!?()]+[ \t\n\u00a0]+")


@dataclass(frozen=True)
class Cardinal(CoreCardinal):
    """The shared cardinal recognizer. It gives a number the role that `agreement` reads, in `Request.memo` under
    `_ROLES`, by the start of the number. A number of four digits is a `year` with a mark of `_YEAR_MARKS` right after
    it, as `2012` in `Braga 2012: Capital Europeia`, and from 1000 to 2099 after a word of `year_words` and before a
    capitalised word, a word that is no plural or a mark, as `1998` in `Em 1998 Lisboa recebeu a Expo`.
    An unsigned number that starts a line, with optional spaces, one of `-`, `–`, `—`, `.` or `)` and a space after
    it, as in `2 - Casa de campo`, numbers an item of a `list`. A number alone in square brackets is a `reference`. A
number
    one word after a phone number that reads, as `2` in `912 345 678 ou 2 casas`, is `after_phone`, so that it is no
    second number of a pair. A number after a word of `determiners` and a full stop, as `300` in
    `entre outras. 300 foram`, is `after_stop`: the full stop ends the noun phrase of the determiner. A number before `mil e` and a second number, as `2` in `2 mil e 500 pessoas`, counts the
    noun after the second number, which lies beyond the context words, so its start goes under `_SCALED_NOUNS` with
    that word."""

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        after_phone = {word.end() for phone in _phones(text, tokens, request)
                       if (word := _ONE_WORD.match(text, phone.end))}
        for span in super().find(text, tokens, request):
            role = None
            if _FOUR_DIGITS.fullmatch(text, span.start, span.end):
                before = _WORD_BEFORE.search(text, max(span.start - 12, 0), span.start)
                after = _WORD_AFTER.match(text, span.end).group(1)
                if text[span.end:span.end + 1] in _YEAR_MARKS or (
                        1000 <= int(span.fields["digits"]) <= 2099 and before
                        and before.group(1).lower() in request.data["year_words"]
                        and (not after or after[0].isupper() or not after.endswith("s"))):
                    role = "year"
            if role is None and text[span.start].isdigit() \
                    and not text[text.rfind("\n", 0, span.start) + 1:span.start].strip() \
                    and _LIST_MARK.match(text, span.end):
                role = "list"
            if role is None and text[span.start - 1:span.start] == "[" and text[span.end:span.end + 1] == "]":
                role = "reference"
            if role is None and span.start in after_phone:
                role = "after_phone"
            if role is None and (stop := _STOP_BEFORE.search(text, max(span.start - 16, 0), span.start)) \
                    and stop.group(1).lower() in request.data["determiners"]:
                role = "after_stop"
            if role:
                request.memo.setdefault(_ROLES, {})[span.start] = role
            request.memo.setdefault(_WORD_RUNS, {})[span.start] = len(_WORD_RUN.match(text, span.end).group().split())
            if scaled := _AFTER_SCALE.match(text, span.end):
                request.memo.setdefault(_SCALED_NOUNS, {})[span.start] = scaled.group(1)
            yield span


@dataclass(frozen=True)
class SpacedRange:
    """A range of two numbers grouped with spaces. It reads when both end in the group `000` and it goes up, as in
    `10 000-20 000`, and any other such range stays whole as written, so that no part of it reads."""
    name: str = "spaced_range"
    form: Form = Form.RANGE

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for match in _spaced(_SPACED_RANGE, text, tokens, request):
            low, high = (_digits(group) for group in match.groups())
            reads = low.endswith("000") and high.endswith("000") and int(low) < int(high)
            yield Span(*match.span(), Form.RANGE, FrozenMap({"low": low, "high": high}),
                       recognizer=self.name, keep=not reads)


@dataclass(frozen=True)
class SpacedNumber:
    """A whole number grouped with spaces reads when its last group is `000`, as `100 000 habitantes`, or by
    `_count`; a number with a decimal part grouped with spaces, as `78 890,322 14`, stays whole as written."""
    name: str = "spaced_number"
    form: Form = Form.CARDINAL

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for match in _spaced(_SPACED_NUMBER, text, tokens, request):
            start, end = match.span()
            whole, fraction, grouped = match.groups()
            integer = _digits(whole)
            if grouped or (not fraction and (integer.endswith("000") or self._count(text, whole, end, request))):
                yield Span(start, end, Form.CARDINAL,
                           FrozenMap({"digits": integer, "sign": "", "lead": "",
                                      "script": digit_script(text[start:end])}),
                           recognizer=self.name, keep=bool(grouped))

    @staticmethod
    def _count(text: str, whole: str, end: int, request: Request) -> bool:
        """Four digits before a plural noun that `_gender_of` gives a gender, as `1 500 pessoas`, where the variety
        takes `space_group_count`. Ciberdúvidas 12873 writes four digits with no space, as «2500 pessoas», so a spaced
        four-digit run is that number; a longer run with no `000` can be a code, as `109 456`."""
        if not request.data.get("space_group_count") or len(_digits(whole)) != 4:
            return False
        after = _NOUN_AFTER.match(text, end)
        if not after or text[after.end():after.end() + 1].isalpha():
            return False
        return _gender_of(after.group(1), request) is not None


@dataclass(frozen=True)
class SpacedDecimal:
    """A decimal whose whole part is grouped with spaces, where the variety writes the space as its group mark: `1 250
    000,50` reads as `1250000,50` does. A decimal part grouped with a space is left to `SpacedNumber`."""
    name: str = "spaced_decimal"
    form: Form = Form.DECIMAL

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        for match in _spaced(_SPACED_NUMBER, text, tokens, request):
            whole, fraction, grouped = match.groups()
            if fraction and not grouped:
                start, end = match.span()
                yield Span(start, end, Form.DECIMAL,
                           Number(start, end, "", _digits(whole), fraction, digit_script(text[start:end])).amount(),
                           recognizer=self.name)


@dataclass(frozen=True)
class SpelledDecimal:
    """`0 vírgula 02`: digits with a leading zero after a number and the decimal word are a decimal part."""
    name: str = "spelled_decimal"
    form: Form = Form.CARDINAL

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        link = f" {request.data['decimal_word']} "
        numbers = numbers_in(text, request)
        ends = {number.end for number in numbers if number.fraction is None}
        for number in numbers:
            digits = number.integer
            if number.fraction is None and not number.sign and len(digits) > 1 and digits[0] == "0" \
                    and text[number.start - len(link):number.start].lower() == link \
                    and number.start - len(link) in ends \
                    and is_bounded(text, number.start, number.end):
                yield Span(number.start, number.end, Form.CARDINAL,
                           FrozenMap({"digits": digits, "sign": "", "lead": "",
                                      "script": number.script}), recognizer=self.name)


@dataclass(frozen=True)
class PointDecimal(CoreDecimal):
    """The decimals of the core. A decimal with the full stop reads before a word of `_unit_names`, as `10.4567 graus`,
    and, with one or two digits after the full stop, after a sign, as `-10.4`. After a word of `point_version_words`
    or a name of `_after_name`, the full stop parts the levels of a version, so the span reads through
    `speak_point_decimal`: `versão 2.10` reads "versão dois ponto dez", and so does each number of a list after the
    word, as `versão 4.6 ou 4.7`. These stay as written: a number with no sign and no unit, as `o valor é 10.4`; a
    number after a word of `point_section_words`, as `artigo 10.4`; a number that a full stop or a comma and a digit
    continue or that a full stop or a comma comes right before, as `1.2.3` and `A.4.3`; a number with no whole part,
    as `.50`, or whose whole part has a leading zero, which may write a day and a month, as `01.02`; and a number with
    a sign that opens a line before a capital, as `-1.3 Objeto`, that a full stop and a lowercase word close, or that
    may write an hour and minutes, after a word of `time_words` or before a unit of `_clock_units`, as
    `-3.30 horas`."""

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        points = _point_starts(text, request)
        words = context_words(tokens, request.memo)
        names = _unit_names(request.variety.tag, unit_table(request), joined_table(request))
        for span in super().find(text, tokens, request):
            if span.start + len(span.fields["prefix"]) not in points:
                yield span
                continue
            before = _as_read(text, span.start, tokens, request)
            integer = span.fields["integer"]
            short = (integer == "0" or integer[:1] not in ("", "0")) and len(span.fields["fraction"]) <= 2 \
                and not before.endswith((".", ","))
            links = (",", *request.data["list_links"], request.data["range_word"], "à")
            index = bisect_left(words, span.end, key=lambda word: word.start)
            after = words[index].text if index < len(words) and text[span.end:words[index].start].isspace() else ""
            if after in names:
                yield span
                continue
            if _after_word(before, request.data["point_section_words"], links):
                continue
            if _after_word(before, request.data["point_version_words"], links) \
                    or _after_name(before, text[span.end:], request):
                if short and not span.fields["sign"]:
                    yield replace(span, recognizer=POINT_LABEL)
                continue
            heading = re.fullmatch("[-–•]?\\s*", before.rpartition("\n")[2]) \
                and re.match("[.]?\\s*(?:[-–:]\\s*)?[\"“]?[A-ZÀ-Ý]", text[span.end:])
            closed = re.match("[.]\\s+[a-zà-ý]", text[span.end:])
            clock = _clock_like(span.fields) and (after in _clock_units(request.variety.tag)
                                                  or _after_word(before, request.data["time_words"]))
            if short and span.fields["sign"] and not heading and not closed and not clock:
                yield span


POINT_LABEL = f"{PointDecimal.name}:label"


def _after_word(before: str, words: Sequence[str], links: Sequence[str] = ()) -> bool:
    """Whether `before` ends in one of `words`, perhaps a colon, and white space, as `versão `, `Versão: ` and `art. `,
    or also in a list of numbers with a full stop that `links` join, as `itens 4.6 e `."""
    pattern = "|".join(map(re.escape, words))
    chain = f"(?:[0-9]+[.][0-9]+\\s*(?:{'|'.join(map(re.escape, links))})\\s+)*" if links else ""
    return re.search(f"(?<![\\w.])(?:{pattern}):?\\s*{chain}$", before, re.IGNORECASE) is not None


def _after_name(before: str, rest: str, request: Request) -> bool:
    """Whether `before` ends in the name of a product or a standard and spaces, as `iOS ` and `Windows `, and `rest`,
    the text after the number, starts with a space, a mark of a clause or the end, but no dash between spaces and no
    full stop before a lowercase word, which a section number takes, as `Cidade 2.1 - Atração`. A name has a capital
    and a lowercase letter. It opens no sentence, is no month, no book of `bible_books` and no numeral
    of `NUMERAL_NAMES`, and has no bracket before it, which a chapter and a verse take, as `(Rm 13.8)`."""
    match = re.search("(?<![\\w.])\\w[\\w-]*[^\\S\\n]+$", before)
    if match is None or not re.match("$|[\\s,;:!?)]|[.](?![0-9])", rest) \
            or re.match("[.]\\s+[a-zà-ý]|\\s+[-–]\\s", rest):
        return False
    word, head = match[0].rstrip(), before[:match.start()]
    lower = word.lower()
    return any(map(str.isupper, word)) and any(map(str.islower, word)) \
        and lower.lstrip("0123456789") not in (*request.data["months"], *request.data["bible_books"],
                                               *KNOWN_WORDS, *NUMERAL_NAMES) \
        and not re.search("(?:^|[.!?…]\\s|\\n)\\s*[\"“«]?$", head) \
        and not re.search("[(\\[]\\s*$", head)


KNOWN_WORDS = frozenset({"ar", "ir", "aids", "indústria", "segunda", "terça", "quarta", "quinta", "sexta",
                         "sábado", "domingo"})
"""The word check of the language, in lower case (module docstring)."""

NUMERAL_NAMES = frozenset({
    "primeiro", "segundo", "terceiro", "quarto", "quinto", "sexto", "sétimo", "oitavo", "nono", "décimo",
    "primeira", "segunda", "terceira", "quarta", "quinta", "sexta", "sétima", "oitava", "nona", "décima",
    "onze", "doze", "treze", "catorze", "quatorze", "quinze", "dezasseis", "dezesseis", "dezassete", "dezessete",
    "dezoito", "dezanove", "dezenove", "vinte", "trinta", "quarenta", "cinquenta", "sessenta", "setenta", "oitenta",
    "noventa", "cem"})
"""The words that a Roman numeral up to C reads as after a name. They name no product, so the number after one is no
version, as in `Rua XIV 6.0`, before and after the numeral reads."""


def _known_word(word: str, request: Request) -> bool:
    """Whether `KNOWN_WORDS` holds the word in lower case."""
    return word in KNOWN_WORDS


def _clock_like(amount: FrozenMap) -> bool:
    """Whether a `DECIMAL` record may write an hour and minutes, as `9.30`: two digits under 60 after a whole part
    up to 24."""
    return len(amount["fraction"]) == 2 and int(amount["integer"] or "0") <= 24 and int(amount["fraction"]) < 60


@cache
def _clock_units(tag: str) -> frozenset[str]:
    """The first word of each CLDR name and each symbol of the hour, the minute and the second, as `horas` and
    `min`."""
    units = cldr_data(tag)["units"]
    return frozenset(word for key in ("duration-hour", "duration-minute", "duration-second")
                     for word in (*(name.replace("{0}", "").split()[0] for name in units[key]["names"].values()),
                                  *units[key]["symbols"]))


def speak_point_decimal(span: Span, context: SpanContext) -> str:
    """A decimal, and a version number of `PointDecimal`: the whole part, `point_word` and the part after the full
    stop, each as a cardinal in the masculine, as a number after a noun of `label_nouns` reads. Priberam, "ponto",
    sense 7, names the mark: "Sinal gráfico (.)"."""
    if span.recognizer != POINT_LABEL:
        return speak_decimal(span, context)
    fields, request = span.fields, context.request
    return " ".join([_cardinal(fields["integer"], request), request.data["point_word"],
                     SPELLER.decimal_part(fields["fraction"], request)])


@dataclass(frozen=True)
class PointMeasure(Measure):
    """The measures of `Measure`. A decimal with the full stop reads only with a unit whose name starts with a word of
    `_unit_names`, so `1.30 h` and `9.30h` stay as written."""

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        points = _point_starts(text, request)
        names = _unit_names(request.variety.tag, unit_table(request), joined_table(request))
        for span in super().find(text, tokens, request):
            if not any(span.start <= start < span.end for start in points) \
                    or unit_reading(request, span.fields["unit"], "other")[0].replace("{0}", "").split()[0] in names:
                yield span


def _point_starts(text: str, request: Request) -> set[int]:
    """The start of each number of the text with a full stop, not the canonical comma, before its decimal part."""
    canonical = number_marks(request.data, request.params.decimal_mark)[0][1][:1]
    return {number.start for number in numbers_in(text, request)
            if number.fraction and text[number.end - len(number.fraction) - 1] != canonical}


@cache
def _unit_names(tag: str, *tables: FrozenMap) -> frozenset[str]:
    """The first word of each CLDR name of the units of the tables that is no function word, as `quilómetros` and
    `graus`, apart from the units of duration."""
    durations = [unit for key, unit in cldr_data(tag)["units"].items() if key.startswith("duration-")]
    return frozenset(name.replace("{0}", "").split()[0] for table in tables for unit in table.values()
                     if unit not in durations for name in unit["names"].values()) - frozenset(DATA["function_words"])


@dataclass(frozen=True)
class Ordinal:
    """`1.º`, `2.ª`, `3º`: a whole number and the ordinal indicator, with or without the full stop."""
    name: str = "ordinal"
    form: Form = Form.ORDINAL

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        marks = "".join(request.data["ordinal_marks"])
        for match in digit_run_matches(f"[0-9]+([.]?[{marks}])", fold_digits(text)):
            start, end = match.span()
            if not is_bounded(text, start, end) or not one_digit_set(text[start:match.start(1)]):
                continue
            digits = match.group()[:match.start(1) - start]
            script = digit_script(text[start:match.start(1)])
            if len(digits) > 1 and digits[0] == "0":
                continue
            yield Span(start, end, Form.ORDINAL,
                       FrozenMap({"digits": digits, "marker": match.group(1),
                                  "script": script}), recognizer=self.name)


@dataclass(frozen=True)
class DateNamed:
    """`1 de março de 2024`, `15 de maio`: a day, `de`, a month name and perhaps `de` and a year."""
    name: str = "date_named"
    form: Form = Form.DATE

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        months = [month.lower() for month in request.data["months"]]
        for match in re.finditer(request.data["patterns"]["date_named"], fold_digits(text)):
            start, end = match.span()
            if not is_bounded(text, start, end) or not one_digit_set(text[start:end]):
                continue
            day, month_name, year = match.groups()
            month = months.index(month_name.lower()) + 1
            year_value = int(year) if year is not None else None
            if not is_valid(year_value, month, int(day)):
                continue
            yield Span(start, end, Form.DATE,
                       FrozenMap({"year": year_value, "month": month, "day": int(day),
                                  "month_written": "name", "era": ""}), recognizer=self.name)


def _regnal_title(text: str, word: Word, titles: frozenset[str]) -> bool:
    """Whether `word` is a regnal title, or ends one with a full stop inside, such as `D.ª`, whose last word is `ª`."""
    return word.text in titles or any(text.endswith(title, 0, word.end)
                                      and is_bounded(text, word.end - len(title), word.end)
                                      for title in titles if "." in title)


def _roman_noun(before: Sequence[str], nouns: FrozenMap) -> str | None:
    """The entry of `roman_nouns` that the words before a numeral end with, in any case, or None."""
    for size in (2, 1):
        key = " ".join(before[-size:]).lower() if len(before) >= size else None
        if key in nouns:
            return key
    return None


def _list_members(text: str, end: int, links: frozenset[str]) -> list[tuple[int, int, str]]:
    """The numerals of a list that starts with the numeral that ends at `end`: `N1, N2, … e|ou Nk`, with a comma and a
    space between the members and a word of `list_links`, in any case, before the last one. Without that last link,
    the numerals after a comma are no list, so `No Grupo II, CD Tondela venceu.` gives none."""
    found: list[tuple[int, int, str]] = []
    position = end
    while (match := _LIST_COMMA.match(text, position)) and is_bounded(text, *match.span(1)):
        found.append((match.start(1), match.end(1), match.group(1)))
        position = match.end(1)
    match = _LIST_LINK.match(text, position)
    if match is None or match.group(1).lower() not in links or not is_bounded(text, *match.span(2)):
        return []
    return [*found, (match.start(2), match.end(2), match.group(2))]


_LIST_COMMA = re.compile(", ([IVXLCDM]+)")
_LIST_LINK = re.compile(",? ([A-Za-z]+) ([IVXLCDM]+)")


def _initial(text: str, end: int) -> bool:
    """Whether the letter that ends at `end` is an initial: a full stop, a space and a capital follow it, as in `V.
    Silva`."""
    return text.startswith(". ", end) and text[end + 2:end + 3].isupper()


def _title_gender(title: str, request: Request) -> GrammaticalGender:
    """The gender of a title with its full stop: the gender of its reading in `titles`, else masculine, as `D.`
    reads `Dom` with no name after it."""
    reading = request.data["titles"].get(title)
    return (_noun_gender(reading, request) if reading else None) or MASCULINE


def _noun_gender(word: str, request: Request) -> GrammaticalGender | None:
    """The gender of a common noun that the `noun_gender` table names, else None."""
    entry = _listed_gender(word, request.data)
    return GrammaticalGender(entry) if entry else None


_SINGULAR_CONTRACTIONS = {
    **dict.fromkeys(("neste", "nesse", "naquele", "deste", "desse", "daquele"), MASCULINE),
    **dict.fromkeys(("nesta", "nessa", "naquela", "desta", "dessa", "daquela"), FEMININE),
}
"""The singular demonstratives of `function_words` contracted with `em` or `de`, and their gender. Each starts a
prepositional phrase, so the word after the numeral is its noun."""


def _noun_after(text: str, end: int, article: str, request: Request) -> tuple[GrammaticalGender, bool] | None:
    """The gender of a singular demonstrative contracted with `em` or `de`, `article`, and of the common noun right
    after the numeral and one space, and whether the noun starts with a capital. The contraction starts a prepositional
    phrase, so the word after the numeral is its noun, as `edição` in `Nesta XV edição`. An article or a demonstrative
    alone may start a sentence about a team, as in `O XV segundo a imprensa` or `ESTE XV NUNCA PERDEU`, so it gives
    none. None also when the next word is a function word or no noun of the gender of the contraction
    (`_noun_gender`)."""
    gender = _SINGULAR_CONTRACTIONS.get(article.lower())
    match = re.match(r" (\w+)", text[end:])
    if gender is None or match is None:
        return None
    word = match.group(1)
    if word.lower() in request.data["function_words"] or _noun_gender(word, request) != gender:
        return None
    return gender, word[0].isupper()


def _given_name_gender(name: str, request: Request) -> GrammaticalGender | None:
    """The gender of a given name that the `noun_gender` table names, else None."""
    entry = request.data["noun_gender"].get(name)
    return GrammaticalGender(entry) if entry else None


def _name_gender(before: Sequence[str], request: Request) -> GrammaticalGender:
    """The gender of a numeral after a capitalised word, with no guess from an ending (design.md#design-4-2): the gender
    of a regnal title before the name, as `rainha` in `Rainha Elizabeth II`, then a name of `roman_masculine_names`,
    which reads masculine, then the `noun_gender` parameter, then the common noun, as `Região` in `Região III`, then
    the given name, as `Isabel` in `Isabel II`, else masculine. `D.`, which reads `Dom` or `Dona`, gives no gender."""
    last = before[-1]
    if len(before) >= 2 and len(before[-2]) > 1 and before[-2].lower() in {
            title.lower() for title in request.data["regnal_titles"]}:
        title = _noun_gender(before[-2], request)
        if title is not None:
            return title
    if last in request.data["roman_masculine_names"]:
        return MASCULINE
    return _caller_gender(last, request) or _noun_gender(last, request) or _given_name_gender(last, request) \
        or MASCULINE


@dataclass(frozen=True)
class Roman:
    """A Roman numeral after a name, after `século`, after a noun of `roman_nouns` or after a title: `D. Maria II`,
    `Luís XIV`, `século XIX`, `capítulo V`, `Classe II`, `D. XIV`.

    After a noun of `century_words`, any well-formed numeral up to XXX reads. After a noun of `roman_nouns`, a numeral
    of two letters or more reads, and so do `I`, `V` and `X` after a noun of `roman_letter_nouns`, as in `o capítulo V`,
    but a numeral of `roman_words` reads only after a noun of `roman_letter_nouns` and when no word in lowercase follows
    it after a space, so `capítulo XL.` reads and `Classe CL usado` and `A Classe CL.` stay as written. After a
    capitalised name, a value up to 30 reads when a regnal title comes right before the name, as in `D. João V` and
    `papa Pio X`. A numeral of two letters or more also reads after any other capitalised word, as in `João Paulo II`
    and `Luís XIV`, and right after a title and its full stop, as in `D. XIV`. In these two cases the value is at most
    30, so an acronym such as `MIX` stays as written. These rules need spaces alone between the word before the numeral
    and the numeral. When a comma or another mark parts them, a numeral from 11 to 30 after a capitalised word reads as
    a cardinal, as `XX` in `No século XIX, XX pessoas`, and a smaller one stays as written, unless a regnal title comes
    before the word. Between a singular demonstrative contracted with `em` or `de` and a common noun of the same gender,
    a numeral of two letters or more up to C that is no word of `roman_words` reads as an ordinal that agrees with them,
    as in `Nesta XV edição`. After any other word of `function_words`, a numeral from 11 to 30 reads as a cardinal, as
    in `O XV`. Outside a clause in capitals, no numeral reads right after a word of `letter_words` that is no function
    word, as `LI` in `Eu LI`. In a clause in capitals, no numeral reads that is a word of `letter_words`, as `VI` in `EU VI`. A short numeral after another capitalised word, as in `Malcolm X`, stays as
    written.

    A list after `século` or a noun of `roman_nouns` reads with that noun: `N1, N2, … e Nk`, with a comma and a space
    between the members and a word of `list_links`, in any case, before the last one, as in `séculos XI, XII e XIII` and
    `capítulo V e VI`. Each member passes the test of the first numeral and holds a larger value than the numeral before
    it, and a letter that a full stop, a space and a capital follow is an initial, as `V.` in `V. Silva`. The list ends
    at the first numeral that fails, so `capítulo IV, MDC e MMC` reads only `IV`. A numeral after a comma with no
    closing link is no member. A numeral that is no member reads as the rule for a numeral after a mark gives, so `No
    Grupo II, CD Tondela venceu.` keeps `CD`, `485, V, III e VI` stays as written, and `O título II, XI capítulos` reads
    `XI` as a cardinal."""
    name: str = "roman"
    form: Form = Form.ROMAN

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        from text2spoken.core.roman import value as roman_value, word_follows

        data = request.data
        titles = frozenset(data["regnal_titles"])
        title_keys = {key.rstrip(".") for key in (*data["titles"], *data["honorific_before_name"])}
        not_names = titles | title_keys | frozenset(data["titles"].values()) \
            | {form.split()[-1] for form in data["address_forms"].values()}
        centuries = frozenset(data["century_words"])
        nouns = data["roman_nouns"]
        letter_words = frozenset(data["letter_words"])
        letter_nouns = frozenset(data["roman_letter_nouns"])
        function_words = frozenset(data["function_words"])
        numeral_words = frozenset(data["roman_words"])
        links = frozenset(link.lower() for link in data["list_links"])
        words = context_words(tokens, request.memo)
        breaks = clause_breaks(text)
        clauses = capital_clauses(text, request)
        members: dict[int, str] = {}

        def listed(end: int) -> bool:
            """Whether a list of numerals that are no word of `roman_words` follows the numeral that ends at `end`."""
            following = _list_members(text, end, links)
            return bool(following) and all(member not in numeral_words for _, _, member in following)

        def in_series(numeral: str, value: int, key: str, end: int, first: bool = False) -> bool:
            if key in centuries:
                return value <= 30
            return (len(numeral) >= 2 or (numeral in "IVX" and key in letter_nouns)) \
                and (numeral not in numeral_words
                     or key in letter_nouns and (not word_follows(text, end) or first and value <= 100 and listed(end)))

        for match in re.finditer("[IVXLCDM]+", text):
            start, end = match.span()
            numeral = match.group()
            value = roman_value(numeral)
            if value is None or not is_bounded(text, start, end) or not text.endswith(" ", 0, start):
                continue
            index = bisect_right(words, start, key=lambda word: word.end)
            if index < 1:
                continue
            previous = words[index - 1]
            word, gap = previous.text, text[previous.end:start]
            read = None if word in title_keys else _abbreviation_before(text, start, tokens, request)
            if read is not None:
                if read.endswith("."):
                    continue
                word, gap = read.split()[-1], " "
            if start in members:
                request.memo.setdefault("pt_roman_series", {})[start] = members[start]
                yield self._span(start, end, value, data, members[start])
                continue
            key = None
            in_clause = any(first <= previous.start and end <= last for first, last in clauses)
            function_word = word.lower() in function_words
            is_word = word.upper() in letter_words and not in_clause and not function_word \
                or in_clause and numeral in letter_words
            if word in title_keys and gap == ". ":
                reads = len(numeral) >= 2 and not is_word and value <= 30
                if reads:
                    request.memo.setdefault("pt_roman_titles", {})[start] = word + "."
            else:
                before = clause_window(text, words, start, end, -1, limit=2, breaks=breaks) if read is None \
                    else tuple(read.split()[-2:])
                if not before:
                    continue
                title = index >= 2 and _regnal_title(text, words[index - 2], titles) \
                    and text[words[index - 2].end:previous.start] in (" ", ". ")
                noun = _roman_noun(before, nouns)
                if not gap.isspace():
                    reads = word not in not_names and before[-1][0].isupper() and value <= 30 \
                        and (title or len(numeral) >= 2 and value >= 11)
                elif before[-1].lower() in centuries or noun is not None:
                    key = before[-1].lower() if before[-1].lower() in centuries else noun
                    reads = in_series(numeral, value, key, end, first=True)
                elif word in not_names or not before[-1][0].isupper():
                    reads = False
                elif function_word and len(numeral) >= 2 and value <= 100 \
                        and (noun_after := _noun_after(text, end, word, request)) is not None:
                    reads = numeral not in numeral_words and not is_word
                    if reads:
                        request.memo.setdefault("pt_roman_before_noun", {})[start] = noun_after
                elif function_word:
                    reads = len(numeral) >= 2 and 11 <= value <= 30 and not is_word
                elif title:
                    reads = value <= 30
                else:
                    reads = len(numeral) >= 2 and not is_word and value <= 30
            if reads:
                if start in request.memo.get("pt_roman_before_noun", {}):
                    yield Span(start, end, Form.ROMAN, FrozenMap({"value": value, "role": "ordinal"}),
                               recognizer=self.name)
                    continue
                yield self._span(start, end, value, data, key)
                if key is not None:
                    last_value = value
                    for member_start, member_end, member in _list_members(text, end, links):
                        member_value = roman_value(member) or 0
                        if member_value <= last_value or not in_series(member, member_value, key, member_end) \
                                or len(member) == 1 and _initial(text, member_end):
                            break
                        members[member_start] = key
                        last_value = member_value

    def _span(self, start: int, end: int, value: int, data, noun: str | None = None) -> Span:
        limit = data.get("roman_noun_ordinal_limits", {}).get(noun, data["roman_ordinal_limit"])
        role = "ordinal" if value <= limit else "cardinal"
        return Span(start, end, Form.ROMAN, FrozenMap({"value": value, "role": role}),
                    recognizer=self.name)


@dataclass(frozen=True)
class Abbreviation(CoreAbbreviation):
    """The shared abbreviations, with `D.` before a name and the keys of `abbreviations_any_case`, which also read
    in lowercase, as in `dr. Silva`. A title whose full stop ends the text also ends the sentence, so it keeps the
    full stop as the trail of the span: `Falei com a sra.` reads "Falei com a senhora." (Dicio, "Quando usar ponto
    final": "Quando o período termina com uma abreviatura, o ponto acumula duas funções: indicá-la e finalizar a
    frase"). A line break is no end of the text, because the name can follow on the next line. `R.` stays before the
    initial of a name, as in `Local: R. A. Silva`, but `D.`, `N.º` and `V. Exa.` are no initial where they read, as
    in `Morada: R. D. Pedro V`. `S.A.` reads in lowercase, so `R.` stays before it as before an initial."""

    def find(self, text: str, tokens: Sequence[Token], request: Request) -> Iterator[Span]:
        data = request.data
        titles = {*data["titles"], *data["abbreviations_any_case"], *(k for k in data["address_forms"] if k[-1] == ".")}
        spans = list(super().find(text, tokens, request))
        read = {span.start for span in spans if span.fields["key"] not in data["abbreviations"]}
        for span in spans:
            if span.fields["key"] == "R.":
                following = len(text) - len(text[span.end:].lstrip())
                if _INITIAL.match(text, following) and following not in read:
                    continue
            if span.fields["key"] in titles and not text[span.end:].strip():
                span = replace(span, trail=".")
            if span.fields["key"] in data["honorific_before_name"]:
                words = text[:span.start].split()
                agreeing = data["honorific_agreeing_titles"].get(words[-1].lower()) if words else None
                if agreeing:
                    request.memo.setdefault("pt_honorific_agrees", {})[span.start] = agreeing
            yield span

    def refuses(self, text: str, position: int, table: str, data) -> bool:
        """`Apto.` before a word that labels no flat is the adjective, as in `Resultado: Apto. Parabéns!`.
        `D.` after a noun of `letter_label_nouns` is the letter D and a full stop, as in `a vitamina D. Boa
        noite.`, and so is `D.` before an article of `honorific_refusing_next`, as the initial in `DRECHSEL, D. As
        vantagens`, because no name follows. `R.` reads "Rua" only right after an address label of `road_leads`:
        it is otherwise the initial of a name or the abbreviation of `resposta`, and a person's initial can follow
        `na`, `à` or `pela`. `vs.` stays before a digit. A title of `title_determiners` after an article that agrees
        with it reads before any text, as in `os Srs. deputados` and `o Sr. 4`: the first pass can turn what follows
        into a lowercase word, so what follows must not decide. A number that ends in 1 reads as `um` or `uma`, so a
        singular title reads after it too, as in `Veio 1 Sr. idoso`. `V. Exa.` stays after a fraction and one
        space, as in `1/2 V. Exa.`, because the fraction stays before the unit symbol `V`. A second full stop, as in
        `o Sr...`, keeps the title as written."""
        head = text[:position]
        words = head.split()
        if table == "label_abbreviations":
            return not _labels_a_flat(words[-1].lower() if words else "", text[position:].split(maxsplit=3))
        if table == "address_forms":
            return text.startswith("V.", position) and head[-1:] in GAPS \
                and re.search("(?<![0-9/])[0-9]+/[0-9]+\\Z", head[max(0, position - 32):-1]) is not None
        if table == "capital_abbreviations":
            if not text.startswith("R.", position):
                return text[position + len("vs."):].lstrip()[:1].isdigit()
            return not words or words[-1].lower() not in data["road_leads"]
        if table == "title_determiners":
            key = max((k for k in data[table] if text.startswith(k, position)), key=len)
            if not words or text.startswith("..", position + len(key) - 1):
                return True
            articles = data[table][key]
            return words[-1].lstrip("(«\"“").lower() not in articles \
                and not (_READS_IN_ONE.search(words[-1]) and not {"um", "uma"}.isdisjoint(articles))
        if table != "honorific_before_name":
            return False
        after = text[position:].split(maxsplit=2)
        return (head[-1:].isspace() and bool(words) and words[-1].lower() in data["letter_label_nouns"]) \
            or (len(after) > 1 and after[1].strip(string.punctuation + "«»“”‘’").lower() in data["honorific_refusing_next"])

    def tables(self, data) -> tuple[tuple[str, Iterable[str], Callable[[str], bool]], ...]:
        return (("titles", data["titles"], str.isupper),
                ("title_determiners", data["title_determiners"], lambda _: True),
                ("honorific_before_name", data["honorific_before_name"], str.isupper),
                ("number_abbreviations", data["number_abbreviations"], str.isdigit),
                ("label_abbreviations", data.get("label_abbreviations", {}), lambda c: c.isdigit() or c.isupper()),
                ("digit_labels", data["digit_labels"], lambda _: True),
                ("address_forms", data["address_forms"], lambda _: True),
                ("capital_abbreviations", data["capital_abbreviations"], lambda c: c.isupper() or c.isdigit()),
                ("abbreviations_any_case", dict.fromkeys(data["abbreviations_any_case"]), lambda _: True),
                ("abbreviations", data["abbreviations"], lambda _: True))


LANGUAGE = LanguageSpec(
    code="pt",
    varieties=VARIETIES,
    data=DATA,
    recognizers=(SHARED["lexicon"], SHARED["electronic"], Telephone(declines=True), SHARED["color"], DateNamed(),
                 SHARED["date_numeric"],
                 Clock(), SpacedMoney(), SpacedRange(), SpacedNumber(), SpacedDecimal(), TELEPHONE, Money(),
                 SHARED["kept_money"], SHARED["percent"], PointMeasure(), SHARED["expression"], SHARED["fraction"],
                 SHARED["range"], Ordinal(), Roman(), Abbreviation(),
                 Letters(known_word=_known_word, titles=frozenset(DATA["honorific_before_name"])), PointDecimal(),
                 SpelledDecimal(), Cardinal(), SHARED["emoji"], SHARED["symbol"]),
    verbalizers={
        Form.LEXICON: speak_lexicon, Form.COLOR: speak_color, Form.DATE: speak_date, Form.TIME: speak_time,
        Form.TELEPHONE: speak_telephone, Form.MONEY: speak_money, Form.PERCENT: speak_percent,
        Form.MEASURE: speak_measure, Form.EXPRESSION: speak_expression, Form.FRACTION: speak_fraction,
        Form.RANGE: speak_range,
        Form.ORDINAL: speak_ordinal, Form.ROMAN: speak_roman, Form.ABBREVIATION: speak_abbreviation,
        Form.DECIMAL: speak_point_decimal, Form.CARDINAL: speak_cardinal, Form.LETTERS: speak_letters,
        Form.ELECTRONIC: speak_electronic, Form.SYMBOL: speak_symbol, Form.EMOJI: speak_emoji,
    },
    writers=("numtag", parsers.DATES),
    spellers={Form.CARDINAL: SPELLER, Form.ORDINAL: SPELLER, Form.DECIMAL: SPELLER, Form.FRACTION: SPELLER},
    attach=drop_affixes,  # the one suffix, the `h` of `14:30h`, is a word of the time reading
    genders=frozenset({MASCULINE, FEMININE}),
    default_gender=MASCULINE,
    context_words=True,
    options={
        "date_order": frozenset({"DMY", "MDY", "YMD"}),
        "clock": frozenset({"24h"}),
        "minute_style": frozenset({"number"}),
        "decimal_mark": frozenset({",", "."}),
        "scale": frozenset({"long", "short"}),
        "default_gender": frozenset({"masculine", "feminine"}),
        "phone_regions": frozenset(PHONE_PLANS),
    },
    not_applicable=frozenset({"register"}) | frozenset(READING_OPTIONS),
)
