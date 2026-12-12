"""Statistiques anonymes enrichies et profil cheveux gardé avec l'accord de la personne."""

import sqlite3

import pytest
from fastapi.testclient import TestClient

from app import admin, inscriptions
from app.main import app
from app.stats import stats, tranche_prix

client = TestClient(app)
FORM = {
    "type_cheveux": "3C", "epaisseur": "moyen", "densite": "forte", "porosite": "inconnue",
    "cuir_chevelu": "sec", "preoccupations": ["secheresse", "casse"], "gene_secheresse": "beaucoup",
    "gene_casse": "un_peu", "chaleur": "jamais", "objectif": "hydratation", "budget": "petit",
    "sante": ["carence_fer"], "periodes": ["grossesse"],
}


def total(evt, val=None):
    return sum(n for _, e, v, n in stats.lire(1) if e == evt and (val is None or v == val))


def test_tranches_de_prix():
    assert [tranche_prix(x) for x in (0, 12, 25, 45, 80, 150)] == [
        "inconnu", "moins_20", "20_40", "40_60", "60_100", "plus_100"]


def test_croisements_anonymes_comptes():
    avant = {e: total(e) for e in ("gene_par_famille", "gene_intensite", "cout_pour_commencer",
                                    "produit_conseille", "budget_par_famille")}
    client.post("/diagnostic", data=FORM)
    assert total("gene_par_famille") == avant["gene_par_famille"] + 2
    assert total("gene_intensite", "secheresse.beaucoup") >= 1
    assert total("budget_par_famille") == avant["budget_par_famille"] + 1
    assert total("cout_pour_commencer") == avant["cout_pour_commencer"] + 1
    assert total("produit_conseille") > avant["produit_conseille"]
    valeurs = {v for _, e, v, n in stats.lire(1)}
    assert "autre" not in {v for _, e, v, n in stats.lire(1) if e == "gene_par_famille"}
    assert not {"carence_fer", "grossesse"} & valeurs


def test_tableau_de_bord_montre_les_croisements(monkeypatch):
    monkeypatch.setenv("ADMIN_CLE", "secret")
    client.post("/diagnostic", data=FORM)
    r = client.get("/admin?cle=secret").text
    assert "Gênes par famille de cheveux" in r and "Coût pour commencer" in r
    assert "· Sécheresse" in r


@pytest.fixture
def inscrits(monkeypatch):
    s = inscriptions.Memoire()
    monkeypatch.setattr(inscriptions, "stockage", s)
    monkeypatch.setattr(inscriptions, "limiteur", inscriptions.Limiteur(par_heure=50))
    return s


PROFIL = {"garder_profil": True, "profil_type": "3C", "profil_genes": "secheresse,casse,inconnue",
          "profil_objectif": "hydratation", "profil_budget": "petit", "profil_parcours": "adulte"}


def test_profil_garde_avec_accord(inscrits):
    r = client.post("/api/inscription", json={"email": "awa@exemple.fr", "conseils": True, **PROFIL})
    assert r.status_code == 200
    p = inscrits.lister()[0].profil
    assert p == {"type": "3C", "famille": p["famille"], "genes": ["secheresse", "casse"],
                 "objectif": "hydratation", "budget": "petit", "parcours": "adulte"}
    assert p["famille"]


def test_pas_de_profil_sans_la_case(inscrits):
    client.post("/api/inscription", json={"email": "lea@exemple.fr", "conseils": True,
                                          **{**PROFIL, "garder_profil": False}})
    assert inscrits.lister()[0].profil == {}


def test_pas_de_profil_pour_les_ados_ni_valeurs_inventees(inscrits):
    client.post("/api/inscription", json={"email": "ado@exemple.fr", "conseils": True,
                                          **{**PROFIL, "profil_parcours": "ado"}})
    client.post("/api/inscription", json={"email": "x@exemple.fr", "conseils": True,
                                          **{**PROFIL, "profil_budget": "<script>", "profil_objectif": "zz"}})
    par_email = {i.email: i.profil for i in inscrits.lister()}
    assert par_email["ado@exemple.fr"] == {}
    assert par_email["x@exemple.fr"]["budget"] == "" and par_email["x@exemple.fr"]["objectif"] == ""


def test_formulaire_propose_le_profil_sauf_aux_ados():
    r = client.post("/diagnostic", data=FORM).text
    assert 'name="garder_profil"' in r and 'name="profil_genes" value="secheresse,casse"' in r
    assert "carence_fer" not in r.split("data-inscription")[1].split("</form>")[0]
    ado = {**FORM, "pour": "ado", "age_jeune": "12_14"}
    assert 'name="garder_profil"' not in client.post("/diagnostic", data=ado).text


def test_sans_javascript(inscrits):
    client.post("/inscription", data={"email": "nina@exemple.fr", "conseils": "oui", "garder_profil": "oui",
                                      "profil_type": "4C", "profil_genes": "casse", "profil_parcours": "enfant"})
    p = inscrits.lister()[0].profil
    assert p["type"] == "4C" and p["parcours"] == "enfant" and p["genes"] == ["casse"]


def test_base_existante_recoit_la_colonne_profil(tmp_path):
    chemin = tmp_path / "i.db"
    with sqlite3.connect(chemin) as c:  # table créée par l'ancienne version
        c.execute("CREATE TABLE inscriptions (email TEXT PRIMARY KEY, conseils BOOLEAN NOT NULL,"
                  " partenaires BOOLEAN NOT NULL, type_cheveux TEXT NOT NULL DEFAULT '',"
                  " cree_le TEXT NOT NULL, version TEXT NOT NULL)")
        c.execute("INSERT INTO inscriptions VALUES ('old@x.fr', 1, 0, '', '2026-11-30T10:00:00+00:00', 'v1')")
    base = inscriptions.BaseSQL(lambda: sqlite3.connect(chemin), marque="?")
    i = inscriptions.valider({"email": "new@x.fr", "conseils": "oui", **PROFIL})
    i.cree_le = inscriptions.dt.datetime.now(inscriptions.dt.timezone.utc)
    base.ajouter(i)
    lus = {x.email: x for x in inscriptions.BaseSQL(lambda: sqlite3.connect(chemin), marque="?").lister()}
    assert lus["old@x.fr"].profil == {} and lus["new@x.fr"].profil["genes"] == ["secheresse", "casse"]


def test_admin_segments_et_export(inscrits, monkeypatch):
    monkeypatch.setenv("ADMIN_CLE", "secret")
    client.post("/api/inscription", json={"email": "awa@exemple.fr", "conseils": True, "partenaires": True,
                                          **PROFIL})
    client.post("/api/inscription", json={"email": "lea@exemple.fr", "conseils": True})
    r = client.get("/admin/inscriptions?cle=secret").text
    assert "Profils gardés (1)" in r and "Sécheresse" in r
    csv = client.get("/admin/inscriptions.csv?cle=secret").text
    assert "profil_garde;famille;genes;objectif;budget;parcours" in csv
    assert "secheresse|casse;hydratation;petit;adulte" in csv
    assert admin.segments([]) == []


def test_politique_de_confidentialite():
    r = client.get("/confidentialite").text
    assert "Garder mon profil cheveux" in r and "jamais vendus ni transmis aux marques" in r
