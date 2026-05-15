# Generate enterprise fake data:

Au vu du manque de donnée public dans l'espace nuerique africain, Ce projet génère des jeux de données massifs (Employés, Clients, Produits, Ventes) 
au format Polars pour simuler un environnement d'entreprise.
Certaines données ont intentionellement été mal écrite ou formater pour forcer les utilisateurs à faire un minimum de pré-traitement

## Installtion 
```bash
pip install -r requirements.txt
```

### Prérequis
- Python 3.8+
- Le fichier `data.py` contenant les données à utiliser sources(
		`nomsfamilles` et `prenoms` pour generer des noms de personnes
		`villes_ivoire` pour selectioner en random des localité
		`entreprise defaut` pour simuler des informations d'une entreprise
		`dict_product` disctionnaire de secteur et de produits associé
		`grades`:poste possible
		)
- Vous pouvez vous même creer votre propre data.py avec vos données
#### Example
```python
from datetime import timedelta, datetime
from data import *
from generation import *

import numpy as np,polars as pl,random

# generation de 1_000_000 de données
dataframe_employes,dataframe_clients,dataframe_produits,dataframe_ventes=gen_data( 1_000_000 )
```
