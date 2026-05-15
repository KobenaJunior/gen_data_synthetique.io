from datetime import timedelta, datetime
import numpy as np
import polars as pl
import random

from data import *

'''data.py contains all extern data : nomsfamilles, prenoms, entreprises_defaut...'''

N = 1_000_000

start = datetime(2000, 1, 1)
end = datetime(2025, 1, 1)

def gen_data(taille=N):
    print('initialisation....\n')
    # --- main data ---
    delta_second = int((end - start).total_seconds())
    random_offsets = np.random.randint(0, delta_second, size=taille)
    dates = np.datetime64(start) + random_offsets.astype('timedelta64[s]')

    entite = random.choice(entreprises_defaut)
    nom_entreprise = entite.get("nom")
    secteur = dict_product.get(entite.get("secteur"), [])
    yn = ['yes', 'no'] #pour les series ou l'on a besoin que de deux options
    print(f"\n On travail avec le secteurs :{entite.get('secteur')}\n")
    ref=entite.get('secteur').lower() #le secteur choisie

    # on choisit les postes possibles en fonction de ça
    grades_secteur=[]
    if(('tech' in ref) or ('telec in ref')):grades_secteur= all_grades.get('technologie',[])
    elif('super' in ref or 'vente' in ref or 'comm' in ref): grades_secteur=all_grades.get('commerce',[])
    elif('transf' in ref or 'banq' in ref):grades_secteur=all_grades.get('finance',[])
    else: grades_secteur=all_grades.get(secteur.lower(),[])
    if not grades_secteur:grades_secteur=grades_base
    else: grades_secteur.extend(grades_base)
    poids_salaire={grade:random.uniform(1.2,4.0) for grade in grades_secteur}
    

    # Clean enterprise name for mail (ex: "CIE SA" -> "cie")
    domaine = nom_entreprise.split()[0].lower()
    print('generation des employes...:\n')
    # --- Generation officer ---
    df_employes = pl.DataFrame({
        "id_employe": np.arange(taille),
        "nom": np.random.choice(nomsfamilles, size=taille),
        "prenom": np.random.choice(prenoms, size=taille),
        "poste": np.random.choice(grades_secteur, size=taille),
        # "salaire": np.random.randint(150000, 2000000, size=taille),
        "date_arrivee": dates,
        "entreprise": nom_entreprise,
        "sanctioné": np.random.choice(yn, size=taille),
        'statut matrimonial': np.random.choice(statut_matrimonial, size=taille),
        "statut": np.random.choice(statut_employes, size=taille),
        "horaire hebdomadaire": np.random.randint(20, 60, size=taille),
    }).with_columns([
        (pl.col("nom") + "." + pl.col('prenom') + f"@{domaine}.com").str.to_lowercase().alias("email_pro"),
        (pl.col("nom") + pl.col("id_employe").cast(pl.String) + "@gmail.com").str.to_lowercase().alias("mail"),
        (pl.col("poste").replace(poids_salaire).cast(pl.Float64) * np.random.randint(105000,300000,size=taille) * (1 + (2025 - pl.col('date_arrivee').dt.year())) * 0.5 ).alias('salaire')
    ])
    # .with_columsn([
    #     pl.when(pl.col('date_arrivee').dt.year()-datetime.now().year()>1)
    #         .then(pl.lit(pl.col('salaire')) * (pl.col("date_arrivee").dt.year()-datetime.now().year()/100)),
    #         .otherwise(pl.col('salaire')),
    #         .alias('salaire')
    # ])

    # --- Generation client ---
    random_counts = np.random.randint(1, 500, size=taille) 
    print("generation des clients...:\n")
    df_clients = pl.DataFrame({
        "id_client": np.arange(taille),
        "nom_base": np.random.choice(nomsfamilles, size=taille),
        "prenom_base": np.random.choice(prenoms, size=taille),
        "ville": np.random.choice(villes_ivoire, size=taille),
        "achat_moyen": np.random.randint(0, 500, size=taille),
        "résilié": np.random.choice([None, 'yes', 'no'], size=taille),
        "date_arrivee": dates,
        "autre fournisseur": np.random.choice(entite.get("concurent", ["Aucun"]), size=taille),
    }).with_columns([
        (pl.col("nom_base") + " " + pl.col("prenom_base")).alias('nom_client'),
        pl.when(pl.col('résilié') == 'yes')
          .then(pl.lit(random_counts)) 
          .otherwise(0)
          .alias("nbre resiliation")
    ]).with_columns([

        pl.when(pl.col('ville').is_in(city))
          .then(pl.col('achat_moyen')*6.5)
          .otherwise(pl.col('achat_moyen'))
          .alias('achat_moyen')
    ])

    # --- Generation product ---
    cat = np.random.choice(secteur, size=taille) if secteur else ["Divers"] * taille
    cat_prices={c:np.random.randint(12000,762000) for c in secteur}
    print('generation des produits...:\n')
    df_produits = pl.DataFrame({
        "id_produit": np.arange(taille),
        "catégorie": cat,
        # "prix_unitaire": np.random.randint(450, 1200000, size=taille),
        "date_creation": dates,
        "quantités": np.random.randint(1, 3000, size=taille)
    }).with_columns([
        ((pl.col('catégorie').replace(cat_prices)).cast(pl.Int64)+np.random.randint(0,5000,size=taille)).alias('prix_unitaire')
    ])

    # --- Generation sale ---
    prix_init = np.random.randint(1000, 1600000, size=taille)
    reduction = np.random.randint(0, 900, size=taille)
    print("generation des ventes...:\n")
    df_ventes = pl.DataFrame({
        # Ajout de size=taille ici pour éviter l'erreur de longueur
        "id_client": np.arange(taille), 
        "id_produit": np.arange(taille),
        "date_vente": dates,
        "prix_initial": prix_init,
        "prix_vente": prix_init - reduction
    }).with_columns([
        pl.when(df_employes.select(pl.col('sanctioné'))=='yes')
        .then(pl.col('prix_initial')*0.5)
        .otherwise(pl.col('prix_vente'))
        .alias('prix_vente')
    ])

    print('terminé')

    return df_employes, df_clients, df_produits, df_ventes

#