import pygame
import os
from .paddle import Paddle
from .ball import Ball
import random

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

class GameEngine:
    def __init__(self, width, height, winning_score=5):
        self.width = width
        self.height = height
        self.paddle_width = 12
        self.paddle_height = 100

        # Player (left) and AI (right)
        self.player = Paddle(10, height // 2 - self.paddle_height // 2,
                             self.paddle_width, self.paddle_height, speed=8)
        self.ai = Paddle(width - 10 - self.paddle_width, height // 2 - self.paddle_height // 2,
                         self.paddle_width, self.paddle_height, speed=6)

        # Ball setup
        self.ball = Ball(width // 2, height // 2, 12, 12, width, height, speed=6)

        # Scores
        self.player_score = 0
        self.ai_score = 0
        self.winning_score = winning_score

        # Fonts
        self.score_font = pygame.font.SysFont("Arial", 36)
        self.info_font = pygame.font.SysFont("Arial", 24)

        # Initialize and load sound
        try:
            pygame.mixer.init()
        except Exception:
            pass  # Ignore mixer errors on some systems

        sound_path = os.path.join("sounds", "418556__14fpanskabubik_lukas__ping-pong-hit.wav")
        self.hit_sound = pygame.mixer.Sound(sound_path) if os.path.exists(sound_path) else None

    def handle_input(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_w]:
            self.player.move(-self.player.speed, self.height)
        if keys[pygame.K_s]:
            self.player.move(self.player.speed, self.height)

    def update(self):
        """Update game state, collisions, scoring, and AI."""
        result = self.ball.move_with_collision(
            paddles=[self.player, self.ai],
            paddle_sound=self.hit_sound,
            wall_sound=self.hit_sound,
            speed_increment=0.25
        )

        if result == 'left':
            self.ai_score += 1
            if self.hit_sound:
                self.hit_sound.play()
            self.ball.reset(direction=1, init_speed=False)
            self.ball.set_speed(min(self.ball.speed + 0.4, 12))

        elif result == 'right':
            self.player_score += 1
            if self.hit_sound:
                self.hit_sound.play()
            self.ball.reset(direction=-1, init_speed=False)
            self.ball.set_speed(min(self.ball.speed + 0.4, 12))

        # AI follows the ball
        self.ai.auto_track(self.ball, self.height)

    def reset_game(self):
        """Resets game to initial state."""
        self.player_score = 0
        self.ai_score = 0
        self.ball.reset(direction=random.choice([-1, 1]), init_speed=True)
        self.ball.set_speed(self.ball.base_speed)

    def check_game_over(self, screen):
        """Show game over screen if someone wins."""
        if self.player_score >= self.winning_score or self.ai_score >= self.winning_score:
            winner_text = "Player Wins!" if self.player_score > self.ai_score else "AI Wins!"
            self.show_game_over_screen(screen, winner_text)
            return True
        return False

    def show_game_over_screen(self, screen, winner_text):
        """Display replay/exit options after game ends."""
        clock = pygame.time.Clock()
        running = True

        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    raise SystemExit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        raise SystemExit()
                    if event.key == pygame.K_3:
                        self.winning_score = 2
                        self.reset_game()
                        running = False
                    elif event.key == pygame.K_5:
                        self.winning_score = 3
                        self.reset_game()
                        running = False
                    elif event.key == pygame.K_7:
                        self.winning_score = 4
                        self.reset_game()
                        running = False

            screen.fill(BLACK)
            title = self.score_font.render(winner_text, True, WHITE)
            opt1 = self.info_font.render("Press 3 for Best of 3", True, WHITE)
            opt2 = self.info_font.render("Press 5 for Best of 5", True, WHITE)
            opt3 = self.info_font.render("Press 7 for Best of 7", True, WHITE)
            opt4 = self.info_font.render("Press ESC to Exit", True, WHITE)

            screen.blit(title, (self.width // 2 - title.get_width() // 2, self.height // 4))
            screen.blit(opt1, (self.width // 2 - opt1.get_width() // 2, self.height // 2 - 40))
            screen.blit(opt2, (self.width // 2 - opt2.get_width() // 2, self.height // 2))
            screen.blit(opt3, (self.width // 2 - opt3.get_width() // 2, self.height // 2 + 40))
            screen.blit(opt4, (self.width // 2 - opt4.get_width() // 2, self.height // 2 + 100))

            pygame.display.flip()
            clock.tick(30)

    def render(self, screen):
        """Render paddles, ball, and scores."""
        pygame.draw.aaline(screen, WHITE, (self.width // 2, 0), (self.width // 2, self.height))
        pygame.draw.rect(screen, WHITE, self.player.rect())
        pygame.draw.rect(screen, WHITE, self.ai.rect())
        pygame.draw.ellipse(screen, WHITE, self.ball.rect())

        player_text = self.score_font.render(str(self.player_score), True, WHITE)
        ai_text = self.score_font.render(str(self.ai_score), True, WHITE)
        screen.blit(player_text, (self.width // 4 - player_text.get_width() // 2, 20))
        screen.blit(ai_text, (self.width * 3 // 4 - ai_text.get_width() // 2, 20))
