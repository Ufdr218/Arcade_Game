import arcade
import constants as C
from load_animation import load_animation_frames


class Player(arcade.Sprite):
    def __init__(self):
        self.idle_frames_right, self.idle_frames_left = load_animation_frames("resources/Warrior/Individual Sprite/Idle", "Warrior_Idle", 6, trim_right=12)
        self.idle_frames = self.idle_frames_right
        self.run_frames_right, self.run_frames_left = load_animation_frames("resources/Warrior/Individual Sprite/Run", "Warrior_Run", 8, trim_right=12)
        self.run_frames = self.run_frames_right
        self.jump_frames_right, self.jump_frames_left = load_animation_frames("resources/Warrior/Individual Sprite/Jump", "Warrior_Jump", 3, trim_right=12)
        self.jump_frames = self.jump_frames_right
        self.fall_frames_right, self.fall_frames_left = load_animation_frames("resources/Warrior/Individual Sprite/Fall", "Warrior_Fall", 3, trim_right=12)
        self.fall_frames = self.fall_frames_right
        self.attack_frames_right, self.attack_frames_left = load_animation_frames("resources/Warrior/Individual Sprite/Attack", "Warrior_Attack", 12, trim_right=0)
        self.attack_frames = self.attack_frames_right
        self.dash_frames_right, self.dash_frames_left = load_animation_frames("resources/Warrior/Individual Sprite/Dash", "Warrior_Dash", 7, trim_right=12)
        self.dash_frames = self.dash_frames_right
        self.hurt_frames_right, self.hurt_frames_left = load_animation_frames("resources/Warrior/Individual Sprite/Hurt-Effect", "Warrior_hurt", 4, trim_right=12)
        self.hurt_frames = self.hurt_frames_right
        self.death_frames_right, self.death_frames_left = load_animation_frames("resources/Warrior/Individual Sprite/Death-Effect", "Warrior_Death", 11, trim_right=12)
        self.death_frames = self.death_frames_right
        super().__init__(self.idle_frames[0], scale=2)
        self.hp = C.PLAYER_MAX_HP
        self.invulnerable_timer = 0
        self.knockback_timer = 0
        self.dash_timer = 0
        self.dash_cooldown_timer = 0
        self.can_air_dash = True
        self.hit_box = arcade.hitbox.RotatableHitBox(
            points=[
                (-8, -22),
                (8, -22),
                (8, 11),
                (-8, 11)
            ],
            position=self.position,
            scale = self.scale
        )

        self.move_keys = []
        self.attack_hitbox = arcade.SpriteSolidColor(80, 65, color=(255, 0, 0, 100))
        self.hit_enemies = set()
        self.state = "idle"
        self.direction = "right"
        self.anim_index = 0
        self.anim_timer = 0
        self.coyote_timer = C.COYOTE_TIME
        self.jump_buffer_timer = 0
        self.jump_held = False
        self.recoil_timer = 0
        self.is_dead = False
        self.abilities = {
            "dash": False
        }

    def update_player(self, delta_time, can_jump):
        if self.state == "death":
            self.alpha = 255
            self.color = arcade.color.WHITE
        elif self.invulnerable_timer > 0:
            self.invulnerable_timer -= delta_time
            if int(self.invulnerable_timer * 15) % 2 != 0:
                self.alpha = 255
                if self.hp == 1:
                    self.color = (255, 80, 80)
                else:
                    self.color = arcade.color.WHITE
            else:
                self.alpha = 120
                self.color = arcade.color.WHITE

        else:
            self.alpha = 255

        if self.knockback_timer > 0:
            self.knockback_timer -= delta_time
            if self.knockback_timer <= 0:
                self.update_player_speed()

        if self.jump_buffer_timer > 0:
            self.jump_buffer_timer -= delta_time

        if self.jump_buffer_timer > 0 and (can_jump or self.coyote_timer > 0):
            if self.state not in ("dash", "hurt", "death") and self.knockback_timer <= 0:
                self.jump_buffer_timer = 0
                self.coyote_timer = 0
                self.change_y = C.PLAYER_JUMP_SPEED
                if not self.jump_held:
                    self.change_y *= 0.5

        if self.dash_cooldown_timer > 0:
            self.dash_cooldown_timer -= delta_time
        if can_jump:
            self.can_air_dash = True
        
        if self.direction == "right":
            self.idle_frames = self.idle_frames_right
            self.run_frames = self.run_frames_right
            self.jump_frames = self.jump_frames_right
            self.fall_frames = self.fall_frames_right
            self.attack_frames = self.attack_frames_right
            self.dash_frames = self.dash_frames_right
            self.hurt_frames = self.hurt_frames_right
            self.death_frames = self.death_frames_right
        else:
            self.idle_frames = self.idle_frames_left
            self.run_frames = self.run_frames_left
            self.jump_frames = self.jump_frames_left
            self.fall_frames = self.fall_frames_left
            self.attack_frames = self.attack_frames_left
            self.dash_frames = self.dash_frames_left
            self.hurt_frames = self.hurt_frames_left
            self.death_frames = self.death_frames_left

        if self.recoil_timer > 0:
            self.recoil_timer -= delta_time
            if self.recoil_timer <= 0:
                self.update_player_speed()

        if can_jump:
            self.coyote_timer = C.COYOTE_TIME
        else:
            self.coyote_timer -= delta_time

        if self.state == "death":
            self.alpha = 255
            self.anim_timer += delta_time
            if self.anim_timer >= C.ANIMATION_SPEED:
                self.anim_timer = 0
                self.anim_index += 1
                if self.anim_index >= len(self.death_frames):
                    self.anim_index = len(self.death_frames) - 1
                    self.is_dead = True
            self.texture = self.death_frames[self.anim_index]
            self.update_attack_hitbox()
            return

        if self.state == "hurt":
            self.anim_timer += delta_time
            if self.anim_timer >= 0.05:
                self.anim_timer = 0
                self.anim_index += 1
                if self.anim_index >= len(self.hurt_frames):
                    self.state = "idle"
                    self.anim_index = 0
                    self.update_player_speed()
                    return
            self.texture = self.hurt_frames[self.anim_index]
            self.update_attack_hitbox()
            return
        
        self.color = arcade.color.WHITE

        if self.state == "dash":
            self.change_y = C.GRAVITY
            self.dash_timer -= delta_time
            if self.dash_timer <= 0:
                self.state = "idle"
                self.change_y = 0
                self.anim_index = 0
                self.update_player_speed()
                return
            self.anim_timer += delta_time
            if self.anim_timer >= C.DASH_DURATION / len(self.dash_frames_right):
                self.anim_timer = 0
                self.anim_index = min(self.anim_index + 1, len(self.dash_frames_right) - 1)
            self.texture = self.dash_frames[self.anim_index]
            self.update_attack_hitbox()
            return
        
        if self.state == "attack":
            if self.anim_index >= 5 and self.move_keys:
                self.state = "run"
                self.anim_index = 0
                self.hit_enemies = set()
                self.update_player_speed()
                return
            if can_jump and self.recoil_timer <= 0:
                self.change_x = 0
            self.anim_timer += delta_time
            if self.anim_timer >= C.ATTACK_ANIMATION_SPEED:
                self.anim_timer = 0
                self.anim_index += 1
                if self.anim_index >= len(self.attack_frames):
                    self.state = "idle"
                    self.anim_index = 0
                    self.hit_enemies = set()
                    self.update_player_speed()
                    return
            self.texture = self.attack_frames[self.anim_index]
            self.update_attack_hitbox()
            return

        if not can_jump:
            new_state = "jump" if self.change_y > 0 else "fall"
        elif self.move_keys:
            new_state = "run"
        else:
            new_state = "idle"
        
        if new_state != self.state:
            self.state = new_state
            self.anim_timer = 0
            self.anim_index = 0
        
        if self.state == "idle":
            self.anim_timer += delta_time
            if self.anim_timer >= C.ANIMATION_SPEED:
                self.anim_timer = 0
                self.anim_index += 1
                if self.anim_index >= len(self.idle_frames_right):
                    self.anim_index -= len(self.idle_frames_right)
            self.texture = self.idle_frames[self.anim_index]

        elif self.state == "run":
            self.anim_timer += delta_time
            if self.anim_timer >= C.ANIMATION_SPEED:
                self.anim_timer = 0
                self.anim_index += 1
                if self.anim_index >= len(self.run_frames_right):
                    self.anim_index -= len(self.run_frames_right)
            self.texture = self.run_frames[self.anim_index]

        elif self.state == "jump":
            self.anim_timer += delta_time
            if self.anim_timer >= C.ANIMATION_SPEED:
                self.anim_timer = 0
                self.anim_index += 1
                if self.anim_index >= len(self.jump_frames_right):
                    self.anim_index = len(self.jump_frames_right) - 1
            self.texture = self.jump_frames[self.anim_index]

        elif self.state == "fall":
            self.anim_timer += delta_time
            if self.anim_timer >= C.ANIMATION_SPEED:
                self.anim_timer = 0
                self.anim_index += 1
                if self.anim_index >= len(self.fall_frames_right):
                    self.anim_index = len(self.fall_frames_right) - 1
            self.texture = self.fall_frames[self.anim_index]
        self.update_attack_hitbox()

    def on_key_press(self, key, can_jump):
        if self.state == "death":
            return
        if key in (arcade.key.LEFT, arcade.key.A):
            self.move_keys.append("left")
            self.update_player_speed()
        elif key in (arcade.key.RIGHT, arcade.key.D):
            self.move_keys.append("right")
            self.update_player_speed()
        elif key == arcade.key.K:
            self.start_dash(can_jump)
        elif key in (arcade.key.UP, arcade.key.SPACE):
            if self.knockback_timer > 0:
                return
            if self.state == "dash":
                return
            if self.state == "attack" and self.anim_index < 5:
                return
            if self.state == "attack":
                self.state = "idle"
                self.anim_index = 0
                self.anim_timer = 0
                self.hit_enemies = set()
                self.update_player_speed()

            self.jump_buffer_timer = C.JUMP_BUFFER_TIME
            self.jump_held = True
        elif key == arcade.key.J:
            self.start_attack(can_jump)

    def on_key_release(self, key):
        if key in (arcade.key.LEFT, arcade.key.A):
            if "left" in self.move_keys:
                self.move_keys.remove("left")
            self.update_player_speed()
        elif key in (arcade.key.RIGHT, arcade.key.D):
            if "right" in self.move_keys:
                self.move_keys.remove("right")
            self.update_player_speed()
        elif key in (arcade.key.UP, arcade.key.SPACE):
            self.jump_held = False
            if self.change_y > 0:
                self.change_y *= 0.5

    def on_mouse_press(self, button, can_jump):
        if self.state == "death":
            return
        if button == arcade.MOUSE_BUTTON_LEFT:
            self.start_attack(can_jump)
        elif button == arcade.MOUSE_BUTTON_RIGHT:
            self.start_dash(can_jump) 

    def update_player_speed(self):
        if self.state in ("attack", "death", "dash"):
            return
        if self.knockback_timer > 0:
            return
        if self.recoil_timer > 0:
            return    
        if not self.move_keys:
            self.change_x = 0
            return

        last_direction = self.move_keys[-1]
        if last_direction == "left":
            self.change_x = -C.PLAYER_MOVE_SPEED
            self.direction = "left"
        elif last_direction == "right":
            self.change_x = C.PLAYER_MOVE_SPEED
            self.direction = "right"

    def start_attack(self, can_jump):
        if self.state != "attack":
            self.state = "attack"
            self.anim_timer = 0
            self.anim_index = 0
            if can_jump:
                self.change_x = 0

    def update_attack_hitbox(self):
        if self.state == "attack" and 0 <= self.anim_index <= 4:
            offset_x = 45 if self.direction == "right" else -45
            self.attack_hitbox.center_x = self.center_x + offset_x
            self.attack_hitbox.center_y = self.center_y - 5
        else:
            self.attack_hitbox.center_x = 10000
            self.attack_hitbox.center_y = 10000

    def apply_attack_recoil(self):
        self.recoil_timer = 0.1
        self.change_x = -C.ATTACK_RECOIL_SPEED if self.direction == "right" else C.ATTACK_RECOIL_SPEED

    def start_dash(self, can_jump):
        if not self.abilities.get("dash", False):
            return
        if self.state in ("dash", "hurt", "death") or self.dash_cooldown_timer > 0:
            return
        if not can_jump and not self.can_air_dash:
            return

        self.hit_enemies = set()
        self.state = "dash"
        self.dash_timer = C.DASH_DURATION
        self.dash_cooldown_timer = C.DASH_COOLDOWN
        self.anim_timer = 0
        self.anim_index = 0

        if not can_jump:
            self.can_air_dash = False

        self.change_y = 0
        self.change_x = C.PLAYER_DASH_SPEED if self.direction == "right" else -C.PLAYER_DASH_SPEED

    def take_damage(self, source_x, damage=1):
        if self.invulnerable_timer > 0 or self.state == "death" or self.hp <= 0:
            return

        self.hp = max(0, self.hp - damage)
        self.invulnerable_timer = C.INVULNERABLE_TIME
        self.knockback_timer = C.KNOCKBACK_TIME
        self.anim_timer = 0
        self.anim_index = 0

        if self.hp <= 0:
            self.state = "death"
            self.change_x = 0
            self.hit_enemies = set()
            return

        self.state = "hurt"
        knockback_direction = -1 if source_x > self.center_x else 1
        self.change_x = knockback_direction * C.KNOCKBACK_SPEED_X
        self.change_y = C.KNOCKBACK_SPEED_Y