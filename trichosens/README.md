# Bissil

> **Comprendre ses cheveux. Trouver les bons soins. Révéler leur potentiel.**

Bissil est une plateforme dédiée à la santé et à la beauté des cheveux. Elle aide
chacun à comprendre ses cheveux et à choisir des soins adaptés, quelle que soit la
texture : lisse, ondulée, bouclée, frisée ou crépue.

**Ambition :** devenir une plateforme internationale de référence du conseil capillaire
personnalisé, qui réunit diagnostic, accompagnement, e-commerce et, à terme, un
écosystème de marques et de professionnels.

## Le parcours du diagnostic

Trois parties (Vous, Vos cheveux, Vos habitudes) et des écrans courts : accueil (prénom et
âge), description libre (facultative), gênes, photo, type, texture, période de vie et santé,
habitudes, objectif. Une barre par partie et le temps restant estimé remplacent le
« étape 4 sur 9 » qui fait paraître le questionnaire long. Les boutons Retour et Suivant
restent à portée de pouce en bas de l'écran ; après une réponse, la page descend vers la
question suivante ; le prénom personnalise le titre de l'étape suivante.

## Trois parcours : adulte, enfant, ado

Le diagnostic commence par « Pour qui ? » (ou s'ouvre avec `/diagnostic?pour=enfant` ou
`?pour=ado`). Un seul moteur, mais des questions, des réponses et des soins adaptés à l'âge :

- **Enfant (0-11 ans)**, rempli par le parent : intitulés « votre enfant », gênes propres
  (poux, croûtes de lait), coiffures et piscine ; ni chaleur, ni traitement chimique, ni
  photo, ni complément. Routine courte (démêlage sans pleurs, coiffer sans tirer), produits
  marqués `enfant` ou `tous` dans la colonne `public` du catalogue, alerte « pédiatre » si
  chute. Moins de 3 ans : shampoing doux (et croûtes de lait) seulement.
- **Ado (12-17 ans)** : puberté et cuir chevelu gras, outils chauffants, premières
  colorations, stress, règles ; pas de cure de compléments ; orientation vers le pédiatre ou
  le médecin traitant.
- Le suivi ne compare un diagnostic qu'avec le précédent du même parcours, et le prénom
  repris dépend du parcours choisi.

## Ce que fait la version actuelle (v0.5)

1. **Ce qui vous gêne d'abord** : le diagnostic commence par les points de douleur
   (sécheresse, casse, frisottis, chute, démêlage…) et leur intensité.
2. **Description libre (facultative)** : en tête du diagnostic, la personne raconte ses
   cheveux avec ses mots. Le diagnostic se pré-remplit automatiquement pendant la saisie (gênes et intensité, type, cuir
   chevelu, traitements, habitudes, période de vie, objectif), chaque réponse est marquée
   « D'après votre texte » et la personne vérifie étape par étape (`app/texte.py`). Sans clé
   d'API, l'analyse se fait par mots-clés (négations et intensité comprises) ; avec la clé et
   l'accord de la personne, l'IA prend le relais (limites : `TEXTE_MAX_PAR_HEURE`,
   `TEXTE_MAX_PAR_JOUR`). Le texte n'est jamais enregistré.
3. **Petits tests à faire chez soi** pour répondre juste : test du fil (épaisseur), de la
   queue de cheval (densité), du verre d'eau (porosité) et d'élasticité (manque d'eau ou de
   protéines). Un bouton coche la réponse correspondant au résultat observé.
4. **Indice de fiabilité** sur le résultat (élevée, bonne, à préciser) : il baisse quand un
   test n'est pas fait ou quand des réponses semblent se contredire, et dit quoi vérifier
   (`fiabilite` dans `app/engine.py`). Il est aussi transmis avec les avis des testeuses.
5. **Santé et cheveux** (facultatif, `app/sante.py`) : problèmes connus (manque de fer,
   de vitamine D ou autre carence, thyroïde, SOPK, pelade, autre maladie auto-immune,
   psoriasis ou eczéma du cuir chevelu, régime strict, fièvre ou opération récente,
   chimiothérapie) et signes remarqués (fatigue, règles abondantes, chute par plaques ou
   brutale, signes hormonaux ou thyroïdiens). Le résultat explique leur effet sur les
   cheveux, dit **qui consulter** (généraliste, dermatologue, gynécologue, endocrinologue)
   et quels examens évoquer. Ces réponses restent sur l'appareil et ne partent jamais avec
   les avis.
6. **Onglet « 💊 Compléments »** : cures adaptées (fortifiante, levure de bière, zinc, et
   fer ou vitamine D seulement sur avis médical), avec liens affiliés, et messages de
   prudence (grossesse, allaitement, traitement, chimiothérapie, biotine et thyroïde).
7. **Analyse photo par IA (facultative)** : l'IA (Claude, d'Anthropic) reconnaît le type
   de cheveux et les signes visibles, et pré-remplit les réponses. La photo n'est jamais
   enregistrée.
3. **Vos cheveux au fil du temps (facultatif)** : âge, période de vie (cycle, grossesse,
   post-partum, ménopause, stress, nouveau traitement) et réaction des cheveux aux saisons (plus
   secs en hiver, frisottis à l'humidité, plus gras l'été…). Besoins, poids des soins, produits
   et conseils s'adaptent à la saison en cours, et le résultat annonce ce qui changera à la
   saison suivante (`app/profil.py`). Aucun soin anti-chute n'est proposé pendant la grossesse.
4. **Les 12 types de cheveux (1A à 4C)**, chacun avec ses problèmes fréquents
   (`app/hair_types.py`).
   - **Deux types à la fois** : entre deux types, textures différentes selon les zones,
     cheveux métissés. Le second type compte pour un tiers environ dans les besoins, les
     soins et les produits.
   - **« Je ne suis pas sûre de mon type »** : un mini-questionnaire (forme, taille des
     boucles, rétractation, zones) propose le type le plus proche et, si besoin, un second
     type (`trouver_type` dans `app/specifiques.py`).
   - **Situations propres à chaque famille** (racines grasses des cheveux raides, ondulations
     qui disparaissent, rétractation, nœuds de fée, tempes clairsemées…), avec un conseil ciblé
     pour chacune.
   - **Démangeaisons et pellicules** : deux points de gêne à part entière (les pellicules
     peuvent aussi être repérées sur la photo). Des questions précisent ce que la
     personne observe (pellicules sèches ou grasses, rougeurs, réaction à un produit, sous les
     tresses, entre les lavages, plaques). Le shampoing et les soins choisis en tiennent
     compte, et des alertes renvoient vers un médecin quand c'est nécessaire.
5. **Résultat centré sur les problèmes** : causes propres au profil, actions, à éviter, délai.
5. **Programme de soins** : phase intensive (4 semaines), puis entretien, avec la date du
   prochain point.
6. **Saisons** : besoins, conseils et choix des produits adaptés à la saison en cours.
7. **Évolution des cheveux** : chaque diagnostic est gardé sur l'appareil de la personne.
   Le suivant est comparé au précédent (mieux, stable, en hausse, réglé, nouveau) et le
   programme s'adapte : entretien si ça progresse, ajustement ciblé sinon. La page
   **Mon suivi** montre l'historique, l'évolution des besoins et un journal de pousse
   (mèche témoin).
8. **Catalogue de produits réels** : 51 produits de marques disponibles en France.
9. **Préférences** : vegan, sans parfum, sans sulfates, sans silicones, et budget par
   produit (petit : 12 € environ, moyen : 25 € environ). Les produits qui respectent le
   plus de préférences passent en premier ; sinon, le résultat le signale. Le budget de
   départ de la routine est affiché, et les préférences sont reprises au diagnostic suivant.
10. **Alternatives naturelles** (onglet « 🌿 Naturel », `app/naturel.py`) :
    - **Recettes maison** choisies selon le profil (gel de lin, spray à l'aloe vera, masques,
      bain d'huile, rhassoul, vinaigre de cidre, romarin, eau de riz…). Chacune peut remplacer
      une étape de la routine, qui affiche « Version maison ». Les ingrédients à acheter
      (Aroma-Zone…) ont leur lien d'achat.
    - **Cures de compléments** (3 mois) si la personne signale chute, casse, pousse lente,
      pointes ou cheveux ternes, ou après une grossesse, en période de stress ou à la
      ménopause. Rien n'est proposé pendant la grossesse ni avant 18 ans, et un message de
      prudence accompagne chaque cure.
    - **Gestes naturels** du quotidien (alimentation, massage, sommeil).
11. **Rappels dans l'agenda** : la personne choisit ses jours de lavage et une heure, puis
    télécharge un fichier agenda (.ics) avec ses rappels : jours de lavage, shampoing
    clarifiant et mesure de la mèche témoin (une fois par mois), coupe des pointes (tous
    les 3 mois) et prochain diagnostic. Aucun compte ni serveur de notifications.

### Le catalogue

Le catalogue est le tableau `app/data/produits.csv` (séparateur « ; »), qui s'ouvre dans
Google Sheets ou Excel. **Les prix sont indicatifs et toutes les fiches sont à vérifier**
(colonne `a_verifier`) : formules et prix changent souvent.

| Colonne | Contenu |
|---|---|
| `public` | vide (adultes et ados), `enfant` ou `tous` (tout âge) |
| `categorie` | shampoing, apres_shampoing, masque, leave_in, coiffant, huile, protecteur_thermique, soin_cuir, shampoing_clarifiant, accessoire ; hors routine : ingredient (recettes maison), complement (cures) |
| `besoins` | hydratation, nutrition, proteines, reparation, cuir_chevelu, protection, definition, volume (+ `anti_chute`, réservé aux personnes qui ont de la chute) |
| `poids` | leger, moyen ou riche |
| `types` | types de cheveux, avec des plages : `3A-4C`, `1A\|2B`. Vide = tous |
| `cuir_chevelu` | normal, sec, gras, sensible, pellicules. Vide = tous |
| `saisons` | hiver, printemps, été, automne : le produit est favorisé à cette saison |
| `sans_parfum`, `sans_sulfates`, `sans_silicones`, `vegan` | oui, non, ou vide si inconnu |
| `prix_indicatif`, `contenance` | prix moyen constaté et format |
| `a_verifier`, `date_verification` | `non` + date une fois la fiche vérifiée (voir plus bas) |

Dans les colonnes à plusieurs valeurs, séparez les valeurs par `|`. Après modification,
lancez `pytest` : les tests signalent toute ligne mal remplie.

### Liens d'achat et affiliation

Les liens d'achat sont dans un second tableau, `app/data/liens.csv` : une ligne par
revendeur et par produit. Un produit peut avoir plusieurs revendeurs ; les 3 moins chers
s'affichent sous forme de boutons « Acheter chez… ».

| Colonne | Contenu |
|---|---|
| `produit_id` | l'`id` du produit dans `produits.csv` |
| `marchand` | nom affiché : Amazon, Sephora, Notino… |
| `url` | votre lien (affilié ou non), qui doit commencer par `https://` |
| `prix` | prix chez ce revendeur (facultatif) |
| `affilie` | `oui` si c'est un lien d'affiliation : la mention « Lien affilié » s'affiche |
| `actif` | `non` pour masquer le lien sans le supprimer |
| `awin_mid` | pour un revendeur Awin : son **ID annonceur** (voir ci-dessous) |

Dès qu'un lien affilié s'affiche, le résultat explique que Bissil peut toucher une
commission (obligation légale en France). Le choix des produits ne dépend jamais des
commissions.

**Amazon Partenaires (identifiant `trichosens-21`) :** chaque produit a un lien de recherche
Amazon avec cet identifiant, créé par `python scripts/liens_amazon.py` (le script n'ajoute un
lien qu'aux produits qui n'en ont pas). Pour vendre davantage, remplacez peu à peu ces liens par
le lien direct de la fiche, créé avec la barre SiteStripe d'Amazon. Ne renseignez jamais de prix
pour Amazon : son règlement l'interdit hors de son interface officielle. La phrase obligatoire
« En tant que Partenaire Amazon… » s'affiche automatiquement.

**Awin (identifiant éditeur `2944635`) :** pour un revendeur auquel vous êtes acceptée sur
Awin, collez dans `url` l'adresse normale de la page produit, et dans `awin_mid` l'ID annonceur
du revendeur (tableau de bord Awin, rubrique des annonceurs : le numéro à côté du nom). Le
site fabrique alors le lien affilié avec votre identifiant, et le marque comme affilié.

**Clics :** les boutons passent par `/acheter/...`, qui compte le clic puis redirige vers le
revendeur. Les statistiques sont sur `/admin/clics?cle=VOTRE_CLE`. La clé `ADMIN_CLE` est
générée par Render (service trichosens, puis **Environment**). Les compteurs repartent à
zéro à chaque redémarrage du site : pour les ventes et les commissions, fiez-vous aux
tableaux de bord des programmes d'affiliation.

### Garder le catalogue à jour

- **Date de vérification :** après avoir vérifié une fiche (composition, prix, labels, types de
  cheveux), mettez `a_verifier` à `non` et la date du jour dans `date_verification`
  (`2026-11-30` ou `30/11/2026`). Une fiche est à revoir si elle n'a jamais été vérifiée, si
  elle est marquée « à vérifier », si sa vérification date de plus de 6 mois, ou si elle n'a
  aucun lien d'achat. La liste est sur `/admin/catalogue?cle=VOTRE_CLE`.
- **Contrôle des liens chaque lundi :** GitHub lance `scripts/verifier_catalogue.py`. En cas de
  lien mort (page introuvable), le contrôle échoue et GitHub vous prévient par e-mail ; le
  rapport s'affiche dans l'onglet **Actions** du dépôt. Les liens de recherche Amazon ne sont
  pas contrôlés (une recherche existe toujours) et certains sites bloquent les robots : ils
  apparaissent comme « non vérifiables ». Lancement à la main : onglet **Actions**,
  « Contrôle du catalogue Bissil », **Run workflow**.

### Relier les avis des testeurs aux diagnostics

Le bouton « Donner mon avis » peut pré-remplir votre Google Form avec le résultat de la
personne (aucune donnée personnelle : ni âge, ni période de vie, ni photo).

1. Dans le formulaire, ajoutez une question à **réponse courte** « Référence du diagnostic »
   (et, si vous voulez, d'autres questions à réponse courte pour le type, les gênes, etc.).
2. Menu ⋮ > **Obtenir le lien prérempli**. Dans chaque champ, tapez un mot-repère :
   `TS_RESUME` (résumé complet), `TS_TYPE`, `TS_PROBLEMES`, `TS_PRIORITES`, `TS_PRODUITS`,
   `TS_PHASE` ou `TS_ID`. Cliquez sur **Obtenir le lien**, puis **Copier le lien**.
3. Dans Render, service trichosens > **Environment**, donnez ce lien comme valeur à `AVIS_URL`.

## Retours des testeuses (v0.6)

- **Accès** : le site s'endort sur l'offre gratuite de Render. Le workflow
  `.github/workflows/trichosens-reveil.yml` le réveille toutes les 10 minutes de 5 h à 23 h (UTC) ; l'application
  installée affiche ses pages depuis le cache sans attendre. Pour supprimer toute attente : UptimeRobot (gratuit)
  ou l'offre Render Starter.
- **Achat** : `/admin/liens?cle=…` remplace une recherche Amazon par la fiche exacte (lien nettoyé, identifiant
  partenaire ajouté) ou ajoute un revendeur officiel. Export complet : `/admin/liens.csv`.
- **Simplicité** : diagnostic express (1 à 2 min) par défaut, bouton « Affiner », questions santé repliées et
  facultatives ; le résultat commence par « Vos 3 actions essentielles ». L'onglet Compléments n'apparaît que s'il sert.
- **Crédibilité** : plus de note sur 100, mais « Profil complet / bien renseigné / à compléter » avec la méthode.
- **Budget** : produits « Indispensables » et « Facultatifs », coût minimal pour commencer.
- **Relation client** : inscription facultative aux e-mails après le résultat, avec deux accords séparés (conseils,
  offres partenaires). Liste et export : `/admin/inscriptions`, désinscription : `/desinscription`.

## Orientation vers un professionnel

- Chaque résultat affiche « Quand consulter un professionnel ? » (signes d'alerte, version enfant à part).
- Le bloc « Parlez-en à un professionnel de santé » indique qui consulter et pourquoi : problèmes de santé cochés,
  chute ou démangeaisons très fortes, pellicules importantes, rougeurs, croûtes de lait étendues, et toute gêne
  qui reste forte plus de 3 mois après le diagnostic précédent (grâce à l'historique du navigateur).
- Contacts de professionnels : remplir `app/data/professionnels.csv` (`nom;specialite;ville;pays;site;telephone;
  teleconsultation;description;actif`, spécialité écrite comme dans `app/sante.py`, site en https). Ils
  s'affichent sous la spécialité. En attendant, lien vers l'annuaire santé de l'Assurance maladie.
- Compléments alimentaires : marqués « Facultatif », hors budget de la routine, signalés dans la Synthèse.

## Données : ce qui est gardé et à quoi cela sert

- **Statistiques anonymes** (tableau de bord admin) : en plus des totaux, des croisements qui ne permettent de
  retrouver personne : gênes par famille de cheveux, intensité des gênes, objectifs et budget par famille, coût
  pour commencer et coût de la routine complète (par tranches), produits indispensables les plus conseillés.
  Jamais de santé, de période de vie, de prénom ni d'âge exact.
- **Profil cheveux gardé** à l'inscription aux e-mails, seulement si la case « Garder mon profil cheveux » est
  cochée : type, famille, gênes, objectif, budget, parcours (adulte ou enfant ; pas proposé aux ados). Visible
  dans `/admin/inscriptions` (répartition des profils) et dans l'export CSV, pour des e-mails ciblés dans Brevo.
  Ce profil ne sert qu'à personnaliser les e-mails de Bissil : ne jamais le vendre ni le transmettre aux marques.
- **Nouvel usage des données** : il faut d'abord l'annoncer dans la politique de confidentialité et, s'il n'est
  pas couvert par les accords déjà donnés, demander un nouvel accord.

## Lancer le projet

Il faut Python 3.10 ou plus récent.

```bash
cd trichosens
python -m venv .venv
source .venv/bin/activate        # sous Windows : .venv\Scripts\activate
pip install -r requirements-dev.txt

uvicorn app.main:app --reload
```

Ouvrez ensuite http://127.0.0.1:8000 dans votre navigateur.
La documentation de l'API est sur http://127.0.0.1:8000/docs.

Lancer les tests :

```bash
pytest
```

## Mettre en ligne (Render, gratuit)

Le fichier `render.yaml` à la racine du dépôt décrit tout l'hébergement.

1. Créez un compte sur https://render.com en vous connectant avec GitHub.
2. Cliquez sur **New +**, puis **Blueprint**, et choisissez le dépôt `Clabandine/clabandine`.
3. Choisissez la branche à publier (`main` une fois le code fusionné), puis validez.
4. Après 2 à 3 minutes, le site est en ligne à une adresse du type
   `https://trichosens.onrender.com`.

Chaque nouvel envoi sur cette branche met le site à jour automatiquement.
Avec l'offre gratuite, le site se met en veille après 15 minutes sans visite :
la première page met alors une trentaine de secondes à s'afficher.

### Activer l'analyse photo

1. Créez une clé sur https://console.anthropic.com (rubrique **API Keys**) et ajoutez
   un moyen de paiement. Une analyse coûte quelques centimes.
2. Dans Render, ouvrez le service **trichosens**, puis **Environment**, et donnez sa
   valeur à `ANTHROPIC_API_KEY`.
3. `PHOTO_MAX_PAR_HEURE` (par personne) et `PHOTO_MAX_PAR_JOUR` (pour tout le site)
   limitent le nombre d'analyses, et donc la dépense.

En local : `export ANTHROPIC_API_KEY=...` avant `uvicorn`.

## Images

Les réponses illustrées utilisent des dessins vectoriels générés par
`scripts/generate_illustrations.py` (dans `app/static/img/illustrations/`).

**Pour les remplacer par des photos HD**, déposez un fichier JPG, PNG ou WebP carré
(1000 × 1000 pixels conseillés) dans `app/static/img/photos/`, avec le même nom que
l'illustration : `type-1a.webp` à `type-4c.webp`, `epaisseur-fin.jpg`,
`densite-forte.jpg`, `porosite-faible.jpg`… La photo remplace automatiquement
l'illustration.
Utilisez uniquement des photos dont vous avez les droits (vos propres photos avec
l'accord des personnes, ou des banques d'images libres comme Unsplash ou Pexels).

## Charte graphique

- **Charte appliquée : guide de marque Option C (v1.0).** Prune profond `#3B1F3B` (principale),
  rose intense `#8E3B63` (accent éditorial), cuivre rosé `#D5A08C` (signature), or champagne
  `#D4AF37` (ponctuel), ivoire `#FFF9F4` (fond), rose crème `#F8E8EC` (fond secondaire), sauge
  `#6B8F71` (accent naturel, assombri pour la lisibilité). Polices : Playfair Display (marque et
  grands titres), Montserrat (titres fonctionnels, navigation, boutons), Inter (textes).
- **Couleurs et polices :** toutes en tête de `app/static/style.css` (bloc `:root`).
- **Logos (kit de marque Bissil) :** dans `app/static/img/` : `logo.png` (horizontal prune, en-tête),
  `logo-blanc.png` (version claire avec le slogan « Ta routine capillaire sur mesure. », pied de page prune),
  `logo-slogan.png` (version prune avec le slogan, résultat imprimé), `favicon.png` et `favicon.ico` (onglet),
  `apple-touch-icon.png` (180 px), `icone-192/512.png` et `icone-maskable-192/512.png` (application installée).
- **Animations :** légères et désactivées automatiquement si le téléphone demande de réduire
  les animations (réglage d'accessibilité).

### Prénom et fiche à partager

- **Prénom (facultatif)** : demandé au début du diagnostic, il personnalise le résultat
  (« Clarisse, voici votre profil capillaire ») et la fiche. Il n'est pas enregistré sur le
  serveur, reste dans l'historique de l'appareil et n'est jamais transmis avec les avis.
- **Ma fiche PDF** : une fiche d'une page (type, priorités, routine et produits, prochain
  point), enregistrée en PDF grâce à l'impression du téléphone ou de l'ordinateur.
- **Partager** : envoie un résumé texte de la routine avec le lien du site (WhatsApp, SMS,
  e-mail…) ; sur ordinateur, le résumé est copié.

### Carrousel de l'accueil

Déposez des portraits (JPG, PNG ou WebP, idéalement carrés ou 4:5, 1000 px de large) dans
`app/static/img/carrousel/`. Ils défilent par ordre alphabétique. Un nom de fichier qui
commence par un type de cheveux (ex. `3b-portrait.jpg`) ajoute la légende « Type 3B · … ».
Tant que le dossier est vide, le carrousel montre les photos des types de cheveux. N'utilisez
que des photos dont vous avez les droits, avec l'accord des personnes photographiées.

## Tableau de bord admin

`/admin?cle=VOTRE_CLE_ADMIN` (la clé est la variable `ADMIN_CLE` de Render) : visites,
diagnostics commencés et terminés, étapes où les personnes s'arrêtent, parcours, types,
gênes, objectifs, fiabilité, tests maison, texte libre, onglets consultés, produits et
revendeurs cliqués, retours (diagnostic refait), avis, fiches PDF et partages, sur 7, 30 ou
90 jours. Export CSV : `/admin/export.csv?cle=...&jours=90`.

Seuls des **compteurs anonymes par jour** sont enregistrés (`app/stats.py`) : ni prénom, ni
adresse IP, ni texte saisi, ni réponse sur la santé ou la période de vie. Les robots et les
outils de surveillance ne sont pas comptés.

**Garder les chiffres durablement :** créez une base Postgres gratuite (Neon) et collez son
adresse de connexion dans la variable `DATABASE_URL` de Render. Sans elle, le tableau de bord
fonctionne mais repart à zéro à chaque redémarrage du site.

## Marques, boutique Bissil et pays

- **Page « Marques partenaires »** (`/marques`) : formes de partenariat, charte, formulaire de
  contact (anti-robots, 5 envois par heure au plus). Les demandes sont dans
  `/admin/partenaires?cle=...` (gardées dans la base de données si `DATABASE_URL` est définie).
- **Acheter chez Bissil** : ajoutez dans `liens.csv` une ligne avec le marchand
  `Bissil` (lien vers votre boutique Shopify, un lien de paiement Stripe…). Elle passe en
  premier, avec un bouton à vos couleurs et la mention « Vendu et expédié par Bissil ».
- **Coffrets** : un produit de catégorie `coffret` (types concernés, besoins, prix) et son lien
  Bissil ; le résultat propose « Votre routine en un coffret » aux profils concernés.
- **Liens par pays** : colonne `pays` de `liens.csv` (codes à 2 lettres séparés par `|`, vide =
  tous les pays). Le résultat montre les liens du pays de livraison, deviné d'après la langue
  du navigateur et modifiable ; sans lien pour ce pays, ceux de France avec « Livraison depuis
  la France ». Nouvelle boutique Amazon : `python scripts/liens_amazon.py --boutique ca --tag
  votre-id-20` (be, de, uk, ca, us).

## Application téléphone (PWA)

Bissil s'installe sur l'écran d'accueil depuis le navigateur, sans magasin
d'applications : icône, plein écran, ouverture rapide, suivi disponible hors connexion.

- `app/static/site.webmanifest` (servi à `/site.webmanifest`) : nom, couleurs, icônes
  (dont les icônes « maskable » pour Android), raccourcis Diagnostic et Mon suivi.
- `app/static/sw.js` (servi à `/sw.js`) : met en cache les pages principales et les fichiers ;
  sa version suit `RENDER_GIT_COMMIT`, donc chaque mise en ligne renouvelle le cache.
- `app/static/installer.js` : bouton « Installer l'application » (Android, ordinateur) et
  consignes pour iPhone (Safari > Partager > Sur l'écran d'accueil). Page `/application`.
- Le tableau de bord compte les installations et les ouvertures de l'application.

**Publier sur le Google Play Store (plus tard)** : sur https://www.pwabuilder.com, entrez
l'adresse du site, choisissez Android, téléchargez le paquet et publiez-le avec un compte
Google Play Console (25 $ une fois). Ajoutez ensuite dans Render `ANDROID_PACKAGE` (nom du
paquet) et `ANDROID_CERT_SHA256` (empreinte donnée par PWABuilder) : le site publie alors
`/.well-known/assetlinks.json`, qui relie l'application au site. L'App Store d'Apple demande
un compte développeur (99 $/an) et une application avec des fonctions propres ; à prévoir
plus tard.

## Organisation du code

```
trichosens/
├── app/
│   ├── main.py            # Application web (pages + API JSON)
│   ├── questionnaire.py   # Étapes, questions du diagnostic et validation des réponses
│   ├── hair_types.py      # Les 12 types de cheveux et leurs problèmes fréquents
│   ├── pain_points.py     # Points de douleur : causes, actions, à éviter, délais
│   ├── stats.py           # Statistiques anonymes (mémoire ou base Postgres)
│   ├── admin.py           # Chiffres du tableau de bord admin et export CSV
│   ├── texte.py           # Pré-remplissage à partir d'une description libre
│   ├── sante.py           # Santé et cheveux : carences, maladies, signes, orientation
│   ├── naturel.py         # Recettes maison, cures de compléments, gestes naturels
│   ├── specifiques.py     # Situations propres à chaque type, démangeaisons, aide pour trouver son type
│   ├── photo.py           # Analyse photo par l'IA (Claude)
│   ├── seasons.py         # Adaptation à la saison
│   ├── evolution.py       # Comparaison avec le diagnostic précédent
│   ├── reminders.py       # Rappels : fichier agenda (.ics)
│   ├── engine.py          # Moteur : besoins, programme, routine, produits, conseils
│   ├── catalog.py         # Lecture et vérification du catalogue
│   ├── data/produits.csv  # Catalogue de produits (tableau)
│   ├── data/liens.csv     # Liens d'achat par revendeur (affiliation)
│   ├── clicks.py          # Comptage des clics sur les liens d'achat
│   ├── templates/         # Pages HTML (accueil, questionnaire, résultat, suivi)
│   └── static/            # Mise en page, scripts (questionnaire, suivi), images
├── scripts/               # Illustrations, liens Amazon, contrôle du catalogue
└── tests/                 # Tests automatiques (pytest)
```

**Ajouter un produit :** ajoutez une ligne dans `app/data/produits.csv` (voir plus haut).

**Ajuster le diagnostic :** les points attribués à chaque réponse sont dans les tableaux
en haut de `app/engine.py` (`TEXTURE_POINTS`, `PREOCCUPATION_POINTS`, etc.).

## API

| Méthode | Adresse            | Rôle                                        |
|---------|--------------------|---------------------------------------------|
| GET     | `/api/questions`   | Étapes, questions et réponses possibles |
| POST    | `/api/analyse-photo` | Envoie une photo (`photo`, `consentement=oui`), renvoie l'analyse |
| POST    | `/api/analyse-texte` | Pré-remplissage à partir d'un texte (`texte`, `ia`) |
| POST    | `/api/trouver-type` | Aide pour trouver son type (`forme`, `taille`, `retractation`, `textures`) |
| POST    | `/api/diagnostic`  | Envoie les réponses (JSON), renvoie le diagnostic |
| GET     | `/rappels.ics`     | Fichier agenda des rappels (`jours`, `heure`, `rappels`, `prochain`…) |

Exemple :

```bash
curl -X POST http://127.0.0.1:8000/api/diagnostic -H "Content-Type: application/json" -d '{
  "type_cheveux": "3A", "epaisseur": "fin", "densite": "moyenne", "porosite": "forte",
  "cuir_chevelu": "normal", "preoccupations": ["secheresse", "frisottis"],
  "intensites": {"secheresse": "enormement", "frisottis": "un_peu"},
  "traitements": [], "chaleur": "parfois", "objectif": "definition"
}'
```

## Feuille de route

- **v0.1 – Mise en ligne** : publier le diagnostic et recueillir les avis des premiers
  testeurs.
- **v0.2 – Diagnostic affiné** : points de douleur, analyse photo par IA, questionnaire
  illustré. À ajuster ensuite avec les avis des testeurs.
- **v0.3 – Les 12 types de cheveux** (1A à 4C) et leurs problèmes fréquents.
- **v0.4 – Catalogue réel, programme, saisons et suivi** : produits réels, phases de soins,
  conseils de saison, historique et comparaison des diagnostics sur l'appareil.
- **Ensuite** : photos dans le suivi, puis comptes utilisateurs pour retrouver son suivi sur tous ses appareils.
- **v0.5 – E-commerce** : panier, paiement, partenariats avec les marques.
- **v0.6 – Professionnels** : annuaire de coiffeurs et trichologues, prise de rendez-vous.
- **Plus tard** : analyse photo des cheveux, application mobile, plusieurs langues.

## Avertissement

Bissil donne des conseils de soin et ne remplace pas l'avis d'un médecin ou d'un
dermatologue.
