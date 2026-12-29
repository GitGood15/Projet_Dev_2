import json

from models.question import Question

NIVEAUX = {"facile": 1, "moyen": 2, "difficile": 3}


def charger_questionnaire(chemin: str) -> list[Question]:
    with open(chemin, "r", encoding="utf-8") as fichier:
        donnees = json.load(fichier)

    questions = []
    for item in donnees:
        choix = {lettre: item[lettre] for lettre in ("a", "b", "c", "d")}
        questions.append(
            Question(
                enonce=item["question"],
                reponse=choix[item["reponse"]],
                theme=item["domaine"],
                niveau_difficulte=NIVEAUX[item["difficulte"]],
                choix=choix,
            )
        )
    return questions