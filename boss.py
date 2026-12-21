import arcade
import constants as C
from load_animation import load_animation_frames


class Boss(arcade.Sprite):
    def __init__(self, texture, max_hp, scale=1.0, reward_ability=None, attack_width=10, attack_height=10):
        super().__init__(texture, scale=scale)

        self.max_hp = max_hp
        self.hp = max_hp
        self.reward_ability = reward_ability

        self.direction = "right"
        self.state = "idle"
        self.anim_index = 0
        self.anim_timer = 0
        self.hurt_flash_timer = 0
        self.death_timer = 0.15

        self.attack_hitbox = arcade.SpriteSolidColor(attack_width, attack_height, color=(0, 0, 0, 0))
        self.hide_attack_hitbox()

    def set_state(self, new_state):
        if self.state != new_state:
            self.state = new_state
            self.anim_index = 0
            self.anim_timer = 0

    def hide_attack_hitbox(self):
        self.attack_hitbox.center_x = 10000
        self.attack_hitbox.center_y = 10000

    def play_animation(self, frames, speed, loop=True):
        self.texture = frames[self.anim_index]
        if self.anim_timer >= speed:
            self.anim_timer = 0.0
            self.anim_index += 1
            if self.anim_index >= len(frames):
                if loop:
                    self.anim_index = 0
                else:
                    self.anim_index = len(frames) - 1
                return True
        return False

    def take_damage(self, amount=1):
        if self.state == "dead":
            return
        self.hp = max(0, self.hp - amount)
        self.hurt_flash_timer = 0.12
        if self.hp <= 0:
            self.state = "dead"
            self.change_x = 0
            self.hide_attack_hitbox()

    def update_boss(self, delta_time, player):
        if self.hurt_flash_timer > 0:
            self.hurt_flash_timer -= delta_time
            self.color = (255, 100, 100)
        else:
            self.color = arcade.color.WHITE

        if self.state == "dead":
            self.death_timer -= delta_time
            if self.death_timer <= 0:
                self.remove_from_sprite_lists()
            return

        self.anim_timer += delta_time
        self.update_ai(delta_time, player)

    def update_ai(self, delta_time, player):
        pass


class MinotaurBoss(Boss):
    def __init__(self):
        self.idle_left, self.idle_right = load_animation_frames("resources/Minotaur/animations/idle", "idle", 16)
        self.walk_left, self.walk_right = load_animation_frames("resources/Minotaur/animations/walk", "walk", 12)
        self.attack_left, self.attack_right = load_animation_frames("resources/Minotaur/animations/atk_1", "atk_1", 16)

        super().__init__(self.idle_right[0], scale=1.7, max_hp=15, reward_ability="dash", attack_width=110, attack_height=90)

        self.hit_box = arcade.hitbox.RotatableHitBox(
            points=[(-28, -64), (28, -64), (28, 8), (-28, 8)],
            position=self.position,
            scale=self.scale,
        )
        self.state_timer = 1.0

    def update_ai(self, delta_time, player):
        dist_x = player.center_x - self.center_x

        if self.state == "idle":
            self.change_x = 0
            self.direction = "right" if dist_x > 0 else "left"
            frames = self.idle_right if self.direction == "right" else self.idle_left
            self.play_animation(frames, speed=0.08, loop=True)

            self.state_timer -= delta_time
            if self.state_timer <= 0:
                self.set_state("walk")

        elif self.state == "walk":
            self.direction = "right" if dist_x > 0 else "left"
            self.change_x = 3.0 if self.direction == "right" else -3.0
            frames = self.walk_right if self.direction == "right" else self.walk_left
            self.play_animation(frames, speed=0.08, loop=True)

            if abs(dist_x) < 130:
                self.change_x = 0
                self.set_state("attack")

        elif self.state == "attack":
            self.change_x = 0
            frames = self.attack_right if self.direction == "right" else self.attack_left
            finished = self.play_animation(frames, speed=0.07, loop=False)

            if 7 <= self.anim_index <= 11:
                offset_x = 90 if self.direction == "right" else -90
                self.attack_hitbox.center_x = self.center_x + offset_x
                self.attack_hitbox.center_y = self.center_y - 40
            else:
                self.hide_attack_hitbox()

            if finished:
                self.hide_attack_hitbox()
                self.state_timer = 0.8
                self.set_state("idle")