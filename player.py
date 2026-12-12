import arcade
import constants as C


def load_animation_frames(folder_path, prefix, count, trim_right=0):
    right_frames = []
    for i in range(1, count + 1):
        tex = arcade.load_texture(f"{folder_path}/{prefix}_{i}.png")
        if trim_right > 0:
            tex = tex.crop(0, 0, tex.width - trim_right, tex.height)
        right_frames.append(tex)
    left_frames = [tex.flip_left_right() for tex in right_frames]
    return right_frames, left_frames


class Player(arcade.Sprite):
    def __init__(self):
        self.idle_frames_right, self.idle_frames_left = load_animation_frames("resources/Warrior/Individual Sprite/Idle", "Warrior_Idle", 6, trim_right=12)
        self.idle_frames = self.idle_frames_right
        self.run_frames_right, self.run_frames_left = load_animation_frames("resources/Warrior/Individual Sprite/Run", "Warrior_Run", 8, trim_right=12)
        self.run_frames = self.run_frames_right
        super().__init__(self.idle_frames[0], scale=2)
        self.hit_box = arcade.hitbox.RotatableHitBox(
            points=[
                (-8, -22),
                (8, -22),
                (8, 14),
                (-8, 14)
            ],
            position=self.position,
            scale = self.scale
        )

        self.move_keys = []
        self.state = "idle"
        self.direction = "right"
        self.anim_index = 0
        self.anim_timer = 0
        self.coyote_timer = C.COYOTE_TIME

        self.abilities = {

        }

    def update_player(self, delta_time, can_jump):
        if can_jump:
            self.coyote_timer = C.COYOTE_TIME
        else:
            self.coyote_timer -= delta_time
        
        new_state = "run" if self.move_keys else "idle"
        if new_state != self.state:
            self.state = new_state
            self.anim_timer = 0
            self.anim_index = 0
        
        if self.direction == "right":
            self.idle_frames = self.idle_frames_right
            self.run_frames = self.run_frames_right
        else:
            self.idle_frames = self.idle_frames_left
            self.run_frames = self.run_frames_left
        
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

    def on_key_press(self, key, can_jump):
        if key in (arcade.key.LEFT, arcade.key.A):
            self.move_keys.append("left")
            self.update_player_speed()
        elif key in (arcade.key.RIGHT, arcade.key.D):
            self.move_keys.append("right")
            self.update_player_speed()
        elif key in (arcade.key.UP, arcade.key.SPACE):
            if can_jump or self.coyote_timer > 0:
                self.coyote_timer = 0
                self.change_y = C.PLAYER_JUMP_SPEED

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
            if self.change_y > 0:
                self.change_y *= 0.5

    def update_player_speed(self):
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