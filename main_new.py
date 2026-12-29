from kivy.config import Config
Config.set("input", "mouse", "mouse,disable_multitouch")

from models.cafe import Cafe
from ui.interface_isma import DemoQuizKivyApp

if __name__ == "__main__":
    cafe = Cafe("Le Comptoir des Curieux")
    DemoQuizKivyApp(cafe).run()