import arcade

def load_animation_frames(folder_path, prefix, count, trim_right=0):
    orig_frames = []
    for i in range(1, count + 1):
        tex = arcade.load_texture(f"{folder_path}/{prefix}_{i}.png")
        if trim_right > 0:
            tex = tex.crop(0, 0, tex.width - trim_right, tex.height)
        orig_frames.append(tex)
    rev_frames = [tex.flip_left_right() for tex in orig_frames]
    return orig_frames, rev_frames