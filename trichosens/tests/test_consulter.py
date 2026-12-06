"""Orientation vers un professionnel et compléments facultatifs."""

import datetime as dt

from fastapi.testclient import TestClient

from app import professionnels, sante
from app.engine import run_diagnostic
from app.evolution import ResumeSuivi
from app.main import app
from app.questionnaire import validate

client = TestClient(app)
BASE = {"type_cheveux": "3C", "epaisseur": "moyen", "densite": "forte", "porosite": "forte",
        "elasticite": "equilibre", "cuir_chevelu": "normal", "chaleur": "jamais", "objectif": "hydratation"}
FORM = {**BASE, "preoccupations": ["secheresse"], "gene_secheresse": "beaucoup"}


def orient(gene, intensite="beaucoup", **kw):
    a = validate({**BASE, "preoccupations": [gene], "intensites": {gene: intensite}, **kw})
    return a, sante.orientation(a, kw.pop("precedent", None))


def noms(o):
    return [s["nom"] for s in o["specialistes"]]


def test_quand_consulter_toujours_affiche():
    r = client.post("/diagnostic", data=FORM).text
    assert "Quand consulter un professionnel ?" in r and "après 3 mois" in r
    assert "Parlez-en à un professionnel de santé" not in r


def test_demangeaisons_intenses_vers_dermatologue():
    _, o = orient("demangeaisons", "enormement")
    assert noms(o) == [sante.DERMATO]
    r = client.post("/diagnostic", data={**BASE, "preoccupations": ["demangeaisons"],
                                         "gene_demangeaisons": "enormement"}).text
    assert "Un avis professionnel est conseillé" in r and 'id="orientation"' in r
    assert o["annuaire"]["url"].startswith("https://")
    _, o = orient("demangeaisons", "un_peu")
    assert o["specialistes"] == []


def test_pellicules_importantes_vers_dermatologue():
    _, o = orient("pellicules", "enormement")
    assert sante.DERMATO in noms(o)


def test_gene_qui_persiste_plus_de_3_mois():
    today = dt.date(2026, 12, 4)
    avant = ResumeSuivi(id="x", date=today - dt.timedelta(days=120), type_cheveux="3C",
                        intensites={"chute": "beaucoup"})
    a = validate({**BASE, "preoccupations": ["chute"], "intensites": {"chute": "beaucoup"}})
    o = sante.orientation(a, avant, today)
    assert o["persistantes"] == ["chute"] and sante.GENERALISTE in noms(o)
    recent = avant.model_copy(update={"date": today - dt.timedelta(days=30)})
    assert sante.orientation(a, recent, today)["persistantes"] == []
    mieux = avant.model_copy(update={"intensites": {"chute": "enormement"}})
    assert sante.orientation(a, mieux, today)["persistantes"] == []


def test_persistance_dans_le_resultat():
    today = dt.date(2026, 12, 4)
    avant = ResumeSuivi(id="x", date=today - dt.timedelta(days=100), type_cheveux="3C",
                        intensites={"pellicules": "beaucoup"})
    a = validate({**BASE, "preoccupations": ["pellicules"], "intensites": {"pellicules": "beaucoup"}})
    d = run_diagnostic(a, today=today, precedent=avant)
    assert d.orientation["persistantes"] == ["pellicules"]


def test_contacts_de_professionnels(tmp_path):
    f = tmp_path / "pros.csv"
    f.write_text("nom;specialite;ville;pays;site;telephone;teleconsultation;description;actif\n"
                 "Dr Martin;Dermatologue;Poissy;FR;https://exemple.fr/rdv;01 23 45 67 89;oui;Cuir chevelu;oui\n"
                 "Dr Inactif;Dermatologue;Paris;FR;;;;;non\n"
                 "Dr Http;Dermatologue;Paris;FR;http://pas-sur.fr;;;;oui\n", encoding="utf-8")
    pros = professionnels.charger(f)
    assert [p.nom for p in pros] == ["Dr Martin"] and pros[0].teleconsultation


def test_annuaire_vide_par_defaut():
    assert professionnels.pour(sante.DERMATO) == []


def test_complements_facultatifs():
    form = {**BASE, "preoccupations": ["chute"], "gene_chute": "beaucoup"}
    r = client.post("/diagnostic", data=form).text
    assert "Un complément alimentaire peut aussi vous aider" in r
    assert "ne sont pas comptées dans le budget" in r
    assert "Un complément alimentaire peut aussi vous aider" not in client.post("/diagnostic", data=FORM).text
