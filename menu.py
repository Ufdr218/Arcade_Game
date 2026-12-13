import arcade
import constants as C

class Menu(arcade.View):
    def __init__(self):
        super().__init__()
        self.window.background_color = arcade.color.DARK_SLATE_GRAY

    def on_show_view(self):
        self.window.default_camera.use()

    def on_draw(self):
        self.clear()
        arcade.draw_text(
            "You died",
            C.SCREEN_WIDTH // 2,
            C.SCREEN_HEIGHT // 2 + 40,
            arcade.color.WHITE,
            font_size=20,
            anchor_x="center"
        )
        arcade.draw_text(
            "Press R or Enter to restart",
            C.SCREEN_WIDTH // 2,
            C.SCREEN_HEIGHT // 2 - 20,
            arcade.color.LIGHT_GRAY,
            font_size=20,
            anchor_x="center"
        )

    def on_key_press(self, key, modifiers):
        if key in (arcade.key.R, arcade.key.ENTER):
            from platformer import Platformer
            self.window.show_view(Platformer())