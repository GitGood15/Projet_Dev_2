"""Thème visuel « jeu télé » pour l'interface Kivy du quiz.

Boutons 3D épais, panneaux arrondis, ampoules qui clignotent, palette
bleu nuit / corail / jaune. À placer à côté du fichier de l'interface.
"""

import os

from kivy.clock import Clock
from kivy.graphics import Color, Ellipse, RoundedRectangle
from kivy.metrics import dp
from kivy.properties import ListProperty, NumericProperty
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.spinner import Spinner, SpinnerOption
from kivy.uix.textinput import TextInput
from kivy.uix.widget import Widget


def hex_rgba(code: str, alpha: float = 1.0) -> tuple:
    code = code.lstrip("#")
    r, g, b = (int(code[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return (r, g, b, alpha)


# ---------------------------------------------------------------- palette
FOND = hex_rgba("#1B1740")           # fond de la fenêtre (bleu nuit)
PANNEAU = hex_rgba("#2B2A63")        # fond des cartes
PANNEAU_BORD = hex_rgba("#4A4B9A")   # bord des cartes
CORAIL = hex_rgba("#FF6B6B")         # bouton principal / onglet actif
CORAIL_BORD = hex_rgba("#B8324A")
VIOLET = hex_rgba("#5A5CB8")         # bouton secondaire
VIOLET_BORD = hex_rgba("#33357A")
GRIS = hex_rgba("#9AA0B4")           # bouton « verrouillé »
GRIS_BORD = hex_rgba("#5D6382")
GRIS_CLAIR = hex_rgba("#B9BDD6")
JAUNE = hex_rgba("#FFC93C")
BLEU_CLAIR = hex_rgba("#6EC6FF")
CREME = hex_rgba("#FFF6E5")
TEXTE = (1, 1, 1, 1)
TEXTE_DOUX = hex_rgba("#C9CBF2")
NUIT = hex_rgba("#1B1740")
CONTOUR = (0.1, 0.05, 0.2, 1)
VERT = hex_rgba("#3DDC84")
VERT_FOND = hex_rgba("#1F5E45")
ROUGE = hex_rgba("#FF5C5C")
ROUGE_FOND = hex_rgba("#6B2433")
OR = hex_rgba("#FFC93C")
ARGENT = hex_rgba("#C7CCDA")
BRONZE = hex_rgba("#E08A4B")

# Police optionnelle : dépose un .ttf dans assets/fonts/ (ex. Lilita One,
# gratuite sur Google Fonts) et elle sera utilisée automatiquement.
_POLICE_PERSO = os.path.join("assets", "fonts", "LilitaOne-Regular.ttf")
POLICE = _POLICE_PERSO if os.path.isfile(_POLICE_PERSO) else "Roboto"


# ---------------------------------------------------------------- textes
def etiquette(texte: str = "", taille: str = "16sp", couleur=TEXTE, gras: bool = False,
              halign: str = "center", contour: bool = False, **kwargs) -> Label:
    """Label stylé ; `contour=True` ajoute le liseré sombre des titres de jeu."""
    if contour:
        kwargs.setdefault("outline_width", 3)
        kwargs.setdefault("outline_color", CONTOUR)
    label = Label(
        text=texte,
        font_size=taille,
        color=couleur,
        bold=gras,
        halign=halign,
        valign="middle",
        font_name=POLICE,
        **kwargs,
    )
    label.bind(size=label.setter("text_size"))
    return label


# ---------------------------------------------------------------- panneau
class Panneau(BoxLayout):
    """Carte arrondie avec un bord de couleur."""

    couleur_fond = ListProperty(list(PANNEAU))
    couleur_bord = ListProperty(list(PANNEAU_BORD))
    rayon = NumericProperty(18)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        with self.canvas.before:
            self._c_bord = Color()
            self._r_bord = RoundedRectangle()
            self._c_fond = Color()
            self._r_fond = RoundedRectangle()
        self.bind(
            pos=self._maj, size=self._maj, rayon=self._maj,
            couleur_fond=self._maj, couleur_bord=self._maj,
        )
        self._maj()

    def _maj(self, *_):
        epaisseur = dp(3)
        rayon = dp(self.rayon)
        self._c_bord.rgba = self.couleur_bord
        self._r_bord.pos = self.pos
        self._r_bord.size = self.size
        self._r_bord.radius = [rayon]
        self._c_fond.rgba = self.couleur_fond
        self._r_fond.pos = (self.x + epaisseur, self.y + epaisseur)
        self._r_fond.size = (max(self.width - 2 * epaisseur, 0), max(self.height - 2 * epaisseur, 0))
        self._r_fond.radius = [max(rayon - epaisseur, 0)]


# ---------------------------------------------------------------- bouton 3D
class BoutonJeu(ButtonBehavior, Label):
    """Gros bouton arrondi avec relief : il « s'enfonce » quand on clique."""

    couleur = ListProperty(list(CORAIL))
    couleur_bord = ListProperty(list(CORAIL_BORD))
    relief = NumericProperty(6)

    def __init__(self, **kwargs):
        kwargs.setdefault("font_size", "18sp")
        kwargs.setdefault("bold", True)
        kwargs.setdefault("font_name", POLICE)
        kwargs.setdefault("color", TEXTE)
        kwargs.setdefault("outline_width", 2)
        kwargs.setdefault("outline_color", CONTOUR)
        kwargs.setdefault("halign", "center")
        kwargs.setdefault("valign", "middle")
        super().__init__(**kwargs)
        with self.canvas.before:
            self._c_bord = Color()
            self._r_bord = RoundedRectangle()
            self._c_face = Color()
            self._r_face = RoundedRectangle()
            self._c_reflet = Color()
            self._r_reflet = RoundedRectangle()
        self.bind(
            pos=self._maj, size=self._maj, state=self._maj,
            couleur=self._maj, couleur_bord=self._maj, relief=self._maj,
        )
        self._maj()

    def _maj(self, *_):
        relief = dp(self.relief)
        enfonce = self.state == "down"
        decalage = relief * (0.35 if enfonce else 1)
        x, y = self.pos
        w, h = self.size
        h_face = max(h - relief, 0)
        y_face = y + decalage
        rayon = [dp(14)]

        self._c_bord.rgba = self.couleur_bord
        self._r_bord.pos = (x, y)
        self._r_bord.size = (w, h_face + decalage)
        self._r_bord.radius = rayon

        self._c_face.rgba = self.couleur
        self._r_face.pos = (x, y_face)
        self._r_face.size = (w, h_face)
        self._r_face.radius = rayon

        self._c_reflet.rgba = (1, 1, 1, 0.08 if enfonce else 0.17)
        self._r_reflet.pos = (x + dp(10), y_face + h_face * 0.56)
        self._r_reflet.size = (max(w - dp(20), 0), h_face * 0.34)
        self._r_reflet.radius = [dp(10)]

        # le texte reste centré sur la face du bouton
        decalage_texte = 2 * decalage - relief
        self.padding = [dp(10), max(0, -decalage_texte), dp(10), max(0, decalage_texte)]
        self.text_size = self.size


# ---------------------------------------------------------------- champs
class ChampJeu(TextInput):
    """Champ de saisie clair, bien lisible, texte centré verticalement."""

    def __init__(self, **kwargs):
        kwargs.setdefault("multiline", False)
        kwargs.setdefault("font_size", "18sp")
        kwargs.setdefault("background_normal", "")
        kwargs.setdefault("background_active", "")
        kwargs.setdefault("background_disabled_normal", "")
        kwargs.setdefault("background_color", CREME)
        kwargs.setdefault("foreground_color", NUIT)
        kwargs.setdefault("hint_text_color", (0.42, 0.42, 0.6, 1))
        kwargs.setdefault("cursor_color", CORAIL_BORD)
        kwargs.setdefault("selection_color", (1, 0.42, 0.42, 0.35))
        kwargs.setdefault("write_tab", False)
        super().__init__(**kwargs)
        self.bind(height=self._centrer)
        self._centrer()

    def _centrer(self, *_):
        marge = max(0, (self.height - self.font_size * 1.3) / 2)
        self.padding = [dp(14), marge, dp(14), marge]


class OptionJeu(SpinnerOption):
    def __init__(self, **kwargs):
        kwargs.setdefault("background_normal", "")
        kwargs.setdefault("background_down", "")
        kwargs.setdefault("background_color", PANNEAU_BORD)
        kwargs.setdefault("font_size", "18sp")
        kwargs.setdefault("color", TEXTE)
        super().__init__(**kwargs)


class SelecteurJeu(Spinner):
    """Liste déroulante aux couleurs du jeu."""

    def __init__(self, **kwargs):
        kwargs.setdefault("option_cls", OptionJeu)
        kwargs.setdefault("background_normal", "")
        kwargs.setdefault("background_down", "")
        kwargs.setdefault("background_color", CORAIL)
        kwargs.setdefault("font_size", "20sp")
        kwargs.setdefault("bold", True)
        kwargs.setdefault("color", TEXTE)
        kwargs.setdefault("font_name", POLICE)
        super().__init__(**kwargs)


# ---------------------------------------------------------------- décor
class Pastille(Label):
    """Rond de couleur avec un texte dedans (rang au classement, etc.)."""

    couleur = ListProperty(list(VIOLET))

    def __init__(self, **kwargs):
        kwargs.setdefault("font_size", "22sp")
        kwargs.setdefault("bold", True)
        kwargs.setdefault("font_name", POLICE)
        kwargs.setdefault("color", TEXTE)
        super().__init__(**kwargs)
        with self.canvas.before:
            self._c = Color()
            self._e = Ellipse()
        self.bind(pos=self._maj, size=self._maj, couleur=self._maj)
        self._maj()

    def _maj(self, *_):
        diametre = min(self.width, self.height)
        self._c.rgba = self.couleur
        self._e.size = (diametre, diametre)
        self._e.pos = (self.center_x - diametre / 2, self.center_y - diametre / 2)


class Guirlande(Widget):
    """Rangée d'ampoules jaunes et bleues qui clignotent, comme sur un plateau télé."""

    def __init__(self, **kwargs):
        kwargs.setdefault("size_hint_y", None)
        kwargs.setdefault("height", dp(18))
        super().__init__(**kwargs)
        self._phase = 0
        self.bind(pos=self._dessiner, size=self._dessiner)
        Clock.schedule_interval(self._clignoter, 0.6)

    def _clignoter(self, _dt):
        self._phase = 1 - self._phase
        self._dessiner()

    def _dessiner(self, *_):
        self.canvas.clear()
        if self.width <= 0:
            return
        nombre = max(2, int(self.width // dp(36)))
        pas = self.width / nombre
        rayon = dp(7)
        with self.canvas:
            for i in range(nombre):
                allumee = (i + self._phase) % 2 == 0
                couleur = JAUNE if i % 2 == 0 else BLEU_CLAIR
                Color(couleur[0], couleur[1], couleur[2], 1 if allumee else 0.35)
                Ellipse(
                    pos=(self.x + pas * (i + 0.5) - rayon, self.center_y - rayon),
                    size=(2 * rayon, 2 * rayon),
                )
