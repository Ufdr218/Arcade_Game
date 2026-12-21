import arcade
import constants as C
from player import Player
from boss import MinotaurBoss
from menu import Menu


class Platformer(arcade.View):
    def __init__(self):
        super().__init__()
        self.window.background_color = arcade.color.TEA_GREEN

    def on_show_view(self):
        self.setup()

    def setup(self):
        self.player = Player()
        self.player.center_x = 100
        self.player.center_y = 200

        self.player_list = arcade.SpriteList()
        self.player_list.append(self.player)

        self.attack_list = arcade.SpriteList()
        self.attack_list.append(self.player.attack_hitbox)

        self.enemy_list = arcade.SpriteList()
        self.boss = MinotaurBoss()
        self.boss.center_x = 800
        self.boss.center_y = 250
        self.enemy_list.append(self.boss)
        self.attack_list.append(self.boss.attack_hitbox)

        self.wall_list = arcade.SpriteList(use_spatial_hash=True)
        for x in range(-500, 1700, 50):
            wall = arcade.Sprite("resources/apple.png", scale=1.0)
            wall.center_x = x
            wall.center_y = 32
            self.wall_list.append(wall)

        self.physics_engine = arcade.PhysicsEnginePlatformer(self.player, walls=self.wall_list, gravity_constant=C.GRAVITY)
        self.boss_physics = arcade.PhysicsEnginePlatformer(self.boss, walls=self.wall_list, gravity_constant=C.GRAVITY)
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
            self.enemy_list.draw(pixelated=True)
            self.enemy_list.draw_hit_boxes()
            self.attack_list.draw_hit_boxes()

        with self.gui_camera.activate():
            arcade.draw_text(f"HP: {self.player.hp}", 20, C.SCREEN_HEIGHT - 40, arcade.color.BLACK, 20)

    def on_update(self, delta_time):
        self.physics_engine.update()
        self.player.update_player(delta_time, self.physics_engine.can_jump())

        if self.boss in self.enemy_list:
            self.boss_physics.update()
            self.boss.update_boss(delta_time, self.player)

            if arcade.check_for_collision(self.player, self.boss.attack_hitbox):
                self.player.take_damage(self.boss.center_x, 1)

        if self.player.state == "attack":
            hit_list = arcade.check_for_collision_with_list(self.player.attack_hitbox, self.enemy_list)
            hit_any = False
            for enemy in hit_list:
                if enemy not in self.player.hit_enemies:
                    self.player.hit_enemies.add(enemy)
                    enemy.take_damage(1)
                    hit_any = True
                    if enemy.hp <= 0 and enemy.reward_ability:
                        self.player.abilities[enemy.reward_ability] = True
                        print(f"Открыта способность: {enemy.reward_ability}")
            if hit_any:
                self.player.apply_attack_recoil()

        enemy_hits = arcade.check_for_collision_with_list(self.player, self.enemy_list)
        if enemy_hits:
            self.player.take_damage(enemy_hits[0].center_x, 1)
        if self.player.is_dead:
            self.window.show_view(Menu())
            return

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