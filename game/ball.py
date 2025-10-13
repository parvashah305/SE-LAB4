import pygame
import random
import math

class Ball:
    def __init__(self, x, y, width, height, screen_width, screen_height, speed=6):
        self.original_x = x
        self.original_y = y
        self.width = width
        self.height = height
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.base_speed = speed
        self.reset(direction=random.choice([-1, 1]), init_speed=True)

    def rect(self):
        # Keep coordinates integer for collision checks
        return pygame.Rect(int(self.x), int(self.y), self.width, self.height)

    def reset(self, direction=1, init_speed=False):
        """Place ball back to center. direction=-1 means start left, 1 start right."""
        self.x = self.original_x - self.width // 2
        self.y = self.original_y - self.height // 2
        if init_speed:
            self.speed = self.base_speed
        # randomized start angles so it's not purely horizontal
        angle_deg = random.uniform(-30, 30)
        angle = math.radians(angle_deg)
        self.vx = direction * self.base_speed * math.cos(angle)
        self.vy = self.base_speed * math.sin(angle)

    def set_speed(self, new_speed):
        # scale velocities to keep direction while changing magnitude
        sign_x = 1 if self.vx >= 0 else -1
        sign_y = 1 if self.vy >= 0 else -1
        angle = math.atan2(abs(self.vy), abs(self.vx)) if (self.vx != 0 or self.vy != 0) else 0
        self.vx = sign_x * new_speed * math.cos(angle)
        self.vy = sign_y * new_speed * math.sin(angle)
        self.speed = new_speed

    def move_with_collision(self, paddles, wall_sound=None, paddle_sound=None, speed_increment=0.25):
        """
        Move the ball using small substeps to avoid tunneling through paddles.
        paddles: iterable of Paddle instances (player, ai)
        Returns 'left' if left side missed (ai scores), 'right' if right side missed (player scores), otherwise None.
        """
        # compute number of steps based on velocity magnitude (at least 1)
        mag = max(abs(self.vx), abs(self.vy))
        steps = int(math.ceil(mag))
        steps = max(1, steps)

        step_vx = self.vx / steps
        step_vy = self.vy / steps

        for _ in range(steps):
            self.x += step_vx
            self.y += step_vy

            # wall collision (top/bottom)
            if self.y <= 0:
                self.y = 0
                self.vy *= -1
                if wall_sound: wall_sound.play()
            elif self.y + self.height >= self.screen_height:
                self.y = self.screen_height - self.height
                self.vy *= -1
                if wall_sound: wall_sound.play()

            ball_rect = self.rect()

            # paddle collisions
            for p in paddles:
                if ball_rect.colliderect(p.rect()):
                    # Resolve overlap: push ball outside paddle depending on side
                    if p.x < self.screen_width / 2:
                        # left paddle
                        self.x = p.x + p.width
                        self.vx = abs(self.vx)
                    else:
                        # right paddle
                        self.x = p.x - self.width
                        self.vx = -abs(self.vx)

                    # add slight vertical velocity depending on where it hit paddle
                    paddle_center = p.y + p.height / 2
                    ball_center = self.y + self.height / 2
                    offset = (ball_center - paddle_center) / (p.height / 2)  # -1..1
                    max_deflection = math.radians(40)
                    angle = offset * max_deflection
                    speed = math.hypot(self.vx, self.vy) + speed_increment
                    self.vx = (abs(self.vx) if self.vx >= 0 else -abs(self.vx))  # preserve direction sign
                    # recompute vx, vy using polar coords
                    dir_sign = 1 if self.vx >= 0 else -1
                    self.vx = dir_sign * speed * math.cos(angle)
                    self.vy = speed * math.sin(angle)

                    # play sound
                    if paddle_sound: paddle_sound.play()
                    break  # no need to check other paddles on this micro-step

            # Check scoring (left or right out)
            if self.x <= -self.width:
                return 'left'  # ball went past left edge -> AI scores
            elif self.x >= self.screen_width:
                return 'right'  # ball went past right edge -> Player scores

        return None
