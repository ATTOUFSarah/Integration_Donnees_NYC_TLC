-- Requetes A4 et E5 executees par etape5_analyser.py
-- fait = data/processed/fait_course, dim_zone = data/processed/dim_zone.parquet

-- Q1_volumes
SELECT categorie, annee, count(*) AS courses,
    count(*) FILTER (WHERE mode_paiement IS DISTINCT FROM 0) AS hors_code_0
    FROM fait GROUP BY ALL ORDER BY ALL;

-- Q2_heures
SELECT categorie, annee, dayofweek(depart_a) IN (0, 6) AS week_end, hour(depart_a) AS heure,
    count(*) AS courses FROM fait GROUP BY ALL ORDER BY ALL;

-- Q3_top_zones
SELECT categorie, annee, zone_depart, Zone, count(*) AS departs
    FROM fait JOIN dim_zone ON zone_depart = LocationID WHERE zone_depart BETWEEN 1 AND 263 GROUP BY categorie, annee, zone_depart, Zone
    QUALIFY row_number() OVER (PARTITION BY categorie, annee ORDER BY count(*) DESC, zone_depart) <= 10
    ORDER BY categorie, annee, departs DESC, zone_depart;

-- Q4_duree
SELECT Borough, categorie, annee, round(median(duree_min), 1) AS duree_mediane_min,
    count(*) AS courses FROM fait JOIN dim_zone ON zone_depart = LocationID
    WHERE zone_depart BETWEEN 1 AND 263 AND duree_fiable GROUP BY ALL ORDER BY ALL;

-- Q5_prix_mile
SELECT categorie, annee,
    round(median(montant_hors_pourboire / distance_miles), 2) AS dollars_par_mile
    FROM fait WHERE distance_fiable AND tarif_base > 0 GROUP BY ALL ORDER BY ALL;

-- Q6_peage
SELECT categorie, vers_zone_peage,
    count(*) FILTER (WHERE annee = 2024) AS courses_2024,
    count(*) FILTER (WHERE annee = 2025) AS courses_2025,
    round(100.0 * courses_2025 / nullif(courses_2024, 0) - 100, 1) AS evolution_pct
    FROM fait WHERE zone_arrivee BETWEEN 1 AND 263 GROUP BY ALL ORDER BY ALL;
