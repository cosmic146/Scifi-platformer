import pygame
import random

class Alien(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((48, 48), pygame.SRCALPHA)
        # Alien body
        pygame.draw.ellipse(self.image, (180, 80, 255), (0, 8, 48, 32))
        pygame.draw.ellipse(self.image, (80, 0, 180), (8, 0, 32, 32))
        # Eyes
        pygame.draw.ellipse(self.image, (0, 255, 255), (12, 16, 8, 8))
        pygame.draw.ellipse(self.image, (0, 255, 255), (28, 16, 8, 8))
        # Antennae
        pygame.draw.line(self.image, (200, 200, 255), (24, 0), (24, 10), 2)
        pygame.draw.circle(self.image, (255, 255, 0), (24, 0), 4)
        self.rect = self.image.get_rect(center=(x, y))
        self.direction = random.choice([-1, 1])
        self.speed = random.randint(2, 4)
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
