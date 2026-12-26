"""Etape 2 : mesurer les erreurs des fichiers complets, sans rien corriger (B1 a B6)."""
from commun import MOIS, S, colonnes, connexion, ecrire, fichier

NOMS = {
    "yellow": dict(dep="tpep_pickup_datetime", arr="tpep_dropoff_datetime",
                   dist="trip_distance", tarif="fare_amount", total="total_amount",
                   oper="VendorID"),
    "fhvhv": dict(dep="pickup_datetime", arr="dropoff_datetime", dist="trip_miles",
                  tarif="base_passenger_fare", total="base_passenger_fare",
                  oper="hvfhs_license_num"),
}

def auditer(con, cat, mois):
    n, src = NOMS[cat], f"read_parquet('{fichier(cat, mois)}')"
    cols = colonnes(con, fichier(cat, mois))
    debut = f"TIMESTAMP '{mois}-01'"
    # B2 : pourcentage de valeurs manquantes, colonne par colonne
    vides = ", ".join(f"round(100.0*(count(*)-count({c}))/count(*),3) AS {c}" for c in cols)
    manquants = con.execute(f"SELECT {vides} FROM {src}").fetchdf().iloc[0].to_dict()
    # B4 et B5 : tous les motifs en une seule lecture du fichier
    mesures = con.execute(f"""
        WITH t AS (SELECT *, date_diff('second', {n['dep']}, {n['arr']}) AS duree_s FROM {src})
        SELECT count(*) AS courses,
          count(*) FILTER (WHERE duree_s < 0) AS duree_negative,
          count(*) FILTER (WHERE duree_s = 0) AS duree_nulle,
          count(*) FILTER (WHERE {n['dist']} = 0 AND {n['tarif']} > 0) AS distance_nulle_payee,
          count(*) FILTER (WHERE {n['tarif']} < 0) AS tarif_negatif,
          count(*) FILTER (WHERE {n['total']} < 0) AS total_negatif,
          count(*) FILTER (WHERE duree_s > 0 AND
              {n['dist']} * 3600.0 / duree_s > {S['vitesse_max_mph']}) AS vitesse_irrealiste,
          count(*) FILTER (WHERE {n['dep']} < {debut}
              OR {n['dep']} >= {debut} + INTERVAL 1 MONTH) AS hors_periode,
          count(*) FILTER (WHERE PULocationID = 264 OR DOLocationID = 264) AS zone_264,
          count(*) FILTER (WHERE PULocationID = 265 OR DOLocationID = 265) AS zone_265,
          count(*) FILTER (WHERE p.LocationID IS NULL OR d.LocationID IS NULL) AS zone_absente
        FROM t LEFT JOIN zones p ON PULocationID = p.LocationID
               LEFT JOIN zones d ON DOLocationID = d.LocationID""").fetchdf().iloc[0].to_dict()
    # B3 : doublon strict (avec montant) puis large (sans montant)
    cle = f"{n['oper']},{n['dep']},{n['arr']},PULocationID,DOLocationID,{n['dist']}"
    for nom, champs in (("doublons_stricts", f"{cle},{n['total']}"), ("doublons_larges", cle)):
        mesures[nom] = con.execute(f"""SELECT coalesce(sum(n - 1), 0) FROM (
            SELECT count(*) AS n FROM {src} GROUP BY {champs} HAVING count(*) > 1)""").fetchone()[0]
    # Une anomalie concentree chez un seul fournisseur est un indice essentiel
    par_operateur = con.execute(f"""SELECT {n['oper']} AS operateur, count(*) AS courses,
        count(*) FILTER (WHERE {n['dep']} = {n['arr']}) AS duree_nulle
        FROM {src} GROUP BY ALL ORDER BY 1""").fetchdf().to_dict("records")
    exact = {l[0]: l[1] for l in con.execute(f"DESCRIBE SELECT * FROM {src}").fetchall()}
    return dict(schema=cols, schema_exact=exact, manquants_pct=manquants,
                mesures={k: int(v) for k, v in mesures.items()}, par_operateur=par_operateur)

def main():
    con = connexion()
    audit = {f"{c}_{m}": auditer(con, c, m) for c in NOMS for m in MOIS}
    for c in NOMS:
        a, b = (audit[f"{c}_{m}"]["schema"] for m in MOIS)
        audit[f"{c}_differences"] = dict(apparues=sorted(b.keys() - a.keys()),
                                         disparues=sorted(a.keys() - b.keys()),
                                         types={k: [a[k], b[k]] for k in a if k in b and a[k] != b[k]})
    ecrire("audit.json", audit)
    for k, v in audit.items():
        print(k, v.get("mesures", v))

if __name__ == "__main__":
    main()
