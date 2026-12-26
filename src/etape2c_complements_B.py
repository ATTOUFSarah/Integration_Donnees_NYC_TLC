"""B3, B4, B6 et B8. Comparaisons sur toutes les lignes avant rejet."""
from commun import connexion, MOIS, fichier, ecrire
from etape2_auditer import NOMS
c=connexion()
c.execute("set threads=3")
R={}
for cat,n in NOMS.items():
 for m in MOIS:
    yellow=cat=='yellow'
    trip="NULL::BIGINT" if yellow else "trip_time"
    t=n['total']
    c.execute(f"""create or replace temp view v as select {n['oper']} op,
    {n['dep']} dep,{n['arr']} arr,PULocationID z,DOLocationID a,
    {n['dist']} d,{t} montant,{trip} declare,
    date_diff('second',dep,arr) s from read_parquet('{fichier(cat,m)}')""")
    def one(sql):
        r=c.execute(sql)
        return dict(zip([x[0] for x in r.description],r.fetchone()))
    b=one("""select count(*) groupes, countif(nb=2) paires,
    countif(nb=2 and lo<0 and hi>0 and round(lo+hi,2)=0) opposes_centime
    from (select op,dep,arr,z,a,d,count(*) nb,min(montant) lo,max(montant) hi
    from v group by all having count(*)>1)""")
    b.update(one("""select countif(s>0 and d*3600/s>70) mph70,
    countif(s>0 and d*3600/s>80) mph80,countif(s>0 and d*3600/s>90) mph90,
    countif(d=0) miles_zero,countif(d>200) plus_200,
    countif(declare is not null) trip_time_renseigne,
    countif(declare<>s) ecart_trip_time,countif(abs(declare-s)>60) ecart_sup_60s
    from v"""))
    b['bronx']=one("""select median(s) brut_s, median(s) filter(where s<>0) sans_zero_s,
    median(s) filter(where s>0 and d*3600/s<=80) filtre_s
    from v join zones on z=LocationID where Borough='Bronx'""")
    R[cat+m]=b
    print(cat,m,b,flush=True)
ecrire('complements_B.json',R)
