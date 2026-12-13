import arcade
import constants as C
from platformer import Platformer


def main():
    window = arcade.Window(C.SCREEN_WIDTH, C.SCREEN_HEIGHT, C.SCREEN_TITLE, resizable=False)
    platformer = Platformer()
    window.show_view(platformer)
    arcade.run()

if __name__ == "__main__":
    main()