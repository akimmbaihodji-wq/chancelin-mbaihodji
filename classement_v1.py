"""Version 1 : une seule fonction de 60 lignes (avant refactorisation)."""
import csv
import sys


def classement_notes(chemin):
    """Lit un CSV de notes, calcule la moyenne par etudiant
    et affiche un classement."""
    # 1) Lecture et validation du fichier
    notes = {}
    try:
        with open(chemin, newline="", encoding="utf-8-sig") as f:
            entete = f.readline()
            f.seek(0)
            lecteur = csv.DictReader(f, delimiter=max(",;", key=entete.count))
            if not {"etudiant", "note"}.issubset(lecteur.fieldnames or []):
                print("Erreur : colonnes etudiant et note obligatoires")
                return
            for numero, ligne in enumerate(lecteur, start=2):
                nom = (ligne["etudiant"] or "").strip()
                valeur = (ligne["note"] or "").strip()
                if not nom or not valeur:
                    print(f"Ligne {numero} ignoree : donnees vides")
                    continue
                try:
                    note = float(valeur.replace(",", "."))
                except ValueError:
                    print(f"Ligne {numero} ignoree : note invalide")
                    continue
                if note < 0 or note > 20:
                    print(f"Ligne {numero} ignoree : note hors 0-20")
                    continue
                if nom not in notes:
                    notes[nom] = []
                notes[nom].append(note)
    except FileNotFoundError:
        print("Erreur : fichier introuvable :", chemin)
        return
    if not notes:
        print("Aucune note valide.")
        return
    # 2) Calcul de la moyenne de chaque etudiant
    moyennes = []
    for nom, liste in notes.items():
        total = 0
        for n in liste:
            total += n
        moyennes.append((nom, total / len(liste)))
    # 3) Tri : meilleure moyenne d'abord, puis ordre alphabetique
    moyennes.sort(key=lambda x: (-round(x[1], 2), x[0]))
    # 4) Affichage du classement
    print()
    print("=" * 36)
    print(f"{'Rang':<6}{'Etudiant':<16}{'Moyenne':>8}")
    print("=" * 36)
    rang = 0
    precedente = None
    for position, (nom, moy) in enumerate(moyennes, start=1):
        if round(moy, 2) != precedente:
            rang = position
        precedente = round(moy, 2)
        print(f"{rang:<6}{nom:<16}{moy:>8.2f}")
    print("=" * 36)
    meilleur = moyennes[0]
    print(f"Major de la classe : {meilleur[0]} ({meilleur[1]:.2f})")


if __name__ == "__main__":
    classement_notes(sys.argv[1] if len(sys.argv) > 1 else "notes.csv")
