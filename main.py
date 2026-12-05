import argparse
import os

from models.cafe import Cafe
from ui.interface_cli import InterfaceCLI


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Gestion des soirées quiz du Comptoir des Curieux.",
        allow_abbrev=False,
    )
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument(
        "--demo",
        action="store_true",
        help="lancer la démo simplifiée en ligne de commande",
    )
    modes.add_argument(
        "--demo-graphique",
        action="store_true",
        help="lancer la démo simplifiée dans une interface graphique Kivy",
    )
    modes.add_argument(
        "--mvp",
        action="store_true",
        help="lancer le MVP en interface terminal",
    )
    arguments = parser.parse_args()

    cafe = Cafe("Le Comptoir des Curieux")
    if arguments.mvp:
        from ui.interface_demo import InterfaceDemo

        InterfaceDemo(cafe).lancer()
    elif arguments.demo_graphique:
        os.environ["KIVY_NO_ARGS"] = "1"
        from ui.interface_demo_kivy import DemoQuizKivyApp

        DemoQuizKivyApp(cafe).run()
    elif arguments.demo:
        from ui.interface_demo import InterfaceDemo

        interface = InterfaceDemo(cafe)
        interface.lancer()
    else:
        InterfaceCLI(cafe).lancer()


if __name__ == "__main__":
    main()

"""
from ui.interface_graphique import ComptoirQuizApp


def main() -> None:
    ComptoirQuizApp().run()


if __name__ == "__main__":
    main()
"""