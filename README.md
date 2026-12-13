# Classement des étudiants à partir d'un CSV de notes

Programme Python qui lit un fichier CSV de notes, calcule la moyenne de chaque
étudiant et affiche un classement.

## Contenu du dépôt

| Fichier | Rôle |
|---|---|
| `classement_v1.py` | Version 1 : une seule fonction de 60 lignes |
| `classement.py` | Version 2 : même programme découpé en fonctions de moins de 15 lignes, avec contrôles de sécurité |
| `test_classement.py` | Tests automatiques (pytest) |
| `notes.csv` | Fichier d'exemple |
| `requirements-dev.txt` | Dépendance pour les tests (`pytest`) |

## Format du CSV

```csv
etudiant,matiere,note
Aminata,Maths,16
Aminata,Python,18
```

- Colonnes `etudiant` et `note` obligatoires, `matiere` facultative.
- Séparateur `,` ou `;` (détecté automatiquement), virgule décimale acceptée.
- Notes valides : de 0 à 20. Une ligne invalide est signalée puis ignorée.
- Les ex aequo partagent le même rang (moyennes comparées à 2 décimales).

## Utilisation

```bash
python classement.py notes.csv
python classement.py export_excel.csv -d ";"
```

Tests :

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

## Sécurité

- Le programme ne fait que **lire** un fichier : pas de réseau, pas de `eval`, pas de commande système.
- Fichier refusé s'il n'est pas un `.csv`, s'il s'agit d'un dossier ou s'il dépasse 1 Mo ; 10 000 lignes maximum.
- Les noms sont nettoyés (caractères de contrôle supprimés, 20 caractères maximum) : un fichier piégé ne peut pas manipuler l'affichage du terminal.
- `nan` et `inf` sont refusés ; les messages d'erreur ne recopient jamais le texte du fichier.
- Au plus 10 erreurs de lignes sont affichées ; le code de sortie est 1 en cas d'échec.
