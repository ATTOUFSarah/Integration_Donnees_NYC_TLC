"""Lanceur reproductible de la contribution A/B (Windows, Linux et macOS)."""
import argparse
import csv
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys

RACINE = Path(__file__).resolve().parent
AUDIT = (
    "etape1_telecharger", "etape2_auditer", "etape2b_impact",
    "etape2c_complements_B", "complement_AB", "matrice_B8",
)
PAIRES = ("etape3_transformer", "verif_paires")
MTA = "verifier_mta"
# Le contrôle réseau conserve la validation TLS. Truststore est utilisé si installé.
RESEAU = {"etape1_telecharger", MTA}


def mta_deja_verifie():
    """N'autorise la réutilisation que si le contrôle correspond au CSV local."""
    resultats = Path(os.environ.get("TLC_RESULTATS", RACINE / "resultats"))
    if not resultats.is_absolute():
        resultats = RACINE / resultats
    with (resultats / "controle_MTA.json").open(encoding="utf-8") as f:
        controle = json.load(f)
    with (RACINE / "docs" / "zones_peage.csv").open(encoding="utf-8") as f:
        local = {int(r["LocationID"]) for r in csv.DictReader(f)}
    officiel = set(controle["officiel"])
    if len(local) != 38 or officiel != local or controle.get("ecart") != []:
        raise ValueError("Le contrôle MTA existant ne correspond pas aux 38 zones locales.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--paires-seules", action="store_true",
                        help="Reconstruit le fait course et vérifie les paires opposées.")
    parser.add_argument("--reutiliser-mta", action="store_true",
                        help="Réutilise un contrôle MTA valide plutôt que le réseau.")
    parser.add_argument("--plan", action="store_true",
                        help="Affiche les scripts prévus sans lancer les traitements.")
    args = parser.parse_args()
    if args.paires_seules and args.reutiliser_mta:
        parser.error("--reutiliser-mta ne concerne pas --paires-seules.")
    etapes = PAIRES if args.paires_seules else AUDIT + (() if args.reutiliser_mta else (MTA,)) + PAIRES
    scripts = [(nom, RACINE / "src" / f"{nom}.py") for nom in etapes]
    if args.plan:
        for _, script in scripts:
            print(f"src/{script.name}" + ("" if script.is_file() else " [manquant]"))
        if args.reutiliser_mta:
            print("Contrôle MTA : réutilisation du résultat local, après vérification.")
        return
    manquants = [s.name for _, s in scripts if not s.is_file()]
    if manquants:
        parser.exit(1, "Scripts manquants : " + ", ".join(manquants) + "\n")
    if args.reutiliser_mta:
        try:
            mta_deja_verifie()
        except (OSError, ValueError, KeyError, TypeError) as e:
            parser.exit(1, f"Réutilisation MTA impossible : {e}\nRelancer sans --reutiliser-mta.\n")
    for nom, script in scripts:
        print(f"\n===== src/{script.name} =====", flush=True)
        if nom in RESEAU and importlib.util.find_spec("truststore") is not None:
            code = "import sys, runpy, truststore; truststore.inject_into_ssl(); sys.path.insert(0, sys.argv[1]); runpy.run_path(sys.argv[2], run_name='__main__')"
            cmd = [sys.executable, "-c", code, str(script.parent), str(script)]
        else:
            cmd = [sys.executable, str(script)]
        rc = subprocess.run(cmd, cwd=RACINE).returncode
        if rc:
            parser.exit(rc if rc > 0 else 1, f"Arrêt : {script.name} a échoué.\n")
    print("\nContribution A/B terminée. Consulter docs/sources.csv et resultats/.")


if __name__ == "__main__":
    main()
