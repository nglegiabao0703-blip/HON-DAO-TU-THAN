"""Visual locomotion only; does not change Player movement or combat."""

CLIPS = (("walk", 8, 12, True), ("run", 8, 16, True), ("dash", 6, 24, False))


def load_movement_clips(animator):
    for state, count, fps, loop in CLIPS:
        animator.load_sheet(state, state + ".png", count, fps, loop=loop)


class AlexMovement:
    def __init__(self):
        self.moving_time = 0.0

    def choose(self, dt, moving, dashing):
        if dashing:
            self.moving_time = 0.0
            return "dash"
        if not moving:
            self.moving_time = 0.0
            return "idle"
        self.moving_time += dt
        return "walk" if self.moving_time < 0.35 else "run"

    def update(self, animator, dt, moving, dashing, facing, dash_facing):
        state = self.choose(dt, moving, dashing)
        animator.set_facing(dash_facing if dashing else facing)
        animator.play(state if state in animator.clips else "idle")
        animator.update(dt)
