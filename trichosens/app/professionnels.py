"""Professionnels partenaires vers qui orienter après le diagnostic.

Pour l'instant la liste est vide : le diagnostic indique quel professionnel consulter et
renvoie vers l'annuaire officiel de l'Assurance maladie. Pour ajouter des contacts plus
tard, remplissez app/data/professionnels.csv (une ligne par professionnel, « actif » à
« oui ») : ils apparaîtront sous la spécialité correspondante, sans autre changement.
Ne jamais y inscrire quelqu'un sans son accord écrit.
"""

import csv
from dataclasses import asdict, dataclass
from functools import lru_cache
from pathlib import Path

FICHIER = Path(__file__).parent / "data" / "professionnels.csv"
ANNUAIRE = {"label": "Annuaire santé de l'Assurance maladie (France)",
            "url": "https://annuaire.sante.ameli.fr/"}


@dataclass(frozen=True)
class Professionnel:
    nom: str
    specialite: str  # même libellé que dans sante.py (ex. « Dermatologue »)
    ville: str = ""
    pays: str = "FR"
    site: str = ""
    telephone: str = ""
    teleconsultation: bool = False
    description: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


@lru_cache(maxsize=1)
def charger(fichier: Path = FICHIER) -> tuple[Professionnel, ...]:
    if not fichier.exists():
        return ()
    with fichier.open(encoding="utf-8") as f:
        lignes = list(csv.DictReader(f, delimiter=";"))
    return tuple(
        Professionnel(nom=l["nom"].strip(), specialite=l["specialite"].strip(),
                      ville=l.get("ville", "").strip(), pays=l.get("pays", "FR").strip() or "FR",
                      site=l.get("site", "").strip(), telephone=l.get("telephone", "").strip(),
                      teleconsultation=l.get("teleconsultation", "").strip().lower() == "oui",
                      description=l.get("description", "").strip())
        for l in lignes
        if l.get("nom", "").strip() and l.get("actif", "").strip().lower() == "oui"
        and (not l.get("site", "").strip() or l["site"].strip().startswith("https://")))


def pour(specialite: str) -> list[Professionnel]:
    return [p for p in charger() if p.specialite == specialite]
