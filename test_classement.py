import pytest

import classement
from classement import (attribuer_rangs, classement_notes,
                        construire_classement, lire_note, nettoyer_nom)


def ecrire(tmp_path, texte, encodage="utf-8", nom="notes.csv"):
    fichier = tmp_path / nom
    fichier.write_bytes(texte.encode(encodage))
    return str(fichier)


# ---------- notes ----------
@pytest.mark.parametrize("valeur, attendu", [("15", 15.0), ("15,5", 15.5),
                                             (" 0 ", 0.0), ("20", 20.0)])
def test_lire_note_valide(valeur, attendu):
    assert lire_note(valeur) == attendu


@pytest.mark.parametrize("valeur", ["", None, "abc", "-1", "21", "nan", "inf"])
def test_lire_note_invalide(valeur):
    with pytest.raises(ValueError):
        lire_note(valeur)


def test_message_d_erreur_ne_repete_pas_la_valeur_saisie():
    with pytest.raises(ValueError) as e:
        lire_note("\x1b[31mROUGE")
    assert "ROUGE" not in str(e.value)


# ---------- lecture ----------
def test_ligne_trop_courte_est_ignoree(tmp_path):
    chemin = ecrire(tmp_path, "etudiant,matiere,note\nAwa,Maths\nKoffi,P,12\n")
    classement_, erreurs = construire_classement(chemin)
    assert [nom for _, nom, _ in classement_] == ["Koffi"]
    assert len(erreurs) == 1 and "Ligne 2" in erreurs[0]


def test_export_excel_point_virgule_bom_virgule_decimale(tmp_path):
    chemin = ecrire(tmp_path, "etudiant;matiere;note\nAwa;Maths;15,5\n",
                    encodage="utf-8-sig")
    assert construire_classement(chemin) == ([(1, "Awa", 15.5)], [])


def test_colonne_matiere_facultative(tmp_path):
    chemin = ecrire(tmp_path, "etudiant,note\nAwa,14\n")
    assert construire_classement(chemin)[0][0][1] == "Awa"


def test_colonnes_manquantes(tmp_path):
    with pytest.raises(ValueError):
        construire_classement(ecrire(tmp_path, "nom,valeur\nAwa,10\n"))


# ---------- classement ----------
def test_ex_aequo_meme_rang_et_ordre_alphabetique(tmp_path):
    chemin = ecrire(tmp_path, "etudiant,note\nYao,12\nKossi,12\nAmi,15\n")
    classement_, _ = construire_classement(chemin)
    assert [(r, n) for r, n, _ in classement_] == [(1, "Ami"), (2, "Kossi"),
                                                   (2, "Yao")]


def test_casse_des_noms_regroupee(tmp_path):
    chemin = ecrire(tmp_path, "etudiant,note\nAwa,10\nawa,20\n")
    classement_, _ = construire_classement(chemin)
    assert len(classement_) == 1 and classement_[0][2] == 15.0


def test_rangs_comparent_les_moyennes_arrondies():
    moyennes = [("A", 14.6666667), ("B", 14.6666666)]
    assert [r for r, _, _ in attribuer_rangs(moyennes)] == [1, 1]


# ---------- securite ----------
def test_nettoyer_nom_retire_caracteres_de_controle():
    assert nettoyer_nom("Awa\x1b[2J\x07\n") == "Awa[2J"


def test_nettoyer_nom_limite_la_longueur():
    assert len(nettoyer_nom("a" * 500)) == classement.LONGUEUR_NOM_MAX


def test_extension_non_csv_refusee(tmp_path):
    chemin = ecrire(tmp_path, "etudiant,note\nAwa,10\n", nom="notes.txt")
    with pytest.raises(ValueError):
        construire_classement(chemin)


def test_dossier_refuse(tmp_path):
    with pytest.raises(FileNotFoundError):
        construire_classement(str(tmp_path))


def test_fichier_trop_volumineux(tmp_path, monkeypatch):
    monkeypatch.setattr(classement, "TAILLE_MAX_FICHIER", 10)
    chemin = ecrire(tmp_path, "etudiant,note\nAwa,10\n")
    with pytest.raises(ValueError):
        construire_classement(chemin)


def test_trop_de_lignes(tmp_path, monkeypatch):
    monkeypatch.setattr(classement, "NB_LIGNES_MAX", 2)
    chemin = ecrire(tmp_path, "etudiant,note\nA,1\nB,2\nC,3\n")
    with pytest.raises(ValueError):
        construire_classement(chemin)


def test_fichier_binaire_refuse_proprement(tmp_path, capsys):
    chemin = tmp_path / "notes.csv"
    chemin.write_bytes(b"\xff\xfe\x00\x81\x82")
    assert classement_notes(str(chemin)) is False
    assert "Erreur" in capsys.readouterr().out


def test_fichier_vide_et_introuvable(tmp_path, capsys):
    assert classement_notes(ecrire(tmp_path, "")) is False
    assert classement_notes(str(tmp_path / "absent.csv")) is False
    assert capsys.readouterr().out.count("Erreur :") == 2


def test_les_erreurs_affichees_sont_limitees(tmp_path, capsys):
    lignes = "".join(f"E{i},abc\n" for i in range(30))
    chemin = ecrire(tmp_path, "etudiant,note\n" + lignes + "Awa,10\n")
    assert classement_notes(chemin) is True
    sortie = capsys.readouterr().out
    assert sortie.count("ignoree") == 11 and "20 autres" in sortie
