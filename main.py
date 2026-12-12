import arcade
SCREEN_WIDTH = 1500
SCREEN_HEIGHT = 800
SCREEN_TITLE = "Game"
GRAVITY = 0.7
PLAYER_MOVE_SPEED = 5
PLAYER_JUMP_SPEED = 17
COYOTE_TIME = 0.1
ANIMATION_SPEED = 0.12


def load_animation_frames(folder_path, prefix, count, trim_right=0):
    right_frames = []
    for i in range(1, count + 1):
        tex = arcade.load_texture(f"{folder_path}/{prefix}_{i}.png")
        if trim_right > 0:
            tex = tex.crop(0, 0, tex.width - trim_right, tex.height)
        right_frames.append(tex)
    left_frames = [tex.flip_left_right() for tex in right_frames]
    return right_frames, left_frames


class Game(arcade.Window):
    def __init__(self, width, height, title):
        super().__init__(width, height, title, resizable=False)
        self.background_color = arcade.color.TEA_GREEN

    def setup(self):
        self.move_keys = []
        self.state = "idle"
        self.direction = "right"
        self.idle_index = 0
        self.run_index = 0
        self.coyote_timer = COYOTE_TIME
        self.anim_timer = 0
        self.idle_frames_right, self.idle_frames_left = load_animation_frames("resources/Warrior/Individual Sprite/Idle", "Warrior_Idle", 6, trim_right=12)
        self.idle_frames = self.idle_frames_right
        self.run_frames_right, self.run_frames_left = load_animation_frames("resources/Warrior/Individual Sprite/Run", "Warrior_Run", 8, trim_right=12)
        self.run_frames = self.run_frames_right
        self.player = arcade.Sprite(self.idle_frames[0], scale=2)
        self.player.center_x = 100
        self.player.center_y = 200
        self.player.hit_box = arcade.hitbox.RotatableHitBox(
            points=[
                (-8, -22),
                (8, -22),
                (8, 14),
                (-8, 14)
            ],
            position=self.player.position,
            scale = self.player.scale
        )
        self.player_list = arcade.SpriteList()
        self.player_list.append(self.player)
        self.wall_list = arcade.SpriteList(use_spatial_hash=True)
        for x in range(-500, 1700, 50):
            wall = arcade.Sprite("resources/apple.png", scale=1.0)
            wall.center_x = x
            wall.center_y = 32
            self.wall_list.append(wall)
        self.physics_engine = arcade.PhysicsEnginePlatformer(self.player, walls=self.wall_list, gravity_constant=GRAVITY)

    def on_draw(self):
        self.clear()
        self.player_list.draw(pixelated=True)
        self.player_list.draw_hit_boxes()
        self.wall_list.draw()
        self.wall_list.draw_hit_boxes()

    def on_update(self, delta_time):
        self.physics_engine.update()

        if self.physics_engine.can_jump():
            self.coyote_timer = COYOTE_TIME
        else:
            self.coyote_timer -= delta_time
        
        new_state = "run" if self.move_keys else "idle"
        if new_state != self.state:
            self.state = new_state
            self.anim_timer = 0
            self.idle_index = 0
            self.run_index = 0
        
        if self.direction == "right":
            self.idle_frames = self.idle_frames_right
            self.run_frames = self.run_frames_right
        else:
            self.idle_frames = self.idle_frames_left
            self.run_frames = self.run_frames_left
        if self.state == "idle":
            self.anim_timer += delta_time
            if self.anim_timer >= ANIMATION_SPEED:
                self.anim_timer = 0
                self.idle_index += 1
                if self.idle_index >= len(self.idle_frames_right):
                    self.idle_index -= len(self.idle_frames_right)
            self.player.texture = self.idle_frames[self.idle_index]
        elif self.state == "run":
            self.anim_timer += delta_time
            if self.anim_timer >= ANIMATION_SPEED:
                self.anim_timer = 0
                self.run_index += 1
                if self.run_index >= len(self.run_frames_right):
                    self.run_index -= len(self.run_frames_right)
            self.player.texture = self.run_frames[self.run_index]

    def on_key_press(self, key, modifiers):
        if key in (arcade.key.LEFT, arcade.key.A):
            self.move_keys.append("left")
            self.update_player_speed()
        elif key in (arcade.key.RIGHT, arcade.key.D):
            self.move_keys.append("right")
            self.update_player_speed()
        elif key in (arcade.key.UP, arcade.key.SPACE):
            if self.physics_engine.can_jump() or self.coyote_timer > 0:
                self.coyote_timer = 0
                self.player.change_y = PLAYER_JUMP_SPEED

    def on_key_release(self, key, modifiers):
        if key in (arcade.key.LEFT, arcade.key.A):
            if "left" in self.move_keys:
                self.move_keys.remove("left")
            self.update_player_speed()
        elif key in (arcade.key.RIGHT, arcade.key.D):
            if "right" in self.move_keys:
                self.move_keys.remove("right")
            self.update_player_speed()
        elif key in (arcade.key.UP, arcade.key.SPACE):
            if self.player.change_y > 0:
                self.player.change_y *= 0.5

    def update_player_speed(self):
        if not self.move_keys:
            self.player.change_x = 0
            return

        last_direction = self.move_keys[-1]
        if last_direction == "left":
            self.player.change_x = -PLAYER_MOVE_SPEED
            self.direction = "left"
        elif last_direction == "right":
            self.player.change_x = PLAYER_MOVE_SPEED
            self.direction = "right"

def main():
    game = Game(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
    game.setup()
    arcade.run()

if __name__ == "__main__":
    main()