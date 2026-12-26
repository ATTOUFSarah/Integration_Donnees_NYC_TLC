"""Etape 2b : matrice probleme x question (B8). On retire un seul probleme a la fois des donnees brutes."""
from commun import MOIS, connexion, ecrire
import etape3_transformer as t3

PROBLEMES = {
    "code_paiement_0": "mode_paiement IS DISTINCT FROM 0",
    "total_negatif": "total_facture >= 0",
    "duree_nulle_ou_negative": "duree_s > 0",
    "distance_nulle": "distance_miles > 0",
    "zones_264_265": "zone_depart BETWEEN 1 AND 263 AND zone_arrivee BETWEEN 1 AND 263",
}
MESURES = """
    count(*) AS q1_courses,
    round(100.0 * avg(CAST(hour(depart_a) BETWEEN 16 AND 19 AS INT)), 3) AS q2_part_16h_19h_pct,
    round(100.0 * avg(CAST(zone_depart IN (132, 138) AS INT)), 3) AS q3_part_departs_aeroports_pct,
    round(median(duree_s) / 60, 3) AS q4_duree_mediane_min,
    round(median(CASE WHEN distance_miles > 0 THEN montant_hors_pourboire / distance_miles END), 3)
        AS q5_dollars_par_mile,
    round(100.0 * avg(CAST(zone_arrivee IN (SELECT LocationID FROM zones_peage) AS INT)), 3)
        AS q6_part_vers_peage_pct"""

def main():
    con = connexion()
    res = []
    for lire in (t3.lire_yellow, t3.lire_hvfhv):
        for m in MOIS:
            con.execute(f"""CREATE OR REPLACE TEMP VIEW b AS SELECT *,
                date_diff('second', depart_a, arrivee_a) AS duree_s FROM ({lire(con, m)})""")
            brut = con.execute(f"SELECT {MESURES} FROM b").fetchdf().iloc[0]
            for nom, garder in PROBLEMES.items():
                if nom == "code_paiement_0" and lire is t3.lire_hvfhv:
                    continue                      # HVFHV n'a pas de mode de paiement
                sans = con.execute(f"SELECT {MESURES} FROM b WHERE {garder}").fetchdf().iloc[0]
                res.append(dict(categorie=lire.__name__[5:], mois=m, probleme_retire=nom,
                    **{q: dict(brut=float(brut[q]), sans=float(sans[q]),
                               ecart_pct=round(100 * float(sans[q] - brut[q]) / float(brut[q]), 3)
                               if brut[q] else None) for q in brut.index}))
    ecrire("impact_b8.json", res)
    for r in res:
        print(r["categorie"], r["mois"], r["probleme_retire"],
              {k: v["ecart_pct"] for k, v in r.items() if isinstance(v, dict)})

if __name__ == "__main__":
    main()
