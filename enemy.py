import pygame
import random

class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((48, 48), pygame.SRCALPHA)
        # Monster body
        pygame.draw.ellipse(self.image, (80, 255, 80), (0, 8, 48, 32))
        pygame.draw.ellipse(self.image, (0, 180, 0), (8, 0, 32, 32))
        # Eyes
        pygame.draw.ellipse(self.image, (255, 0, 0), (12, 16, 8, 8))
        pygame.draw.ellipse(self.image, (255, 0, 0), (28, 16, 8, 8))
        # Teeth
        for i in range(12, 36, 6):
            pygame.draw.rect(self.image, (255, 255, 255), (i, 36, 4, 8))
        self.rect = self.image.get_rect(center=(x, y))
        self.direction = random.choice([-1, 1])
        self.speed = random.randint(2, 3)
        self.vel_y = 0
        self.on_ground = False

    def update(self, platforms):
        # Gravity
        self.vel_y += 0.5
        if self.vel_y > 8:
            self.vel_y = 8
        self.rect.y += int(self.vel_y)
        self.on_ground = False
        for platform in platforms:
            if self.rect.colliderect(platform.rect):
                if self.vel_y > 0:
                    self.rect.bottom = platform.rect.top
                    self.vel_y = 0
                    self.on_ground = True
        # Only move if on ground
        if self.on_ground:
            self.rect.x += self.direction * self.speed
            # Reverse direction on edge or collision
            if self.rect.left < 0 or self.rect.right > 1600:
                self.direction *= -1
            for platform in platforms:
                if self.rect.colliderect(platform.rect):
                    if self.direction > 0:
                        self.rect.right = platform.rect.left
                    else:
                        self.rect.left = platform.rect.right
                    self.direction *= -1
