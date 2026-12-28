"""Command list de BBCF : la lire comme le jeu la construit, y ajouter une entrée.

La command list du menu de pause (« Command List ») n'est ni dans les scripts ni dans CommandViewer.pac : ce
sont des lignes du fichier de textes du jeu, data\\localize\\<langue>_idlist.txt (eng, jpn, kor, chi, sim ;
UTF-16 LE avec BOM, fins de ligne CRLF). Une ligne d'identifiant, puis une ligne de texte. Pour un perso XX :

    CMDLIST_XX_NAME_<catégorie>_<suffixe>   nom du move ; ouvre une nouvelle entrée de la liste
    CMDLIST_XX_CMD_<suffixe>                commande (flèches et boutons en codes ^mCMD...;)
    CMDLIST_XX_GAUGE_<suffixe>              « Uses 50% Heat »
    CMDLIST_XX_ICON_<suffixe>               étiquette : ^mCMDDD; (DD), ^mCMDAH; (Astral), ^mCMDEA; (Exceed Accel)
    CMDLIST_XX_TEXT_<suffixe>               description

Catégories : A Drive / Overdrive, B coups spéciaux, C Distortion Drives, D Astral Heat, E Exceed Accel.
Le jeu (BBCF.exe build 11073075, 0x006A4860) parcourt tous les identifiants dans l'ordre du fichier, garde ceux
qui commencent par CMDLIST_XX_, ouvre une entrée à chaque NAME et lui accroche les CMD, ICON, GAUGE et TEXT qui
suivent : par leur ordre, pas par leur suffixe. Tout ce qui n'est ni NAME, ni CMD, ni ICON, ni GAUGE compte
comme TEXT. Ajouter une entrée = insérer cinq paires de lignes à la bonne place, sans image.

    python -I command_list.py lister   <xxx_idlist.txt> BN
    python -I command_list.py verifier <xxx_idlist.txt>
    python -I command_list.py ajouter  <xxx_idlist.txt> <entree.json> [<entree2.json>...] -o <sortie.txt>

entree.json (voir command_list_bn.json) :
    {"perso": "BN", "categorie": "C", "suffixe": "Ext1", "apres": "Add3",
     "textes": {"eng": {"NAME": "...", "CMD": "...", "GAUGE": "...", "ICON": "...", "TEXT": "..."}}}
"apres" : suffixe de l'entrée après laquelle insérer ; absent = après la dernière entrée de la même catégorie.
Un fichier peut tenir une liste de telles entrées ; elles sont insérées dans l'ordre (une entrée peut donc
venir après une autre du même appel). Tout ou rien : un refus n'écrit aucun fichier.
La langue vient du nom du fichier (eng_idlist.txt -> eng) ou de --langue.

Contrôles (refus si l'un échoue) : identifiants neufs et en ASCII, moins de 64 caractères ; codes ^ fermés par
un ; dans les 32 caractères, comme l'exige le lecteur du jeu (sinon BB_Assert ligne 995, fatal) ; codes ^m déjà
employés dans le fichier ; chaque caractère déjà employé dans une command list du même fichier (le jeu les
affiche, donc la police les a : le format de <langue>_glyph.abc n'est pas décodé) ; 25 entrées au plus pour
le perso (le maximum du jeu, Makoto et Nine) ; fichier sous 0x1823B0 octets et moins de 8500 identifiants
(limites du chargeur, 0x006B258D et 0x006B312B). N'écrase jamais un fichier existant.

Fichiers du jeu : des données. Travailler sur des copies ; ne pas publier le fichier de textes entier.
"""
import argparse
import json
import re
import sys
from pathlib import Path

FIELDS = ("NAME", "CMD", "ICON", "GAUGE")   # le reste = TEXT (table 0x00A0500C, 5e entrée vide)
ORDER = ("NAME", "CMD", "GAUGE", "ICON", "TEXT")   # ordre des lignes dans les entrées du jeu
CATEGORIES = "ABCDE"
MAX_SIZE = 0x1823B0
MAX_IDS = 0x2134
MAX_ID_LEN = 63
MAX_ENTRIES = 25
CODE_MAX = 32


class Idlist:
    """Le fichier découpé comme le lit le jeu : commentaires et paires (identifiant, texte)."""

    def __init__(self, raw):
        if raw[:2] != b"\xff\xfe":
            raise ValueError("pas de BOM UTF-16 LE en tête : pas un fichier _idlist.txt du jeu ?")
        self.raw = raw
        text = raw[2:].decode("utf-16-le")
        lines = text.split("\r\n")
        self.tail_newline = text.endswith("\r\n")
        if self.tail_newline:
            lines.pop()
        self.items = []   # ("c", ligne) ou ("p", identifiant, texte)
        i = 0
        while i < len(lines):
            line = lines[i]
            if "\n" in line or "\r" in line:
                raise ValueError(f"ligne {i + 1} : fin de ligne autre que CRLF")
            if line[:1].isascii() and line[:1].isalpha():
                if i + 1 >= len(lines):
                    raise ValueError(f"ligne {i + 1} : identifiant sans ligne de texte")
                self.items.append(("p", line, lines[i + 1]))
                i += 2
            else:
                self.items.append(("c", line))
                i += 1

    def build(self):
        out = []
        for item in self.items:
            out.extend(item[1:])
        text = "\r\n".join(out) + ("\r\n" if self.tail_newline else "")
        return b"\xff\xfe" + text.encode("utf-16-le")

    def pairs(self):
        return [(item[1], item[2]) for item in self.items if item[0] == "p"]

    def entries(self, perso):
        """La liste de XX comme la construit 0x006A4860 : [{catégorie, NAME, CMD..., index}]."""
        prefix = f"CMDLIST_{perso}_"
        result = []
        for index, item in enumerate(self.items):
            if item[0] != "p" or not item[1].startswith(prefix):
                continue
            ident, text = item[1], item[2]
            rest = ident[len(prefix):]
            field = next((f for f in FIELDS if rest.startswith(f)), "TEXT")
            if field == "NAME":
                letter = rest[5:6]
                category = letter if letter in CATEGORIES else "A"
                result.append({"categorie": category, "ids": {"NAME": ident}, "NAME": text, "index": [index]})
            elif not result:
                raise ValueError(f"{ident} avant tout NAME : le jeu l'écrirait hors de sa liste")
            else:
                result[-1]["ids"][field] = ident
                result[-1][field] = text
                result[-1]["index"].append(index)
        return result


def shown_chars(idl):
    """Caractères des textes de command list du fichier (hors codes ^) : le jeu les affiche déjà."""
    chars = set()
    for ident, text in idl.pairs():
        if ident.startswith("CMDLIST_"):
            chars |= set(plain(text))
    return chars


def codes(text):
    """[(début, fin, lettre, nom)] des codes ^x...; ; ValueError si l'un n'est pas fermé comme le veut le jeu."""
    found = []
    i = 0
    while i < len(text):
        if text[i] != "^":
            i += 1
            continue
        if i + 1 >= len(text):
            raise ValueError("'^' en fin de texte")
        end = text.find(";", i + 2)
        if end < 0 or end - (i + 2) >= CODE_MAX:
            raise ValueError(f"code {text[i:i + 12]!r}... sans ';' dans les {CODE_MAX} caractères")
        found.append((i, end + 1, text[i + 1], text[i + 2:end]))
        i = end + 1
    return found


def plain(text):
    """Le texte sans ses codes ^ ; un texte aux codes non fermés est rendu tel quel."""
    try:
        found = codes(text)
    except ValueError:
        return text
    out, last = [], 0
    for start, end, _, _ in found:
        out.append(text[last:start])
        last = end
    out.append(text[last:])
    return "".join(out)


def check_file(idl, quiet=False):
    problems = []
    size = len(idl.raw)
    pairs = idl.pairs()
    if size >= MAX_SIZE:
        problems.append(f"fichier de {size} octets, le jeu refuse à partir de {MAX_SIZE}")
    if len(pairs) >= MAX_IDS:
        problems.append(f"{len(pairs)} identifiants, le jeu s'arrête à {MAX_IDS}")
    seen = {}
    unclosed = []
    for ident, text in pairs:
        if not ident.isascii():
            problems.append(f"identifiant non ASCII : {ident!r}")
        if len(ident) > MAX_ID_LEN:
            problems.append(f"identifiant de plus de {MAX_ID_LEN} caractères : {ident}")
        seen[ident] = seen.get(ident, 0) + 1
        try:
            codes(text)
        except ValueError:
            unclosed.append(ident)
    doubles = [i for i, n in seen.items() if n > 1]
    if not quiet:
        print(f"{size} octets (limite {MAX_SIZE}), {len(pairs)} identifiants (limite {MAX_IDS}), "
              f"{len(doubles)} en double dans le fichier")
        # Le jeu en a lui-même (noms de stages : « AM 10^30 »), sans doute affichés codes désactivés.
        print(f"textes avec un ^ non fermé : {len(unclosed)} ({', '.join(unclosed[:4])}"
              f"{'...' if len(unclosed) > 4 else ''})")
    return problems, doubles


def show(entries, first=0):
    for n, e in enumerate(entries, first):
        print(f"{n:2} {e['categorie']}  {e['ids']['NAME']}")
        for field in ("NAME", "CMD", "GAUGE", "ICON", "TEXT"):
            if field in e:
                print(f"       {field:5} {e[field]}")


def cmd_lister(args):
    idl = Idlist(Path(args.idlist).read_bytes())
    entries = idl.entries(args.perso.upper())
    show(entries)
    print(f"{len(entries)} entrées")


def cmd_verifier(args):
    raw = Path(args.idlist).read_bytes()
    idl = Idlist(raw)
    if idl.build() != raw:
        print("ATTENTION : le découpage ne redonne pas le fichier à l'octet près")
    problems, _ = check_file(idl)
    counts = {}
    for ident, _ in idl.pairs():
        m = re.match(r"CMDLIST_([A-Z0-9]+)_NAME_", ident)
        if m:
            counts[m.group(1)] = counts.get(m.group(1), 0) + 1
    print("entrées par perso :", " ".join(f"{k}={v}" for k, v in sorted(counts.items(), key=lambda kv: -kv[1])))
    print(f"caractères employés dans les command lists : {len(shown_chars(idl))}")
    for p in problems:
        print("PROBLÈME :", p)
    return 1 if problems else 0


def load_specs(paths):
    """Les entrées des fichiers JSON, dans l'ordre : un fichier tient une entrée (objet) ou plusieurs (liste)."""
    specs = []
    for path in paths:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        for spec in (data if isinstance(data, list) else [data]):
            specs.append((Path(path).name, spec))
    return specs


def insert_entry(idl, spec, langue):
    """Insère une entrée dans idl (en mémoire). Renvoie (problèmes, identifiants, entrée après laquelle)."""
    perso, category, suffix = spec["perso"].upper(), spec["categorie"].upper(), spec["suffixe"]
    if langue not in spec["textes"]:
        return [f"pas de textes pour la langue {langue!r}"], None, None
    texts = spec["textes"][langue]
    if category not in CATEGORIES:
        return [f"catégorie {category!r} : A, B, C, D ou E"], None, None

    problems = []
    ids = {f: (f"CMDLIST_{perso}_NAME_{category}_{suffix}" if f == "NAME" else f"CMDLIST_{perso}_{f}_{suffix}")
           for f in ORDER}
    existing = {ident for ident, _ in idl.pairs()}
    used_names = set()
    for _, text in idl.pairs():
        try:
            used_names |= {name for _, _, letter, name in codes(text) if letter == "m"}
        except ValueError:
            pass
    shown = shown_chars(idl)
    for field in ORDER:
        ident = ids[field]
        if field not in texts:
            if field in ("NAME", "CMD", "TEXT"):
                problems.append(f"{field} manque")
            continue
        if ident in existing:
            problems.append(f"{ident} existe déjà dans le fichier")
        if not ident.isascii() or len(ident) > MAX_ID_LEN or not ident[0].isalpha():
            problems.append(f"identifiant refusé par le chargeur : {ident!r}")
        text = texts[field]
        if "\r" in text or "\n" in text:
            problems.append(f"{field} : un texte tient sur une ligne (^n; pour aller à la ligne)")
        try:
            for _, _, letter, name in codes(text):
                if letter == "m" and name not in used_names:
                    problems.append(f"{field} : code ^m{name}; jamais employé dans le fichier, image inconnue")
        except ValueError as error:
            problems.append(f"{field} : {error}")
            continue
        missing = sorted({ch for ch in plain(text) if ch not in shown})
        if missing:
            problems.append(f"{field} : caractères qu'aucune command list de ce fichier n'emploie : "
                            f"{ascii(''.join(missing))}")

    entries = idl.entries(perso)
    if not entries:
        problems.append(f"aucune entrée CMDLIST_{perso}_ dans le fichier")
    if len(entries) + 1 > MAX_ENTRIES:
        problems.append(f"{len(entries) + 1} entrées pour {perso} : le jeu n'en a jamais plus de {MAX_ENTRIES}")
    after = spec.get("apres")
    if after:
        target = [e for e in entries if e["ids"]["NAME"].endswith(f"_{after}")]
        if len(target) != 1:
            problems.append(f"entrée 'apres' {after!r} : {len(target)} trouvée(s)")
    else:
        target = [e for e in entries if e["categorie"] == category][-1:]
        if not target:
            problems.append(f"aucune entrée de catégorie {category} chez {perso} : donner 'apres'")
    if problems:
        return problems, ids, None

    position = max(target[0]["index"]) + 1
    idl.items[position:position] = [("p", ids[f], texts[f]) for f in ORDER if f in texts]
    return [], ids, target[0]["ids"]["NAME"]


def cmd_ajouter(args):
    raw = Path(args.idlist).read_bytes()
    out = Path(args.output)
    if out.exists():
        sys.exit(f"{out} existe déjà : choisir un autre nom")
    idl = Idlist(raw)
    if idl.build() != raw:
        sys.exit("le découpage ne redonne pas le fichier à l'octet près : rien écrit")
    langue = args.langue or Path(args.idlist).name.split("_")[0].lower()
    specs = load_specs(args.entree)
    before = {}
    added = []
    for source, spec in specs:
        perso = spec["perso"].upper()
        before.setdefault(perso, len(idl.entries(perso)))
        problems, ids, after = insert_entry(idl, spec, langue)
        if problems:
            for p in problems:
                print(f"REFUS ({source}, {spec.get('suffixe')}) :", p)
            sys.exit(1)
        added.append((perso, ids["NAME"], after))
    result = idl.build()

    check = Idlist(result)
    file_problems, _ = check_file(check, quiet=True)
    if file_problems:
        for p in file_problems:
            print("REFUS :", p)
        sys.exit(1)
    for perso, count in before.items():
        names = [e["ids"]["NAME"] for e in check.entries(perso)]
        mine = [name for p, name, _ in added if p == perso]
        assert len(names) == count + len(mine) and all(name in names for name in mine)
    out.write_bytes(result)
    print(f"{out} : {len(raw)} -> {len(result)} octets, {len(added)} entrée(s) ajoutée(s)")
    for perso, name, after in added:
        entries = check.entries(perso)
        n = [e["ids"]["NAME"] for e in entries].index(name)
        print(f"--- {perso} : {len(entries)} entrées, la nouvelle en n° {n}, après {after}")
        show([entries[n]], n)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("lister", help="la command list d'un perso, comme le jeu la construit")
    p.add_argument("idlist")
    p.add_argument("perso", help="code à 2 lettres : BN, RG...")
    p.set_defaults(run=cmd_lister)
    p = sub.add_parser("verifier", help="limites du chargeur, codes ^, police")
    p.add_argument("idlist")
    p.set_defaults(run=cmd_verifier)
    p = sub.add_parser("ajouter", help="insère les entrées décrites par un ou plusieurs fichiers JSON")
    p.add_argument("idlist")
    p.add_argument("entree", nargs="+", help="fichiers JSON, appliqués dans l'ordre")
    p.add_argument("-o", "--output", required=True)
    p.add_argument("--langue")
    p.set_defaults(run=cmd_ajouter)
    args = parser.parse_args()
    sys.exit(args.run(args) or 0)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
