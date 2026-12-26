"""Lance tout le pipeline sur les vraies donnees TLC. --deux-fois : verifie la reproductibilite."""
import hashlib, argparse, json, subprocess, sys, time
from pathlib import Path

R = Path(__file__).resolve().parent
SORTIE = R / "resultats"
p = argparse.ArgumentParser()
p.add_argument("--deux-fois", action="store_true")
arg = p.parse_args()
ETAPES = ["etape1_telecharger", "etape2_auditer", "etape2b_impact", "etape2c_complements_B", "complement_AB", "matrice_B8", "etape3_transformer",
          "etape4_controler", "etape5_analyser", "etape7_vie_privee"]
FICHIERS = ["complements_B.json", "audit.json", "impact_b8.json", "bilan_regles.json", "qualite.json", "analyses.json",
            "vie_privee.json"]

def lancer():
    durees = {}
    for e in ETAPES:
        t = time.time()
        print(f"\n===== {e} =====", flush=True)
        if subprocess.run([sys.executable, str(R / "src" / f"{e}.py")]).returncode:
            sys.exit(f"Arret : {e} a echoue")
        durees[e] = round(time.time() - t, 1)
    sorties = {f: json.loads((SORTIE / f).read_text(encoding="utf-8")) for f in FICHIERS}
    for f in ("sensibilite.csv", "matrice_B8.csv"):
        sorties[f] = hashlib.sha256((SORTIE/f).read_bytes()).hexdigest()
    return durees, sorties

durees, premier = lancer()
journal = dict(durees_s=durees, total_s=round(sum(durees.values()), 1))
if arg.deux_fois:
    temps2, second = lancer()
    journal["secondes_deuxieme_execution"] = temps2
    journal["deux_executions_identiques"] = premier == second
(SORTIE / "journal_execution.json").write_text(json.dumps(journal, indent=2), encoding="utf-8")
print("\n", json.dumps(journal, indent=2))
if journal.get("deux_executions_identiques") is False:
    sys.exit("Les deux executions different")
