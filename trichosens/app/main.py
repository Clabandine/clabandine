"""Application web Bissil.

Lancer en local :  uvicorn app.main:app --reload   (depuis le dossier trichosens/)
"""

import datetime as dt
import hmac
import json
import logging
import os
import re
from pathlib import Path
from urllib.parse import quote

from fastapi import FastAPI, File, Form, HTTPException, Query, Request, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import ValidationError
from starlette.concurrency import run_in_threadpool

from . import photo as photo_ai
from .catalog import CATEGORIES, VERIFICATION_MAX_JOURS, load_catalog, offres_par_id, raison_a_revoir
from .clicks import counter as clics
from . import admin, stats as statistiques
from .stats import stats
from .engine import MOMENTS, NEEDS, PHASES, run_diagnostic
from .evolution import TENDANCE_LABEL, ResumeSuivi
from .feedback import lien_avis
from .partage import texte_partage
from .hair_types import FAMILLES, HAIR_TYPES
from .pain_points import INTENSITES, PAIN_POINTS
from .questionnaire import PHASES_PARCOURS, QUESTIONS, STEPS, InvalidAnswers, validate
from .reminders import JOURS, RAPPELS, build_ics
from . import specifiques as trouver
from . import texte as texte_libre
from . import legal
from . import partenaires
from . import inscriptions
from . import liens_admin

logging.basicConfig(level=logging.INFO)

BASE_DIR = Path(__file__).parent
# Questionnaire d'avis des testeurs (modifiable avec la variable d'environnement AVIS_URL).
AVIS_URL = os.environ.get(
    "AVIS_URL",
    "https://docs.google.com/forms/d/e/1FAIpQLSe5vH5uiouUbUPDXzPx-1ez6kIwnHbCByc8VU3u0stc92FnTw/viewform",
)
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(
    title="Bissil",
    description="Comprendre ses cheveux. Trouver les bons soins. Révéler leur potentiel.",
    version="0.2.0",
)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")


def visuel(name: str) -> str:
    """Adresse de l'image d'une réponse : la photo si elle existe, sinon l'illustration."""
    for ext in ("jpg", "jpeg", "webp", "png"):
        if (STATIC_DIR / "img" / "photos" / f"{name}.{ext}").exists():
            return f"/static/img/photos/{name}.{ext}"
    return f"/static/img/illustrations/{name}.svg"


CARROUSEL_DIR = STATIC_DIR / "img" / "carrousel"
CARROUSEL_DEFAUT = ["1B", "2B", "3A", "3C", "4A", "4C"]


def carrousel() -> list[dict]:
    """Photos du carrousel de l'accueil.

    Déposez des portraits dans static/img/carrousel/ : ils s'affichent par ordre alphabétique.
    Un nom qui commence par un type (ex. « 3b-portrait.jpg ») ajoute la légende « Type 3B ».
    Sans photo dans ce dossier, le carrousel montre les photos des types de cheveux.
    """
    fichiers = sorted(f for f in CARROUSEL_DIR.glob("*")
                      if f.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"})
    if fichiers:
        slides = []
        for f in fichiers:
            code = f.stem[:2].upper()
            t = HAIR_TYPES.get(code)
            slides.append({
                "src": f"/static/img/carrousel/{f.name}",
                "legende": f"Type {t.code} · {t.nom}" if t else "",
                "alt": f"Portrait, cheveux de type {t.code}" if t else "Portrait",
            })
        return slides
    return [{"src": visuel(HAIR_TYPES[c].visuel), "legende": f"Type {c} · {HAIR_TYPES[c].nom}",
             "alt": f"Cheveux de type {c}"} for c in CARROUSEL_DEFAUT]


def logo_url() -> str | None:
    """Logo de la marque s'il a été déposé dans static/img/ (logo.png, logo.svg ou logo.webp)."""
    for ext in ("png", "svg", "webp", "jpg"):
        if (STATIC_DIR / "img" / f"logo.{ext}").exists():
            return f"/static/img/logo.{ext}"
    return None


# Pays proposés pour la livraison (les liens d'achat portent les mêmes codes).
PAYS_LIVRAISON = {
    "FR": "France", "BE": "Belgique", "LU": "Luxembourg", "CH": "Suisse", "MC": "Monaco",
    "CA": "Canada", "US": "États-Unis", "GB": "Royaume-Uni", "DE": "Allemagne",
    "AUTRE": "Autre pays",
}

templates.env.globals.update(
    logo_url=logo_url, carrousel=carrousel,
    NEEDS=NEEDS, MOMENTS=MOMENTS, CATEGORIES=CATEGORIES, INTENSITES=INTENSITES, visuel=visuel,
    FAMILLES=FAMILLES, AVIS_URL=AVIS_URL, lien_avis=lien_avis, texte_partage=texte_partage,
    PAIN_LABELS={pid: p.label for pid, p in PAIN_POINTS.items()},
    JOURS=JOURS, RAPPELS=RAPPELS, PHASES=PHASES, TENDANCE_LABEL=TENDANCE_LABEL,
    TROUVER=trouver, PHASES_PARCOURS=PHASES_PARCOURS,
    PAYS_LIVRAISON=PAYS_LIVRAISON, TYPES_PARTENAIRES=partenaires.TYPES,
    EDITEUR=legal.EDITEUR, HEBERGEUR=legal.HEBERGEUR, MISE_A_JOUR=legal.MISE_A_JOUR,
)


@app.middleware("http")
async def marquer_les_pages(request: Request, call_next):
    """Repère les vraies pages du site, pour que l'application hors connexion ne garde
    jamais en cache une page d'attente de l'hébergeur."""
    reponse = await call_next(request)
    reponse.headers["X-Bissil"] = "1"
    return reponse


@app.get("/sante", include_in_schema=False)
def sante():
    """Utilisé par l'hébergeur pour vérifier que le site répond."""
    return {"statut": "ok"}


# --- Pages -------------------------------------------------------------------


ROBOTS = re.compile(r"bot|crawl|spider|slurp|preview|monitor|uptime|headless|curl|wget|python",
                    re.IGNORECASE)


def _compter(request: Request, evenement: str, valeur: str = "") -> None:
    """Compte une visite, sauf pour les robots et les outils de surveillance."""
    if not ROBOTS.search(request.headers.get("user-agent", "")):
        stats.compter(evenement, valeur)


@app.get("/", response_class=HTMLResponse)
def accueil(request: Request, source: str = ""):
    _compter(request, "ouverture_app" if source == "app" else "visite_accueil")
    return templates.TemplateResponse(request, "index.html")


def _form_context(answers: dict, errors: dict) -> dict:
    return {
        "steps": STEPS,
        "questions": QUESTIONS,
        "answers": answers,
        "errors": errors,
        "photo_active": photo_ai.is_enabled(),
    }


@app.get("/diagnostic", response_class=HTMLResponse)
def diagnostic_form(request: Request, pour: str = "", mode: str = ""):
    # /diagnostic?pour=enfant ou ?pour=ado ouvre directement le bon parcours ;
    # ?mode=complet ouvre directement le diagnostic complet.
    answers = {"pour": pour} if pour in {"adulte", "enfant", "ado"} else {}
    if mode in {"express", "complet"}:
        answers["mode"] = mode
    _compter(request, "diagnostic_ouvert", answers.get("pour", ""))
    return templates.TemplateResponse(request, "diagnostic.html", _form_context(answers, {}))


def _parse_photo(raw: str | None) -> photo_ai.AnalysePhoto | None:
    """Relit l'analyse photo renvoyée par le navigateur ; l'ignore si elle est invalide."""
    if not raw:
        return None
    try:
        return photo_ai.AnalysePhoto.model_validate_json(raw)
    except ValidationError:
        return None


def _parse_precedent(raw: str | None) -> ResumeSuivi | None:
    """Relit le résumé du diagnostic précédent envoyé par le navigateur."""
    if not raw:
        return None
    try:
        return ResumeSuivi.model_validate_json(raw)
    except ValidationError:
        return None


@app.get("/acheter/{offre_id}")
def acheter(request: Request, offre_id: str):
    """Compte le clic puis redirige vers le revendeur (seulement les liens du catalogue)."""
    offre = offres_par_id(liens_admin.catalogue_complet(load_catalog())).get(offre_id)
    if not offre:
        raise HTTPException(status_code=404, detail="Lien introuvable.")
    clics.add(offre.id)
    _compter(request, "clic_produit", offre.produit_id)
    _compter(request, "clic_marchand", re.sub(r"[^A-Za-z0-9_.-]", "_", offre.marchand))
    return RedirectResponse(offre.url, status_code=302)


def _verifier_cle(cle: str) -> None:
    """Pages d'administration : clé ADMIN_CLE obligatoire, sinon la page « n'existe pas »."""
    attendue = os.environ.get("ADMIN_CLE", "")
    if not attendue or not hmac.compare_digest(cle, attendue):
        raise HTTPException(status_code=404)


@app.get("/admin", response_class=HTMLResponse, include_in_schema=False)
def admin_tableau(request: Request, cle: str = "", jours: int = 30):
    """Tableau de bord : statistiques anonymes, protégé par la clé ADMIN_CLE."""
    _verifier_cle(cle)
    jours = jours if jours in admin.PERIODES else 30
    return templates.TemplateResponse(request, "admin_tableau.html", {
        "tableau": admin.tableau(stats, jours), "cle": cle,
        "legal_manquant": legal.manquants(), "nb_demandes": len(partenaires.stockage.lister()),
        "nb_inscrits": len(inscriptions.stockage.lister())})


@app.get("/admin/export.csv", include_in_schema=False)
def admin_export(cle: str = "", jours: int = 90):
    _verifier_cle(cle)
    jours = max(1, min(jours, 3650))
    return Response("\ufeff" + admin.export_csv(stats, jours), media_type="text/csv; charset=utf-8",
                    headers={"Content-Disposition": 'attachment; filename="bissil-stats.csv"'})


@app.get("/admin/catalogue", response_class=HTMLResponse, include_in_schema=False)
def admin_catalogue(request: Request, cle: str = ""):
    """Fiches produits à revoir (jamais vérifiées, trop anciennes, sans lien)."""
    _verifier_cle(cle)
    catalog = load_catalog()
    a_revoir = [(p, r) for p in catalog if (r := raison_a_revoir(p))]
    return templates.TemplateResponse(request, "admin_catalogue.html", {
        "a_revoir": a_revoir, "nb_produits": len(catalog), "cle": cle,
        "mois": VERIFICATION_MAX_JOURS // 30,
    })


@app.get("/admin/clics", response_class=HTMLResponse, include_in_schema=False)
def admin_clics(request: Request, cle: str = ""):
    """Statistiques de clics, protégées par la clé ADMIN_CLE (variable d'environnement)."""
    _verifier_cle(cle)
    catalog = load_catalog()
    offres = offres_par_id(catalog)
    produits = {p.id: p for p in catalog}
    lignes = []
    for oid, n in clics.snapshot():
        o = offres.get(oid)
        if o:
            lignes.append({"produit": produits[o.produit_id].nom_complet, "marchand": o.marchand,
                           "affilie": o.affilie, "clics": n})
    return templates.TemplateResponse(request, "admin_clics.html", {
        "lignes": lignes, "depuis": clics.depuis, "nb_liens": len(offres),
        "nb_produits_avec_lien": sum(1 for p in catalog if p.offres), "nb_produits": len(catalog),
    })


@app.get("/rappels.ics")
def rappels_ics(
    request: Request,
    jours: list[str] = Query(default=[]),
    heure: str = "19:00",
    rappels: list[str] = Query(default=[]),
    masque: str = "chaque",
    prochain: str = "",
    type_cheveux: str = "",
):
    """Fichier agenda avec les rappels de routine choisis."""
    try:
        h = dt.time.fromisoformat(heure)
        prochain_point = dt.date.fromisoformat(prochain) if prochain else None
    except ValueError:
        raise HTTPException(status_code=422, detail="Heure ou date invalide.")
    if (set(jours) - set(JOURS) or set(rappels) - set(RAPPELS)
            or masque not in {"chaque", "alterne"}
            or (type_cheveux and type_cheveux not in HAIR_TYPES)):
        raise HTTPException(status_code=422, detail="Paramètres de rappel invalides.")
    if not rappels:
        raise HTTPException(status_code=422, detail="Choisissez au moins un rappel.")
    site = str(request.base_url).rstrip("/")
    _compter(request, "rappels_telecharges")
    ics = build_ics(jours=jours, heure=h, rappels=rappels, masque=masque,
                    prochain_point=prochain_point, type_cheveux=type_cheveux or "?",
                    site_url=site)
    return Response(ics, media_type="text/calendar; charset=utf-8",
                    headers={"Content-Disposition": 'attachment; filename="bissil-rappels.ics"'})


# --- Application installable (PWA) ------------------------------------------------

STATIQUE = Path(__file__).parent / "static"


@app.get("/sw.js", include_in_schema=False)
def service_worker():
    """Le service worker doit être servi depuis la racine pour couvrir tout le site."""
    version = (os.environ.get("RENDER_GIT_COMMIT") or "dev")[:12]
    code = (STATIQUE / "sw.js").read_text(encoding="utf-8").replace("__VERSION__", version)
    return Response(code, media_type="text/javascript; charset=utf-8",
                    headers={"Cache-Control": "no-cache"})


@app.get("/site.webmanifest", include_in_schema=False)
def manifeste():
    return Response((STATIQUE / "site.webmanifest").read_bytes(),
                    media_type="application/manifest+json")


@app.get("/.well-known/assetlinks.json", include_in_schema=False)
def assetlinks():
    """Lien avec l'application Android du Play Store (variables ANDROID_PACKAGE et
    ANDROID_CERT_SHA256, données par PWABuilder) ; absent tant qu'elle n'existe pas."""
    package = os.environ.get("ANDROID_PACKAGE", "").strip()
    empreintes = [e.strip() for e in os.environ.get("ANDROID_CERT_SHA256", "").split(",") if e.strip()]
    if not package or not empreintes:
        raise HTTPException(status_code=404)
    return JSONResponse([{
        "relation": ["delegate_permission/common.handle_all_urls"],
        "target": {"namespace": "android_app", "package_name": package,
                   "sha256_cert_fingerprints": empreintes},
    }])


@app.get("/application", response_class=HTMLResponse)
def application(request: Request):
    _compter(request, "page_application")
    return templates.TemplateResponse(request, "application.html")


@app.get("/hors-ligne", response_class=HTMLResponse, include_in_schema=False)
def hors_ligne(request: Request):
    return templates.TemplateResponse(request, "hors_ligne.html")


@app.get("/marques", response_class=HTMLResponse)
def marques(request: Request):
    _compter(request, "page_marques")
    return templates.TemplateResponse(request, "marques.html", {"form": {}, "erreurs": {}})


@app.post("/marques", response_class=HTMLResponse)
async def marques_demande(request: Request):
    form = dict(await request.form())
    ctx = {"form": form, "erreurs": {}}
    if form.get("site_web_2"):  # champ piège rempli par les robots : on ne garde rien
        return templates.TemplateResponse(request, "marques.html", {**ctx, "envoye": True})
    try:
        demande = partenaires.valider(form)
    except partenaires.DemandeInvalide as e:
        return templates.TemplateResponse(request, "marques.html", {**ctx, "erreurs": e.erreurs},
                                          status_code=422)
    if not partenaires.limiteur.autorise(_client_ip(request)):
        return templates.TemplateResponse(request, "marques.html", {
            **ctx, "erreurs": {"accord": "Trop de demandes envoyées : réessayez dans une heure."}},
            status_code=429)
    try:
        partenaires.enregistrer(demande)
    except Exception:
        logging.getLogger("trichosens").exception("Demande de partenariat non enregistrée")
        return templates.TemplateResponse(request, "marques.html", {
            **ctx, "erreurs": {"accord": "L'envoi n'a pas abouti : écrivez-nous directement par e-mail."}},
            status_code=503)
    stats.compter("demande_partenaire", demande.type)
    return templates.TemplateResponse(request, "marques.html", {**ctx, "envoye": True})


@app.post("/api/inscription")
async def api_inscription(request: Request):
    """Inscription facultative aux conseils et rappels par e-mail."""
    try:
        data = await request.json()
    except ValueError:
        data = None
    if not isinstance(data, dict):
        raise HTTPException(status_code=422, detail="Demande illisible.")
    return _inscrire(request, data)


@app.post("/inscription", response_class=HTMLResponse)
async def inscription_formulaire(request: Request):
    """Même inscription, sans JavaScript."""
    reponse = _inscrire(request, dict(await request.form()))
    titre = "Merci !" if reponse.status_code == 200 else "Inscription non enregistrée"
    message = json.loads(reponse.body)["message" if reponse.status_code == 200 else "detail"]
    return templates.TemplateResponse(request, "desinscription.html",
                                      {"titre": titre, "message": message},
                                      status_code=reponse.status_code)


def _inscrire(request: Request, data: dict) -> JSONResponse:
    if data.get("site"):  # champ piège : on fait comme si de rien n'était
        return JSONResponse({"message": "Merci ! Votre inscription est enregistrée."})
    try:
        inscription = inscriptions.valider(data)
    except inscriptions.InscriptionInvalide as e:
        return JSONResponse({"detail": str(e)}, status_code=422)
    if not inscriptions.limiteur.autorise(_client_ip(request)):
        return JSONResponse({"detail": "Trop de tentatives : réessayez dans une heure."}, status_code=429)
    try:
        inscriptions.inscrire(inscription)
    except Exception:
        logging.getLogger("trichosens").exception("Inscription non enregistrée")
        return JSONResponse({"detail": "L'inscription n'a pas abouti : réessayez plus tard."},
                            status_code=503)
    stats.compter("inscription_email", "partenaires" if inscription.partenaires else "conseils")
    return JSONResponse({"message": "Merci ! Votre inscription est enregistrée. Vous pouvez vous "
                                    "désinscrire à tout moment."})


@app.get("/desinscription", response_class=HTMLResponse)
def desinscription(request: Request):
    return templates.TemplateResponse(request, "desinscription.html")


@app.post("/desinscription", response_class=HTMLResponse)
async def desinscription_envoi(request: Request):
    email = " ".join(str((await request.form()).get("email") or "").split()).lower()
    if email:
        inscriptions.stockage.retirer(email)
    # Même réponse que l'adresse soit inscrite ou non : on ne révèle pas la liste.
    return templates.TemplateResponse(request, "desinscription.html", {
        "titre": "C'est fait", "message": "Si cette adresse était inscrite, elle a été supprimée de notre liste."})


@app.get("/admin/inscriptions", response_class=HTMLResponse, include_in_schema=False)
def admin_inscriptions(request: Request, cle: str = ""):
    _verifier_cle(cle)
    inscrits = inscriptions.stockage.lister()
    return templates.TemplateResponse(request, "admin_inscriptions.html", {
        "inscrits": inscrits, "cle": cle, "noms": admin.libelles(),
        "segments": admin.segments(inscrits),
        "persistant": inscriptions.stockage.persistant})


@app.get("/admin/inscriptions.csv", include_in_schema=False)
def admin_inscriptions_csv(cle: str = ""):
    _verifier_cle(cle)
    return Response("\ufeff" + inscriptions.export_csv(), media_type="text/csv; charset=utf-8",
                    headers={"Content-Disposition": 'attachment; filename="bissil-inscriptions.csv"'})


@app.get("/admin/liens", response_class=HTMLResponse, include_in_schema=False)
def admin_liens(request: Request, cle: str = "", message: str = "", erreur: str = ""):
    _verifier_cle(cle)
    catalogue = liens_admin.catalogue_complet(load_catalog())
    produits = [p for p in catalogue if p.categorie != "coffret"]
    a_faire = [p for p in produits if p.offres and all(o.recherche for o in p.offres)]
    return templates.TemplateResponse(request, "admin_liens.html", {
        "cle": cle, "produits": produits, "a_faire": len(a_faire), "message": message,
        "erreur": erreur, "persistant": liens_admin.stockage.persistant, "PAYS": PAYS_LIVRAISON})


@app.post("/admin/liens", include_in_schema=False)
async def admin_liens_envoi(request: Request):
    form = await request.form()
    cle = str(form.get("cle") or "")
    _verifier_cle(cle)
    produit_id, marchand = str(form.get("produit_id") or ""), str(form.get("marchand") or "Amazon")
    retour = f"/admin/liens?cle={quote(cle)}#p-{quote(produit_id)}"
    if produit_id not in {p.id for p in load_catalog()}:
        raise HTTPException(status_code=404)
    if form.get("action") == "retirer":
        liens_admin.retirer(produit_id, marchand)
        return RedirectResponse(retour.replace("#", "&message=Lien+retir%C3%A9#"), status_code=303)
    pays = tuple(p for p in form.getlist("pays") if p in PAYS_LIVRAISON and p != "AUTRE")
    try:
        liens_admin.ajuster(produit_id, marchand, str(form.get("url") or ""), pays)
    except liens_admin.LienInvalide as e:
        return RedirectResponse(retour.replace("#", f"&erreur={quote(str(e))}#"), status_code=303)
    return RedirectResponse(retour.replace("#", "&message=Lien+enregistr%C3%A9#"), status_code=303)


@app.get("/admin/liens.csv", include_in_schema=False)
def admin_liens_csv(cle: str = ""):
    _verifier_cle(cle)
    return Response(liens_admin.export_csv(liens_admin.catalogue_complet(load_catalog())),
                    media_type="text/csv; charset=utf-8",
                    headers={"Content-Disposition": 'attachment; filename="liens.csv"'})


@app.get("/admin/partenaires", response_class=HTMLResponse, include_in_schema=False)
def admin_partenaires(request: Request, cle: str = ""):
    _verifier_cle(cle)
    return templates.TemplateResponse(request, "admin_partenaires.html", {
        "demandes": partenaires.stockage.lister(), "cle": cle,
        "persistant": partenaires.stockage.persistant})


@app.get("/mentions-legales", response_class=HTMLResponse)
def mentions_legales(request: Request):
    return templates.TemplateResponse(request, "mentions_legales.html")


@app.get("/confidentialite", response_class=HTMLResponse)
def confidentialite(request: Request):
    return templates.TemplateResponse(request, "confidentialite.html")


@app.get("/conditions", response_class=HTMLResponse)
def conditions(request: Request):
    return templates.TemplateResponse(request, "conditions.html")


@app.get("/suivi", response_class=HTMLResponse)
def suivi(request: Request):
    _compter(request, "suivi_vu")
    return templates.TemplateResponse(request, "suivi.html")


@app.post("/diagnostic", response_class=HTMLResponse)
async def diagnostic_submit(request: Request):
    form = await request.form()
    raw: dict = {q.id: form.getlist(q.id) if q.multiple else form.get(q.id) for q in QUESTIONS}
    raw["prenom"] = form.get("prenom")
    raw["intensites"] = {
        pid: form.get(f"gene_{pid}") for pid in form.getlist("preoccupations")
    }
    photo_json = form.get("analyse_photo") or ""
    precedent_json = form.get("precedent") or ""
    try:
        answers = validate(raw)
    except InvalidAnswers as e:
        _compter(request, "erreur_formulaire")
        ctx = _form_context(raw, e.errors)
        ctx["photo_json"] = photo_json
        return templates.TemplateResponse(request, "diagnostic.html", ctx, status_code=422)
    diagnostic = run_diagnostic(answers, photo=_parse_photo(photo_json),
                                precedent=_parse_precedent(precedent_json))
    if not ROBOTS.search(request.headers.get("user-agent", "")):
        statistiques.enregistrer_diagnostic(answers, diagnostic)
    profil = None
    if answers.pour in inscriptions.PARCOURS_PROFIL:  # proposé à l'inscription, jamais de santé
        profil = {"type": answers.type_cheveux, "genes": ",".join(answers.preoccupations),
                  "objectif": answers.objectif, "budget": answers.budget, "parcours": answers.pour}
    return templates.TemplateResponse(request, "resultat.html", {"d": diagnostic, "profil": profil})


# --- API JSON (pour le formulaire, une future application mobile ou des partenaires) ---


def _client_ip(request: Request) -> str:
    # Derrière l'hébergeur, la vraie adresse est la première de X-Forwarded-For.
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "inconnue"


@app.post("/api/analyse-photo")
async def api_analyse_photo(
    request: Request,
    photo: UploadFile = File(...),
    consentement: str = Form(""),
):
    if not photo_ai.is_enabled():
        raise HTTPException(status_code=503, detail="L'analyse photo n'est pas disponible.")
    if consentement != "oui":
        raise HTTPException(status_code=400, detail="Merci d'accepter l'analyse de votre photo.")
    try:
        data = await photo.read(photo_ai.MAX_UPLOAD_BYTES + 1)
        image_b64 = photo_ai.prepare_image(data)
        photo_ai.limiter.check(_client_ip(request))
        # L'appel à l'IA est bloquant : on le lance dans un fil séparé.
        result = await run_in_threadpool(photo_ai.analyse, image_b64)
        stats.compter("analyse_photo", "exploitable" if result.exploitable else "inexploitable")
    except photo_ai.PhotoError as e:
        return JSONResponse(status_code=422, content={"detail": str(e)})
    return result.model_dump()


@app.get("/api/questions")
def api_questions():
    return {
        "etapes": [{"id": s.id, "titre": s.titre, "intro": s.intro} for s in STEPS],
        "intensites": INTENSITES,
        "familles": [{"id": f.id, "titre": f.titre, "label": f.label, "image": visuel(f.visuel)}
                     for f in FAMILLES.values()],
        "questions": [
            {
                "id": q.id,
                "etape": q.step,
                "label": q.label,
                "help": q.help,
                "multiple": q.multiple,
                "required": q.required,
                "max_choices": q.max_choices,
                "options": [
                    {"value": o.value, "label": o.label, "hint": o.hint,
                     "image": visuel(o.visuel) if o.visuel else None,
                     "famille": o.groupe or None, "publics": list(o.publics) or None}
                    for o in q.options
                ],
                "publics": list(q.publics),
                "label_enfant": q.label_enfant or None,
            }
            for q in QUESTIONS
        ],
    }


@app.post("/api/analyse-texte")
async def api_analyse_texte(request: Request, payload: dict):
    """Pré-remplit le diagnostic à partir d'une description libre (jamais enregistrée)."""
    texte = payload.get("texte")
    if not isinstance(texte, str):
        raise HTTPException(status_code=422, detail="Écrivez quelques mots sur vos cheveux.")
    ia = payload.get("ia") is True
    try:
        resultat = await run_in_threadpool(texte_libre.analyser, texte, ia, _client_ip(request))
        stats.compter("analyse_texte", resultat["source"])
        return resultat
    except texte_libre.TexteErreur as e:
        raise HTTPException(status_code=422, detail=str(e))


@app.post("/api/trouver-type")
def api_trouver_type(payload: dict):
    """Mini-questionnaire pour aider à trouver son type (et un éventuel second type)."""
    try:
        resultat = trouver.trouver_type(
            str(payload.get("forme") or ""), str(payload.get("taille") or ""),
            str(payload.get("retractation") or ""), str(payload.get("textures") or "une"))
        stats.compter("aide_type", "deux_types" if resultat["secondaire"] else "un_type")
        return resultat
    except trouver.ReponseInvalide as e:
        raise HTTPException(status_code=422, detail=str(e))


@app.post("/api/evenement", status_code=204, include_in_schema=False)
async def api_evenement(request: Request):
    """Petits événements envoyés par le navigateur (étape vue, onglet ouvert…), anonymes."""
    try:
        data = await request.json()
    except ValueError:
        return Response(status_code=204)
    nom = data.get("nom") if isinstance(data, dict) else None
    valeur = data.get("valeur", "") if isinstance(data, dict) else ""
    if nom in statistiques.EVENEMENTS_NAVIGATEUR and isinstance(valeur, str):
        _compter(request, nom, valeur)
    return Response(status_code=204)


@app.post("/api/diagnostic")
def api_diagnostic(payload: dict):
    try:
        answers = validate(payload)
    except InvalidAnswers as e:
        raise HTTPException(status_code=422, detail=e.errors)
    photo = None
    if payload.get("photo"):
        try:
            photo = photo_ai.AnalysePhoto.model_validate(payload["photo"])
        except ValidationError as e:
            raise HTTPException(status_code=422, detail={"photo": str(e)})
    precedent = None
    if payload.get("precedent"):
        try:
            precedent = ResumeSuivi.model_validate(payload["precedent"])
        except ValidationError as e:
            raise HTTPException(status_code=422, detail={"precedent": str(e)})
    return run_diagnostic(answers, photo=photo, precedent=precedent).to_dict()
