"""Print `text2spoken/data/pt/honorific_names.json`, the name lists that `D.` reads `Dona` or `Dom` by.

    python scripts/irn_feminine_names.py irn_nomes_proprios_lista_2017-11.txt > text2spoken/data/pt/honorific_names.json

The input is the text of the IRN list of admitted given names (Papers:
Languages/Portuguese/Portugal/irn_nomes_proprios_lista_2017-11), in two columns of GÉNERO and NOME. The output has
`feminine`, the names listed only as Femininos that do not end in "a", and `masculine_a`, the names listed only as
Masculinos that end in "a". Names are lower case and in alphabetical order. A name in both columns is in neither.
"""
import json
import re
import sys

SOURCE = ("IRN, Lista de nomes próprios admitidos (2017-11), columns GÉNERO and NOME; file "
          "irn_nomes_proprios_lista_2017-11.txt of the papers library, Languages/Portuguese/Portugal")
ENTRY = re.compile(r"(Femininos|Masculinos)\s+(\S+)")


def main(path: str) -> None:
    genders: dict[str, set[str]] = {"Femininos": set(), "Masculinos": set()}
    with open(path, encoding="utf-8") as file:
        for line in file:
            for gender, name in ENTRY.findall(line):
                genders[gender].add(name.lower())
    both = genders["Femininos"] & genders["Masculinos"]
    feminine = sorted(n for n in genders["Femininos"] - both if not n.endswith("a"))
    masculine_a = sorted(n for n in genders["Masculinos"] - both if n.endswith("a"))
    out = {"source": SOURCE, "feminine": feminine, "masculine_a": masculine_a}
    print(json.dumps(out, ensure_ascii=False))
    print(f"feminine {len(feminine)}, masculine_a {len(masculine_a)}, both {len(both)}", file=sys.stderr)


main(sys.argv[1])
