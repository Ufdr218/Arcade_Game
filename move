import arcade
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 800
SCREEN_TITLE = "Arcade"
GRAVITY = 1800
class MyGame(arcade.Window):
    def init(self, width, height, title):
        super().init(width, height, title)
        arcade.set_background_color(arcade.color.BLACK)
        self.setup()

    def setup(self):
        self.hero_x = SCREEN_WIDTH // 2
        self.hero_y = SCREEN_HEIGHT // 2
        self.hero_speed = 400
        #self.hero_speed_y = 400
        #self.hero_speed_y_moment = 0
        #self.jump_count = 2
        #self.jump_time = 0
        self.pull = 30
        self.pull_time = 0
        right_move_time, left_move_time = 0, 0
        self.keys_pressed = set()
        self.boost = [right_move_time, left_move_time]
        self.flag_right = 1
        self.dxpull = 0


    def on_key_press(self, key, modifiers):
        self.keys_pressed.add(key)
        # if (key == arcade.key.W or key == arcade.key.UP) and self.jump_count > 0:
        #     self.hero_speed_y_moment = self.hero_speed_y
        #     self.jump_time = 0
        #     self.jump_count -= 1
        if key == arcade.key.D or key == arcade.key.RIGHT:
            if arcade.key.A in self.keys_pressed:
                self.keys_pressed.remove(arcade.key.A)
            if arcade.key.LEFT in self.keys_pressed:
                self.keys_pressed.remove(arcade.key.LEFT)
            self.flag_right = 1
        if key == arcade.key.A or key == arcade.key.LEFT:
            if arcade.key.D in self.keys_pressed:
                self.keys_pressed.remove(arcade.key.D)
            if arcade.key.RIGHT in self.keys_pressed:
                self.keys_pressed.remove(arcade.key.RIGHT)
            self.flag_right = -1
        if key == arcade.key.E:
            self.pull_time += 0.01
            self.dxpull = self.pull * self.flag_right



    def on_key_release(self, key, modifiers):
        if key in self.keys_pressed:
            self.keys_pressed.remove(key)


    def on_update(self, delta_time):
        dx = 0
        # dy = 0
        if arcade.key.LEFT in self.keys_pressed or arcade.key.A in self.keys_pressed:
            if self.boost[1] < 0.2:
                self.boost[1] += delta_time
                boost = self.boost[1] * 3
            else:
                boost = 1
            self.boost[0] = 0
            dx = -self.hero_speed * delta_time * boost
        if arcade.key.RIGHT in self.keys_pressed or arcade.key.D in self.keys_pressed:
            if self.boost[0] < 0.2:
                self.boost[0] += delta_time
                boost = self.boost[0] * 3
            else:
                boost = 1
            self.boost[1] = 0
            dx = self.hero_speed * delta_time * boost
        if dx == 0:
            self.boost[1] = 0
            self.boost[0] = 0

        # if arcade.key.UP in self.keys_pressed or arcade.key.W in self.keys_pressed:
        #     self.jump_time += delta_time
        #     if self.jump_time < 0.2:
        #         self.hero_speed_y_moment += self.hero_speed_y * (1 - self.jump_time) / 10
        #         print(delta_time)
        if self.pull_time > 0 and self.pull_time < 0.1:
            self.dxpull -= delta_time * self.pull * self.flag_right
            self.pull_time += delta_time
        else:
            self.dxpull = 0
            self.pull_time = 0
        if self.dxpull != 0:
            self.hero_x += self.dxpull
        else:
            self.hero_x += dx
        # self.hero_y = self.hero_y + self.hero_speed_y_moment * delta_time - GRAVITY * delta_time ** 2 / 2
        # self.hero_speed_y_moment -= GRAVITY * delta_time
        if self.hero_y <= 20:
            self.hero_y = 20
            # self.hero_speed_y_moment = 0
            # self.jump_count = 2


    def on_draw(self):
        self.clear()
        arcade.draw_circle_filled(self.hero_x, self.hero_y, 20, arcade.color.BLUE_YONDER)

def setup_game(width=800, height=600, title="Cross"):
    game = MyGame(width, height, title)
    return game


def main():
    setup_game(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
    arcade.run()


if name == "main":
    main()
