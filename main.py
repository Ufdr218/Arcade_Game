import arcade
import constants as C
from player import Player


class Game(arcade.Window):
    def __init__(self, width, height, title):
        super().__init__(width, height, title, resizable=False)
        self.background_color = arcade.color.TEA_GREEN

    def setup(self):
        self.player = Player()
        self.player.center_x = 100
        self.player.center_y = 200

        self.player_list = arcade.SpriteList()
        self.player_list.append(self.player)

        self.wall_list = arcade.SpriteList(use_spatial_hash=True)
        for x in range(-500, 1700, 50):
            wall = arcade.Sprite("resources/apple.png", scale=1.0)
            wall.center_x = x
            wall.center_y = 32
            self.wall_list.append(wall)

        self.physics_engine = arcade.PhysicsEnginePlatformer(self.player, walls=self.wall_list, gravity_constant=C.GRAVITY)
        self.world_camera = arcade.Camera2D()
        self.world_camera.position = (self.player.center_x, self.player.center_y + C.PLAYER_BELOW_CENTER)
        self.gui_camera = arcade.Camera2D()

    def on_draw(self):
        self.clear()
        with self.world_camera.activate():
            self.player_list.draw(pixelated=True)
            self.player_list.draw_hit_boxes()
            self.wall_list.draw()
            self.wall_list.draw_hit_boxes()

        with self.gui_camera.activate():
            arcade.draw_text("HP: 5", 20, C.SCREEN_HEIGHT - 40, arcade.color.BLACK, 20)

    def on_update(self, delta_time):
        self.physics_engine.update()
        self.player.update_player(delta_time, self.physics_engine.can_jump())

        cam_x, cam_y = self.world_camera.position
        target_x = arcade.math.clamp(cam_x, self.player.center_x - C.DEADZONE_HALF_WIDTH, self.player.center_x + C.DEADZONE_HALF_WIDTH)
        target_y = arcade.math.clamp(cam_y, self.player.center_y + C.PLAYER_BELOW_CENTER - C.DEADZONE_HALF_HEIGHT, self.player.center_y + C.PLAYER_BELOW_CENTER + C.DEADZONE_HALF_HEIGHT)
        self.world_camera.position = arcade.math.lerp_2d(
            self.world_camera.position, (target_x, target_y), C.CAMERA_LERP
        )

    def on_key_press(self, key, modifiers):
        self.player.on_key_press(key, self.physics_engine.can_jump())

    def on_mouse_press(self, x, y, button, modifiers):
        self.player.on_mouse_press(button, self.physics_engine.can_jump())

    def on_key_release(self, key, modifiers):
        self.player.on_key_release(key)


def main():
    game = Game(C.SCREEN_WIDTH, C.SCREEN_HEIGHT, C.SCREEN_TITLE)
    game.setup()
    arcade.run()

if __name__ == "__main__":
    main()