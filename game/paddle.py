import pygame

class Paddle:
    def __init__(self, x, y, width, height, speed=7):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.speed = speed

    def rect(self):
        return pygame.Rect(int(self.x), int(self.y), self.width, self.height)

    def move(self, dy, screen_height):
        self.y += dy
        # clamp to screen
        self.y = max(0, min(self.y, screen_height - self.height))

    def auto_track(self, ball, screen_height):
        # Simple AI that tracks ball center with a small deadzone for smoother play
        paddle_center = self.y + self.height / 2
        ball_center = ball.y + ball.height / 2
        deadzone = 8
        if ball_center < paddle_center - deadzone:
            self.move(-self.speed, screen_height)
        elif ball_center > paddle_center + deadzone:
            self.move(self.speed, screen_height)
