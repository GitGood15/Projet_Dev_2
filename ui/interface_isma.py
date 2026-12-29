

import os
from datetime import date

from kivy.app import App
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.widget import Widget

from models.cafe import Cafe
from models.manche import Manche
from models.soiree_quiz import SoireeQuiz
from services.importateur_questions import charger_questionnaire
from services.partie import Partie

from ui.style_jeu import (
    ARGENT, BRONZE, CORAIL, CORAIL_BORD, FOND, GRIS, GRIS_BORD, GRIS_CLAIR, JAUNE, NUIT, OR,
    PANNEAU_BORD, ROUGE, ROUGE_FOND, TEXTE, TEXTE_DOUX, VERT, VERT_FOND, VIOLET, VIOLET_BORD,
    BoutonJeu, ChampJeu, Guirlande, Panneau, Pastille, SelecteurJeu, etiquette,
)


class DemoQuizLayout(BoxLayout):
    def __init__(self, cafe: Cafe, chemin_local: str = "data/donnees_cafe.json", **kwargs):
        super().__init__(orientation="vertical", padding=dp(18), spacing=dp(12), **kwargs)
        self.__cafe = cafe
        self.__chemin_local = chemin_local
        self.__message = "Prêt."
        self.__message_erreur = False
        self.__onglet_actif = "Accueil"
        self.__boutons_nav: dict[str, BoutonJeu] = {}

        self.__partie = None
        self.__charger_donnees_locales()
        self.__charger_questions()
        self.__construire_interface()
        self.__afficher_accueil()

    
    def __charger_donnees_locales(self) -> None:
        if not os.path.isfile(self.__chemin_local):
            return
        try:
            with open(self.__chemin_local, "r", encoding="utf-8") as fichier:
                donnees = fichier.read()
            if not donnees.strip():
                self.__message = "Fichier de données vide : démarrage avec des données vierges."
                return
            self.__cafe.restaurer_etat(donnees)
        except (OSError, ValueError, KeyError, TypeError) as erreur:
            self.__message = f"Chargement local impossible : {erreur}"
            self.__message_erreur = True
       
    def __charger_questions(self) -> None:
        if self.__cafe.questions or self.__message_erreur:
            return
        try:
            self.__cafe.initialiser_banque(charger_questionnaire("questionnaire.json"))
        except (OSError, ValueError, KeyError, TypeError) as erreur:
            self.__message = f"Questions non chargées : {erreur}"
            self.__message_erreur = True
    
    
    
    def __sauvegarder_auto(self) -> None:
        dossier = os.path.dirname(self.__chemin_local)
        if dossier:
            os.makedirs(dossier, exist_ok=True)
        with open(self.__chemin_local, "w", encoding="utf-8") as fichier:
            fichier.write(self.__cafe.serialiser_etat())

    def __soiree_active(self) -> SoireeQuiz | None:
        return next((soiree for soiree in self.__cafe.soirees if soiree.en_cours), None)

    
    def __construire_interface(self) -> None:
        # --- en-tête : guirlande d'ampoules + titre + badge QUIZ + statut
        entete = Panneau(
            orientation="vertical", size_hint_y=None, height=dp(116),
            padding=[dp(16), dp(10), dp(16), dp(10)], spacing=dp(6),
        )
        entete.add_widget(Guirlande())
        ligne = BoxLayout(spacing=dp(14))
        ligne.add_widget(
            etiquette(self.__cafe.nom.upper(), "30sp", TEXTE, gras=True, halign="left", contour=True)
        )
        badge = BoutonJeu(
            text="QUIZ", color=JAUNE, font_size="26sp",
            size_hint=(None, None), size=(dp(120), dp(54)), pos_hint={"center_y": 0.5},
        )
        ligne.add_widget(badge)
        self.__statut_cadre = Panneau(
            size_hint=(None, None), size=(dp(290), dp(48)), pos_hint={"center_y": 0.5},
            padding=dp(8), rayon=14, couleur_fond=list(NUIT),
        )
        self.__statut = etiquette("", "16sp", TEXTE, gras=True)
        self.__statut_cadre.add_widget(self.__statut)
        ligne.add_widget(self.__statut_cadre)
        entete.add_widget(ligne)
        self.add_widget(entete)

        
        navigation = BoxLayout(size_hint_y=None, height=dp(60), spacing=dp(8))
        for texte, callback in (
            ("Accueil", self.__afficher_accueil),
            ("Créer soirée", self.__afficher_creation),
            ("Équipes", self.__afficher_equipes),
            ("Jouer", self.__afficher_jeu),
            ("Scores", self.__afficher_scores),
            ("Classement", self.__afficher_classement),
            ("Terminer soirée", self.__afficher_fin_soiree),
        ):
            bouton = BoutonJeu(text=texte, font_size="16sp")
            bouton.bind(on_press=lambda _, action=callback: action())
            self.__boutons_nav[texte] = bouton
            navigation.add_widget(bouton)
        self.add_widget(navigation)

        
        self.__contenu = Panneau(orientation="vertical", padding=dp(18), spacing=dp(12))
        self.add_widget(self.__contenu)

        
        self.__bandeau = Panneau(
            size_hint_y=None, height=dp(48), padding=[dp(16), 0, dp(16), 0], rayon=14,
        )
        self.__notification = etiquette(self.__message, "16sp", TEXTE, gras=True, halign="left")
        self.__bandeau.add_widget(self.__notification)
        self.add_widget(self.__bandeau)
        self.__colorer_bandeau(self.__message_erreur)
        self.__rafraichir_entete()

    def __colorer_bandeau(self, erreur: bool) -> None:
        fond, bord = (ROUGE_FOND, ROUGE) if erreur else (VERT_FOND, VERT)
        self.__bandeau.couleur_fond = list(fond)
        self.__bandeau.couleur_bord = list(bord)

    def __peindre_navigation(self) -> None:
        """Onglet actif en corail, onglets indisponibles en gris « verrouillé »."""
        soiree = self.__soiree_active()
        for nom, bouton in self.__boutons_nav.items():
            if nom == self.__onglet_actif:
                fond, bord = CORAIL, CORAIL_BORD
            elif (nom == "Créer soirée" and soiree is not None) or (
                nom not in ("Accueil", "Créer soirée") and soiree is None
            ):
                fond, bord = GRIS, GRIS_BORD
            else:
                fond, bord = VIOLET, VIOLET_BORD
            bouton.couleur = list(fond)
            bouton.couleur_bord = list(bord)

    def __rafraichir_entete(self) -> None:
        soiree = self.__soiree_active()
        if soiree:
            self.__statut.text = f"Soirée active · {soiree.date:%d/%m/%Y}"
            self.__statut_cadre.couleur_bord = list(VERT)
        else:
            self.__statut.text = "Aucune soirée active"
            self.__statut_cadre.couleur_bord = list(GRIS)
        self.__peindre_navigation()

    def __notifier(self, texte: str, erreur: bool = False) -> None:
        self.__notification.text = texte
        self.__colorer_bandeau(erreur)

    def __vider_contenu(self, titre: str, onglet: str) -> None:
        self.__onglet_actif = onglet
        self.__peindre_navigation()
        self.__contenu.clear_widgets()
        self.__contenu.add_widget(
            etiquette(titre, "26sp", JAUNE, gras=True, contour=True, size_hint_y=None, height=dp(44))
        )

    
    @staticmethod
    def __champ(placeholder: str, valeur: str = "", numerique: bool = False) -> ChampJeu:
        return ChampJeu(
            hint_text=placeholder,
            text=valeur,
            input_filter="int" if numerique else None,
        )

    @staticmethod
    def __grille_formulaire(nb_lignes: int) -> GridLayout:
        hauteur_ligne, espace = dp(42), dp(8)
        return GridLayout(
            cols=2,
            spacing=espace,
            size_hint_y=None,
            row_default_height=hauteur_ligne,
            row_force_default=True,
            height=nb_lignes * hauteur_ligne + (nb_lignes - 1) * espace,
        )

    @staticmethod
    def __ajouter_champ(grille: GridLayout, libelle: str, champ: ChampJeu) -> None:
        grille.add_widget(etiquette(libelle, "17sp", TEXTE_DOUX, halign="left", size_hint_x=0.4))
        champ.size_hint_x = 0.6
        grille.add_widget(champ)

    @staticmethod
    def __entier(champ: ChampJeu, libelle: str, minimum: int, maximum: int | None = None) -> int:
        try:
            valeur = int(champ.text)
        except ValueError as erreur:
            raise ValueError(f"{libelle} doit être un nombre entier.") from erreur
        if valeur < minimum or (maximum is not None and valeur > maximum):
            limite = f"entre {minimum} et {maximum}" if maximum is not None else f"au moins {minimum}"
            raise ValueError(f"{libelle} doit être {limite}.")
        return valeur

    @staticmethod
    def __bouton_action(texte: str, hauteur: int = 60, secondaire: bool = False) -> BoutonJeu:
        bouton = BoutonJeu(text=texte, size_hint_y=None, height=dp(hauteur), font_size="22sp")
        if secondaire:
            bouton.couleur = list(VIOLET)
            bouton.couleur_bord = list(VIOLET_BORD)
        return bouton

    
    def __afficher_accueil(self) -> None:
        self.__vider_contenu("PARCOURS DE DÉMONSTRATION", "Accueil")
        soiree = self.__soiree_active()
        texte = (
            "Créez une soirée, inscrivez les équipes, saisissez les scores puis consultez le classement."
        )
        if soiree:
            texte += (
                f"\n\nSoirée du {soiree.date:%d/%m/%Y} · {len(soiree.manches)} manche(s) · "
                f"{len(soiree.equipes)} équipe(s)"
            )
        self.__contenu.add_widget(etiquette(texte, "19sp", TEXTE_DOUX))

        if soiree:
            actions = (
                ("Inscrire les équipes", self.__afficher_equipes),
                ("Saisir les scores", self.__afficher_scores),
                ("Voir le classement", self.__afficher_classement),
            )
        else:
            actions = (("Créer une soirée", self.__afficher_creation),)
        for texte_bouton, action in actions:
            bouton = self.__bouton_action(texte_bouton, hauteur=72)
            bouton.font_size = "24sp"
            bouton.bind(on_press=lambda _, a=action: a())
            self.__contenu.add_widget(bouton)
        self.__rafraichir_entete()

    def __afficher_creation(self) -> None:
        self.__vider_contenu("CRÉER UNE SOIRÉE", "Créer soirée")
        if self.__cafe.a_soiree_en_cours():
            self.__contenu.add_widget(etiquette("Une soirée est déjà en cours.", "19sp", TEXTE_DOUX))
            return

        grille = self.__grille_formulaire(2)
        manches = self.__champ("Nombre de manches", "3", numerique=True)
        questions = self.__champ("Questions par manche", "5", numerique=True)
        self.__ajouter_champ(grille, "Nombre de manches :", manches)
        self.__ajouter_champ(grille, "Questions par manche :", questions)
        self.__contenu.add_widget(grille)

        bouton = self.__bouton_action("Créer la soirée")

        def creer(_):
            try:
                nb_manches = self.__entier(manches, "Le nombre de manches", 1)
                nb_questions = self.__entier(questions, "Le nombre de questions", 1)
                soiree = SoireeQuiz.creer_soiree(date.today(), nb_manches, nb_questions)
                for numero in range(1, nb_manches + 1):
                    soiree.ajouter_manche(Manche(numero, False))
                self.__cafe.ajouter_soiree(soiree)
                self.__sauvegarder_auto()
                self.__rafraichir_entete()
                self.__notifier("Soirée créée. Vous pouvez inscrire les équipes.")
                self.__afficher_equipes()
            except (ValueError, OSError, KeyError, TypeError) as erreur:
                self.__notifier(str(erreur), erreur=True)

        bouton.bind(on_press=creer)
        self.__contenu.add_widget(bouton)
        self.__contenu.add_widget(Widget())  

    def __afficher_equipes(self) -> None:
        self.__vider_contenu("INSCRIRE UNE ÉQUIPE", "Équipes")
        soiree = self.__soiree_active()
        if soiree is None:
            self.__contenu.add_widget(
                etiquette("Créez d'abord une soirée pour inscrire des équipes.", "19sp", TEXTE_DOUX)
            )
            return

        grille = self.__grille_formulaire(5)
        nom_capitaine = self.__champ("Nom du capitaine")
        prenom_capitaine = self.__champ("Prénom du capitaine")
        telephone = self.__champ("Facultatif")
        nom_equipe = self.__champ("Nom de l'équipe")
        participants = self.__champ("4", "4", numerique=True)
        for libelle, champ in (
            ("Nom du capitaine :", nom_capitaine),
            ("Prénom du capitaine :", prenom_capitaine),
            ("Téléphone (facultatif) :", telephone),
            ("Nom de l'équipe :", nom_equipe),
            ("Nombre de participants :", participants),
        ):
            self.__ajouter_champ(grille, libelle, champ)
        self.__contenu.add_widget(grille)

        bouton = self.__bouton_action("Inscrire l'équipe", hauteur=52)

        def inscrire(_):
            try:
                nom = nom_capitaine.text.strip()
                prenom = prenom_capitaine.text.strip()
                nom_eq = nom_equipe.text.strip()
                if not nom or not prenom or not nom_eq:
                    raise ValueError("Le nom du capitaine, son prénom et le nom de l'équipe sont obligatoires.")
                nombre = self.__entier(participants, "Le nombre de participants", 1)
                capitaine = self.__cafe.rechercher_capitaine(nom, prenom)
                if capitaine is not None and any(
                    equipe.capitaine.id == capitaine.id for equipe in soiree.equipes
                ):
                    raise ValueError("Ce capitaine a déjà une équipe inscrite à cette soirée.")
                if capitaine is None:
                    capitaine = self.__cafe.creer_capitaine(nom, prenom, telephone.text.strip())
                equipe = self.__cafe.creer_equipe(capitaine, nom_eq, nombre)
                soiree.inscrire_equipe(equipe)
                self.__sauvegarder_auto()
                self.__notifier(f"Équipe « {equipe.nom_soiree} » inscrite.")
                self.__afficher_equipes()
            except (ValueError, OSError, KeyError, TypeError) as erreur:
                self.__notifier(str(erreur), erreur=True)

        bouton.bind(on_press=inscrire)
        self.__contenu.add_widget(bouton)

        if soiree.equipes:
            self.__contenu.add_widget(
                etiquette("Équipes inscrites :", "17sp", JAUNE, gras=True, halign="left",
                          size_hint_y=None, height=dp(28))
            )
            scroll = ScrollView()
            liste = GridLayout(cols=1, spacing=dp(2), size_hint_y=None)
            liste.bind(minimum_height=liste.setter("height"))
            for equipe in soiree.equipes:
                liste.add_widget(
                    etiquette(
                        f"•  {equipe.nom_soiree} — {equipe.nb_participants} participant(s)",
                        "16sp", TEXTE_DOUX, halign="left", size_hint_y=None, height=dp(26),
                    )
                )
            scroll.add_widget(liste)
            self.__contenu.add_widget(scroll)

    def __afficher_jeu(self) -> None:
        soiree = self.__soiree_active()
        if soiree is None or not soiree.equipes:
            self.__vider_contenu("JOUER", "Jouer")
            message = "Créez d'abord une soirée." if soiree is None else "Inscrivez d'abord au moins une équipe."
            self.__contenu.add_widget(etiquette(message, "19sp", TEXTE_DOUX))
            return

        
        if self.__partie and (self.__partie.soiree is not soiree or self.__partie.manche.scores):
            self.__partie = None
        if self.__partie:
            self.__afficher_question()
            return

        self.__vider_contenu("JOUER", "Jouer")
        manche = Partie.prochaine_manche(soiree)
        if manche is None:
            self.__contenu.add_widget(
                etiquette("Plus aucune manche classique à jouer.", "19sp", TEXTE_DOUX)
            )
            bouton = self.__bouton_action("Voir le classement")
            bouton.bind(on_press=lambda _: self.__afficher_classement())
        else:
            self.__contenu.add_widget(
                etiquette(
                    f"Manche {manche.numero} sur {soiree.nb_manches} · "
                    f"{soiree.nb_questions_par_manche} questions · {len(soiree.equipes)} équipe(s)",
                    "22sp", TEXTE_DOUX,
                )
            )
            bouton = self.__bouton_action(f"Lancer la manche {manche.numero}", hauteur=72)
            bouton.bind(on_press=lambda _: self.__lancer_manche(soiree, manche))
        self.__contenu.add_widget(bouton)

    def __lancer_manche(self, soiree: SoireeQuiz, manche: Manche) -> None:
        """Crée la partie et affiche la première question."""
        try:
            self.__partie = Partie(soiree, manche, self.__cafe.questions)
            self.__sauvegarder_auto()
            self.__notifier(f"Manche {manche.numero} lancée.")
            self.__afficher_question()
        except (ValueError, OSError) as erreur:
            self.__notifier(str(erreur), erreur=True)

    def __afficher_question(self) -> None:
        """Affiche la question, les choix, puis les équipes une fois la réponse montrée."""
        partie = self.__partie
        question = partie.question
        self.__vider_contenu(
            f"MANCHE {partie.manche.numero} · QUESTION {partie.numero_question}/{partie.nb_questions}", "Jouer"
        )
        self.__contenu.add_widget(
            etiquette(question.enonce, "22sp", TEXTE, gras=True, size_hint_y=None, height=dp(56))
        )
        if question.choix:
            self.__contenu.add_widget(self.__grille_choix(question, partie.reponse_visible))
        elif partie.reponse_visible:
            self.__contenu.add_widget(
                etiquette(question.reponse, "24sp", VERT, gras=True, size_hint_y=None, height=dp(44))
            )

        if partie.reponse_visible:
            self.__notifier("Cliquez sur les équipes qui ont juste.")
            self.__contenu.add_widget(self.__grille_equipes())
        else:
            self.__notifier("Lisez la question aux équipes.")
            self.__contenu.add_widget(Widget())
        self.__contenu.add_widget(self.__boutons_question())

    @staticmethod
    def __grille_choix(question, reponse_visible: bool) -> GridLayout:
        """Les 4 propositions ; la bonne devient verte quand la réponse est affichée."""
        grille = GridLayout(cols=2, spacing=dp(10), size_hint_y=None, height=dp(92))
        for lettre, texte in question.choix.items():
            bonne = reponse_visible and texte == question.reponse
            case = Panneau(
                padding=[dp(16), 0, dp(16), 0], rayon=14,
                couleur_fond=list(VERT_FOND if bonne else NUIT),
                couleur_bord=list(VERT if bonne else PANNEAU_BORD),
            )
            case.add_widget(etiquette(f"{lettre.upper()}.  {texte}", "15sp", TEXTE, gras=bonne, halign="left"))
            grille.add_widget(case)
        return grille

    def __grille_equipes(self) -> ScrollView:
        """Un bouton par équipe : vert = bonne réponse."""
        partie = self.__partie
        scroll = ScrollView()
        grille = GridLayout(cols=4, spacing=dp(8), size_hint_y=None)
        grille.bind(minimum_height=grille.setter("height"))

        def peindre(bouton: BoutonJeu, equipe) -> None:
            juste = partie.a_juste(equipe)
            bouton.text = f"{equipe.nom_soiree} · {partie.points(equipe)} pt"
            bouton.couleur = list(VERT if juste else VIOLET)
            bouton.couleur_bord = list(VERT_FOND if juste else VIOLET_BORD)

        def cliquer(bouton: BoutonJeu, equipe) -> None:
            partie.basculer_equipe(equipe)
            peindre(bouton, equipe)

        for equipe in partie.soiree.equipes:
            bouton = BoutonJeu(size_hint_y=None, height=dp(44), shorten=True)
            peindre(bouton, equipe)
            bouton.bind(on_press=lambda b, e=equipe: cliquer(b, e))
            grille.add_widget(bouton)
        scroll.add_widget(grille)
        return scroll

    def __boutons_question(self) -> BoxLayout:
        """Les boutons du bas : précédente, afficher la réponse, suivante ou terminer."""
        partie = self.__partie
        ligne = BoxLayout(size_hint_y=None, height=dp(56), spacing=dp(14))
        if partie.numero_question > 1:
            precedente = self.__bouton_action("Précédente", hauteur=56, secondaire=True)
            precedente.size_hint_x = 0.4
            precedente.bind(on_press=lambda _: self.__changer_question(partie.question_precedente))
            ligne.add_widget(precedente)

        if not partie.reponse_visible:
            texte, action = "Afficher la réponse", lambda: self.__changer_question(partie.reveler_reponse)
        elif not partie.est_derniere_question:
            texte, action = "Question suivante", lambda: self.__changer_question(partie.question_suivante)
        else:
            texte, action = "Terminer la manche", self.__terminer_manche
        bouton = self.__bouton_action(texte, hauteur=56)
        bouton.bind(on_press=lambda _: action())
        ligne.add_widget(bouton)
        return ligne

    def __changer_question(self, action) -> None:
        """Exécute l'action demandée puis redessine l'écran."""
        action()
        self.__afficher_question()

    def __terminer_manche(self) -> None:
        """Enregistre les points et montre le classement."""
        try:
            numero = self.__partie.manche.numero
            self.__partie.terminer()
            self.__partie = None
            self.__sauvegarder_auto()
            self.__notifier(self.__message_suite(self.__soiree_active()))
            self.__afficher_classement()
        except (ValueError, OSError) as erreur:
            self.__notifier(str(erreur), erreur=True)

    @staticmethod
    def __message_suite(soiree: SoireeQuiz) -> str:
        """Dit quoi faire après l'enregistrement d'une manche."""
        suivante = Partie.prochaine_manche(soiree)
        if suivante is None:
            return "Points enregistrés. Toutes les manches sont jouées : vous pouvez terminer l" \
            "a soirée."
        return f"Points enregistrés. La soirée continue avec la manche {suivante.numero}."
    
    def __afficher_scores(self) -> None:
        self.__vider_contenu("SAISIR LES SCORES", "Scores")
        soiree = self.__soiree_active()
        if soiree is None:
            self.__contenu.add_widget(etiquette("Créez d'abord une soirée.", "19sp", TEXTE_DOUX))
            return
        if not soiree.equipes:
            self.__contenu.add_widget(
                etiquette("Inscrivez d'abord au moins une équipe.", "19sp", TEXTE_DOUX)
            )
            return

        if self.__partie and self.__partie.soiree is soiree and not self.__partie.manche.scores:
            self.__contenu.add_widget(
                etiquette(
                    f"La manche {self.__partie.manche.numero} est en cours.\n"
                    "Ses points s'enregistrent tout seuls avec « Terminer la manche ».",
                    "19sp", TEXTE_DOUX,
                )
            )
            bouton = self.__bouton_action("Reprendre la manche")
            bouton.bind(on_press=lambda _: self.__afficher_jeu())
            self.__contenu.add_widget(bouton)
            return

        manches = [f"Manche {manche.numero}" for manche in soiree.manches]
        selecteur = SelecteurJeu(text=manches[0], values=manches, size_hint_y=None, height=dp(50))
        self.__contenu.add_widget(
            etiquette("Choisissez la manche :", "17sp", TEXTE_DOUX, size_hint_y=None, height=dp(30))
        )
        self.__contenu.add_widget(selecteur)

        scroll = ScrollView()
        grille_scores = GridLayout(cols=2, spacing=dp(10), size_hint_y=None)
        grille_scores.bind(minimum_height=grille_scores.setter("height"))
        champs: dict[str, ChampJeu] = {}

        def afficher_champs(_, numero_texte: str) -> None:
            grille_scores.clear_widgets()
            champs.clear()
            numero = int(numero_texte.split()[-1])
            manche = soiree.obtenir_manche(numero)
            for equipe in soiree.equipes:
                grille_scores.add_widget(
                    etiquette(
                        equipe.nom_soiree, "18sp", TEXTE, gras=True, halign="left",
                        size_hint_x=0.5, size_hint_y=None, height=dp(46),
                    )
                )
                score_existant = manche.score_pour(equipe)
                champ = self.__champ(
                    "Déjà saisi" if score_existant is not None else f"0 à {soiree.nb_questions_par_manche}",
                    str(score_existant.points_base) if score_existant is not None else "",
                    numerique=True,
                )
                champ.disabled = score_existant is not None
                if score_existant is not None:
                    champ.background_color = GRIS_CLAIR
                champ.size_hint_x = 0.5
                champ.size_hint_y = None
                champ.height = dp(46)
                champs[equipe.id] = champ
                grille_scores.add_widget(champ)

        selecteur.bind(text=afficher_champs)
        afficher_champs(selecteur, manches[0])
        scroll.add_widget(grille_scores)
        self.__contenu.add_widget(scroll)

        bouton = self.__bouton_action("Enregistrer les scores", hauteur=56)

        def enregistrer(_):
            try:
                numero = int(selecteur.text.split()[-1])
                valeurs = []
                for equipe in soiree.equipes:
                    manche = soiree.obtenir_manche(numero)
                    if manche.score_pour(equipe) is not None:
                        continue
                    champ = champs[equipe.id]
                    valeurs.append(
                        (equipe, self.__entier(champ, f"Le score de {equipe.nom_soiree}", 0, soiree.nb_questions_par_manche))
                    )
                if not valeurs:
                    raise ValueError("Les scores de cette manche ont déjà été saisis.")
                for equipe, points in valeurs:
                    soiree.enregistrer_score_equipe(equipe, numero, points)
                self.__sauvegarder_auto()
                self.__rafraichir_entete()
                self.__notifier(self.__message_suite(soiree))
                self.__afficher_classement()
            except (ValueError, OSError, KeyError, TypeError) as erreur:
                self.__notifier(str(erreur), erreur=True)

        bouton.bind(on_press=enregistrer)
        self.__contenu.add_widget(bouton)

    def __afficher_fin_soiree(self) -> None:
        self.__vider_contenu("TERMINER LA SOIRÉE", "Terminer soirée")
        soiree = self.__soiree_active()
        if soiree is None:
            self.__contenu.add_widget(etiquette("Aucune soirée n'est en cours.", "19sp", TEXTE_DOUX))
            return

        self.__contenu.add_widget(
            etiquette(
                f"Terminer la soirée du {soiree.date:%d/%m/%Y} ?\n"
                "Le classement sera figé et les points de championnat attribués.",
                "19sp", TEXTE_DOUX,
            )
        )
        actions = BoxLayout(size_hint_y=None, height=dp(60), spacing=dp(14))
        annuler = self.__bouton_action("Annuler", secondaire=True)
        confirmer = self.__bouton_action("Confirmer la fin de la soirée")
        annuler.bind(on_press=lambda _: self.__afficher_accueil())

        def terminer(_):
            try:
                soiree.cloturer_soiree()
                self.__sauvegarder_auto()
                self.__rafraichir_entete()
                self.__notifier("Soirée terminée et points de championnat attribués.")
                self.__afficher_classement(soiree)
            except (ValueError, OSError, KeyError, TypeError) as erreur:
                self.__notifier(str(erreur), erreur=True)

        confirmer.bind(on_press=terminer)
        actions.add_widget(annuler)
        actions.add_widget(confirmer)
        self.__contenu.add_widget(actions)

    def __afficher_classement(self, soiree: SoireeQuiz | None = None) -> None:
        self.__vider_contenu("CLASSEMENT", "Classement")
        soiree = soiree or self.__soiree_active()
        if soiree is None:
            self.__contenu.add_widget(etiquette("Aucune soirée active.", "19sp", TEXTE_DOUX))
            return
        if not soiree.equipes:
            self.__contenu.add_widget(
                etiquette("Aucune équipe inscrite à cette soirée.", "19sp", TEXTE_DOUX)
            )
            return

        self.__contenu.add_widget(
            etiquette(f"Soirée du {soiree.date:%d/%m/%Y}", "17sp", TEXTE_DOUX, size_hint_y=None, height=dp(30))
        )

        scroll = ScrollView()
        liste = GridLayout(cols=1, spacing=dp(10), size_hint_y=None)
        liste.bind(minimum_height=liste.setter("height"))
        couleurs_rang = {1: OR, 2: ARGENT, 3: BRONZE}

        for rang, equipe in enumerate(soiree.calculer_classement_soiree(), start=1):
            ligne = Panneau(
                size_hint_y=None, height=dp(60), padding=[dp(10), dp(6), dp(16), dp(6)],
                spacing=dp(14), rayon=16,
                couleur_bord=list(OR if rang == 1 else PANNEAU_BORD),
            )
            podium = rang in couleurs_rang
            ligne.add_widget(
                Pastille(
                    text=str(rang), size_hint_x=None, width=dp(46),
                    couleur=list(couleurs_rang.get(rang, VIOLET)),
                    color=NUIT if podium else TEXTE,
                )
            )
            ligne.add_widget(etiquette(equipe.nom_soiree, "21sp", TEXTE, gras=True, halign="left"))
            ligne.add_widget(
                etiquette(
                    f"{equipe.calculer_score_total()} point(s)", "21sp", JAUNE, gras=True,
                    halign="right", size_hint_x=None, width=dp(170), contour=True,
                )
            )
            liste.add_widget(ligne)

        scroll.add_widget(liste)
        self.__contenu.add_widget(scroll)


class DemoQuizKivyApp(App):
    def __init__(self, cafe: Cafe, **kwargs):
        super().__init__(**kwargs)
        self.__cafe = cafe

    def build(self):
        self.title = "Le Comptoir des Curieux — Démo Quiz"
        Window.clearcolor = FOND
        Window.size = (1100, 780)
        return DemoQuizLayout(self.__cafe)
