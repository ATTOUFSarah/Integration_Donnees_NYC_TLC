# NYC TLC — mai 2024 et 2025
Extraire dans un dossier séparé. Sous Windows ouvrir CMD dans le dossier qui contient run_all.py. Python 3.13.5 est la version utilisée. Prévoir de la place pour 1,16 Go de sources et les fichiers temporaires (15 Go libres conseillés). Ne pas exécuter deux traitements simultanément.

    py -3.13 -m venv .venv
    .venv\Scripts\activate
    python -m pip install -r requirements.txt

## Audit A et B seul
    python src/etape1_telecharger.py
    python src/etape2_auditer.py
    python src/etape2b_impact.py
    python src/etape2c_complements_B.py
    python src/complement_AB.py
    python src/matrice_B8.py

Contrôle facultatif du référentiel déjà inclus : python src/verifier_mta.py
La première étape utilise les fichiers locaux s’ils existent et les vérifie. Les URL et empreintes de référence se trouvent dans reference/sources.csv. Ne pas déposer les données brutes sur Git. Les résultats fournis sont sous reference pour éviter leur écrasement. Chaque exécution écrit dans resultats.

## Pipeline du groupe et E1
    python run_all.py --deux-fois

Le lanceur effectue séquentiellement les calculs y compris les contrôles B supplémentaires, les transformations, E4, E5 et G2. Il compare les sorties JSON et les empreintes des deux CSV de B8. Vérifier resultats/journal_execution.json avant de déclarer E1. Le pipeline régénère le dossier data/processed/fait_course. Le script E5 lit directement sql/questions_A4_E5.sql. Les chiffres de B sont mesurés avant les rejets, ceux de E après les rejets. Les motifs de B se recoupent. E3 applique un motif prioritaire par ligne.

## Étapes distinctes du groupe
    python src/comparer_outils.py
    python src/etape6_ia.py

Annoter manuellement resultats/cas_a_annoter.csv et enregistrer cas_annotes.csv avec annotateur_1 (300 cas) et annotateur_2 (au moins 50), 1 pour une anomalie et 0 sinon. Puis relancer etape6_ia.py et exécuter python src/valeurs_rapport.py. Ces étapes, le bonus E6 et la soutenance restent à valider par le groupe.

## Lecture des mesures
- audit.json donne les quatre schémas, NULL, motifs et doublons. Pour HVFHV, total_negatif dans l'audit initial reprend le tarif de base, sans total déclaré.
- complements_B.json contient les paires, vitesses et écarts trip_time. Les sommes opposées suggèrent des contre-écritures sans prouver des annulations.
- impact_b8.json est un contrôle global complémentaire. Il ne reproduit pas les six groupes A4.
- sensibilite.csv contient les écarts sur les groupes A4. Q2 false = semaine. Q6 true = zone MTA. Un blanc au top 10 indique une entrée ou une sortie. incomplet désigne passenger_count absent pour Yellow ou originating_base_num ou on_scene_datetime absent pour HVFHV. desaccord compare code 0 et absence de passenger_count. distance0 est limitée aux tarifs de base positifs.
- matrice_B8.csv explicite EXCLU quand le filtre est déjà appliqué. Ne pas interpréter les zéros de sensibilite.csv dans ces cas. HORS TOP signifie que la zone 237 ne figure pas dans les deux classements. Le zéro de division est exclu dès l'origine.
- Le rapport et les sections Word sont inclus. Les références, dates et versions des outils d'IA utilisées par chaque membre sont à déclarer en F7. Le groupe doit vérifier et comprendre les scripts avant le rendu.

## Portée de la vérification
Les mesures de référence du 26/12/2026 ont été calculées avec Python 3.13.5 et les dépendances indiquées. Les étapes ont été exécutées par lots séparés après une interruption mémoire lors d’un premier essai en parallèle. Le réglage final de 3 Go DuckDB et trois fils de calcul est prévu pour une exécution séquentielle. Les résultats ne constituent pas un journal E1 de deux passages complets. Les CSV Q1 à Q6 sont des exports des objets correspondants de analyses.json.
