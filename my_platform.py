import pygame

class Platform(pygame.sprite.Sprite):
    def __init__(self, x, y, w, h):
        super().__init__()
        self.image = pygame.Surface((w, h), pygame.SRCALPHA)
        # Main platform body
        pygame.draw.rect(self.image, (60, 60, 180), (0, 0, w, h))
        # Sci-fi stripes
        for i in range(0, w, 20):
            pygame.draw.rect(self.image, (0, 255, 255, 120), (i, 0, 10, h//3))
        # Platform glow
        pygame.draw.rect(self.image, (0, 255, 255, 60), (0, h-6, w, 6))
        self.rect = self.image.get_rect(topleft=(x, y))
