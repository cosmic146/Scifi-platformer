import pygame
import sys
from levels.level1 import Level1
from levels.level2 import Level2
from levels.level3 import Level3
from levels.endless_level import EndlessLevel

# Game settings
SCREEN_WIDTH = 1600
SCREEN_HEIGHT = 900
FPS = 60



def make_level(level_class, screen, level_number):
    return level_class(screen, level_number)

LEVELS = [Level1, Level2, Level3]


def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Sci-Fi Platformer")
    clock = pygame.time.Clock()

    current_level_idx = 0
    level = make_level(LEVELS[current_level_idx], screen, current_level_idx + 1)

    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            level.handle_event(event)

        level.update()
        level.draw()
        pygame.display.flip()
        clock.tick(FPS)

        if level.completed:
            current_level_idx += 1
            # Endless tower: generate new levels if needed
            if current_level_idx >= len(LEVELS):
                LEVELS.append(EndlessLevel)
            level = make_level(LEVELS[current_level_idx], screen, current_level_idx + 1)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
