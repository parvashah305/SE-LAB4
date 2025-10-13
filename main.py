import pygame
import sys
from game.game_engine import GameEngine

def main():
    pygame.init()
    pygame.font.init()

    WIDTH, HEIGHT = 900, 500
    SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Ping Pong - Pygame Version")

    clock = pygame.time.Clock()
    FPS = 60

    engine = GameEngine(WIDTH, HEIGHT, winning_score=5)

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        engine.handle_input()
        engine.update()

        # render
        SCREEN.fill((0, 0, 0))
        engine.render(SCREEN)
        pygame.display.flip()

        # check game over after rendering so players see final state
        if engine.check_game_over(SCREEN):
            # when check_game_over returns True, it already showed the menu and either reset or exited
            pass

        clock.tick(FPS)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
