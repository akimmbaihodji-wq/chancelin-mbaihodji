"""Classement des etudiants a partir d'un fichier CSV de notes.

Utilisation :  python classement.py notes.csv
Colonnes obligatoires : etudiant, note   (matiere est facultative)

Le programme fait 4 choses, dans cet ordre :
  1. verifier le fichier       (securite)
  2. lire les notes            (en ignorant les lignes invalides)
  3. calculer les moyennes et les rangs
  4. afficher le classement
"""
import argparse
import csv
import os
import re
import sys

# ---------- Reglages (faciles a modifier) ----------
NOTE_MIN, NOTE_MAX = 0, 20
TAILLE_MAX_FICHIER = 1_000_000   # 1 Mo
NB_LIGNES_MAX = 10_000
LONGUEUR_NOM_MAX = 20
NB_ERREURS_AFFICHEES = 10
COLONNES = {"etudiant", "note"}


# ---------- 1. Verification du fichier ----------
def verifier_fichier(chemin):
    """Refuse tout ce qui n'est pas un petit fichier .csv existant."""
    if not os.path.isfile(chemin):
        raise FileNotFoundError(f"fichier introuvable : {chemin}")
    if not chemin.lower().endswith(".csv"):
        raise ValueError("le fichier doit avoir l'extension .csv")
    if os.path.getsize(chemin) > TAILLE_MAX_FICHIER:
        raise ValueError("fichier trop volumineux (1 Mo maximum)")


# ---------- 2. Lecture des donnees ----------
def nettoyer_nom(nom):
    """Retire les caracteres de controle, limite la longueur, met en forme."""
    nom = re.sub(r"[\x00-\x1f\x7f-\x9f]", "", nom)
    nom = " ".join(nom.split())[:LONGUEUR_NOM_MAX]
    return nom.title()


def lire_note(valeur):
    """Convertit un texte en note valide ou leve ValueError."""
    texte = (valeur or "").strip().replace(",", ".")
    if not texte:
        raise ValueError("note vide")
    try:
        note = float(texte)
    except ValueError:
        raise ValueError("note invalide") from None
    if not NOTE_MIN <= note <= NOTE_MAX:   # refuse aussi nan et inf
        raise ValueError(f"note hors {NOTE_MIN}-{NOTE_MAX}")
    return note


def lire_ligne(ligne):
    """Retourne (nom, note) pour une ligne du CSV."""
    nom = nettoyer_nom(ligne.get("etudiant") or "")
    if not nom:
        raise ValueError("nom vide")
    return nom, lire_note(ligne.get("note"))


def collecter_notes(lecteur):
    """Retourne ({nom: [notes]}, [messages d'erreur])."""
    notes, erreurs = {}, []
    for numero, ligne in enumerate(lecteur, start=2):
        if numero > NB_LIGNES_MAX + 1:
            raise ValueError(f"trop de lignes (maximum {NB_LIGNES_MAX})")
        try:
            nom, note = lire_ligne(ligne)
        except ValueError as erreur:
            erreurs.append(f"Ligne {numero} ignoree : {erreur}")
            continue
        notes.setdefault(nom, []).append(note)
    return notes, erreurs


def preparer_entetes(lecteur):
    """Normalise les noms de colonnes et verifie les colonnes requises."""
    noms = [c.strip().lower() for c in lecteur.fieldnames or []]
    manquantes = COLONNES - set(noms)
    if manquantes:
        raise ValueError(f"colonnes manquantes : {sorted(manquantes)}")
    lecteur.fieldnames = noms


def lire_csv(chemin, delimiteur=None):
    """Lit le fichier (Excel accepte) et retourne (notes, erreurs)."""
    verifier_fichier(chemin)
    with open(chemin, newline="", encoding="utf-8-sig") as f:
        entete = f.readline(1000)
        f.seek(0)
        delimiteur = delimiteur or max(",;\t", key=entete.count)
        lecteur = csv.DictReader(f, delimiter=delimiteur)
        preparer_entetes(lecteur)
        return collecter_notes(lecteur)


# ---------- 3. Calculs ----------
def calculer_moyennes(notes):
    """Retourne [(nom, moyenne)] : meilleure moyenne d'abord, puis A-Z."""
    moyennes = [(nom, sum(liste) / len(liste)) for nom, liste in notes.items()]
    return sorted(moyennes, key=lambda m: (-round(m[1], 2), m[0]))


def attribuer_rangs(moyennes):
    """Ajoute le rang ; les ex aequo (moyenne arrondie) partagent le rang."""
    resultat, rang, precedente = [], 0, None
    for position, (nom, moy) in enumerate(moyennes, start=1):
        if round(moy, 2) != precedente:
            rang = position
        precedente = round(moy, 2)
        resultat.append((rang, nom, moy))
    return resultat


def construire_classement(chemin, delimiteur=None):
    """Retourne (classement, erreurs). Leve OSError ou ValueError."""
    notes, erreurs = lire_csv(chemin, delimiteur)
    return attribuer_rangs(calculer_moyennes(notes)), erreurs


# ---------- 4. Affichage ----------
def afficher_erreurs(erreurs):
    """Affiche les premieres erreurs de lignes (pas toutes)."""
    for message in erreurs[:NB_ERREURS_AFFICHEES]:
        print(message)
    if len(erreurs) > NB_ERREURS_AFFICHEES:
        reste = len(erreurs) - NB_ERREURS_AFFICHEES
        print(f"... et {reste} autres lignes ignorees")


def afficher_classement(classement):
    """Affiche le tableau du classement."""
    ligne = "=" * 36
    print(f"\n{ligne}\n{'Rang':<6}{'Etudiant':<22}{'Moyenne':>8}\n{ligne}")
    for rang, nom, moy in classement:
        print(f"{rang:<6}{nom:<22}{moy:>8.2f}")
    print(ligne)
    print(f"Major de la classe : {classement[0][1]} ({classement[0][2]:.2f})")


def classement_notes(chemin, delimiteur=None):
    """Fonction principale. Retourne True si le classement a ete affiche."""
    try:
        classement, erreurs = construire_classement(chemin, delimiteur)
    except (OSError, ValueError, csv.Error) as erreur:
        print("Erreur :", erreur)
        return False
    afficher_erreurs(erreurs)
    if not classement:
        print("Aucune note valide.")
        return False
    afficher_classement(classement)
    return True


def main():
    """Point d'entree en ligne de commande."""
    parseur = argparse.ArgumentParser(description="Classement des etudiants")
    parseur.add_argument("fichier", nargs="?", default="notes.csv")
    parseur.add_argument("-d", "--delimiteur", help="ex : ';' (sinon auto)")
    args = parseur.parse_args()
    sys.exit(0 if classement_notes(args.fichier, args.delimiteur) else 1)


if __name__ == "__main__":
    main()
