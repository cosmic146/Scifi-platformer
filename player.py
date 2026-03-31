import pygame

class Player(pygame.sprite.Sprite):
    def __init__(self, x, y, cyber_suit=False, blaster_upgrade=False):
        super().__init__()
        self.cyber_suit = cyber_suit
        self.blaster_upgrade = blaster_upgrade
        self.base_image = pygame.Surface((40, 60), pygame.SRCALPHA)
        if self.cyber_suit:
            # Draw cyber suit (blue/gray, glowing)
            pygame.draw.rect(self.base_image, (60, 180, 255), (15, 20, 10, 30))  # torso
            pygame.draw.rect(self.base_image, (60, 180, 255), (10, 50, 8, 18))   # left leg
            pygame.draw.rect(self.base_image, (60, 180, 255), (22, 50, 8, 18))   # right leg
            pygame.draw.rect(self.base_image, (120, 220, 255), (7, 25, 8, 18))   # left arm
            pygame.draw.rect(self.base_image, (120, 220, 255), (25, 25, 8, 18))  # right arm
            pygame.draw.ellipse(self.base_image, (180, 220, 255), (10, 0, 20, 20)) # helmet
            # Visor
            pygame.draw.rect(self.base_image, (0, 255, 255), (15, 8, 10, 6))
        else:
            # Human-like body
            pygame.draw.rect(self.base_image, (220, 180, 120), (15, 20, 10, 30))  # torso
            pygame.draw.rect(self.base_image, (220, 180, 120), (10, 50, 8, 18))   # left leg
            pygame.draw.rect(self.base_image, (220, 180, 120), (22, 50, 8, 18))   # right leg
            pygame.draw.rect(self.base_image, (220, 180, 120), (7, 25, 8, 18))    # left arm
            pygame.draw.rect(self.base_image, (220, 180, 120), (25, 25, 8, 18))   # right arm
            pygame.draw.ellipse(self.base_image, (255, 220, 180), (10, 0, 20, 20)) # head
            # Eyes
            pygame.draw.ellipse(self.base_image, (0, 0, 0), (16, 8, 3, 3))
            pygame.draw.ellipse(self.base_image, (0, 0, 0), (21, 8, 3, 3))
        self.image = self.base_image.copy()
        self.direction = 1  # 1: right, -1: left
        self.update_gun()
        self.rect = self.image.get_rect(topleft=(x, y))
        self.vel_y = 0
        self.on_ground = False
        self.laser_cooldown = 0

    def update_gun(self):
        self.image = self.base_image.copy()
        if self.blaster_upgrade:
            gun_color = (0, 255, 255)
            tip_color = (255, 255, 0)
            gun_len = 20
        else:
            gun_color = (255, 0, 0)
            tip_color = (200, 200, 200)
            gun_len = 12
        if self.direction == 1:
            # Gun right
            pygame.draw.rect(self.image, gun_color, (28, 32, gun_len, 6))
            pygame.draw.rect(self.image, tip_color, (28 + gun_len - 4, 33, 4, 4))
        else:
            # Gun left
            pygame.draw.rect(self.image, gun_color, (0, 32, gun_len, 6))
            pygame.draw.rect(self.image, tip_color, (0, 33, 4, 4))

    def update(self, platforms, lasers, ammo_count):
        keys = pygame.key.get_pressed()
        dx = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx = -5
            if self.direction != -1:
                self.direction = -1
                self.update_gun()
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx = 5
            if self.direction != 1:
                self.direction = 1
                self.update_gun()

        # Horizontal movement and collision
        self.rect.x += dx
        for platform in platforms:
            if self.rect.colliderect(platform.rect):
                if dx > 0:
                    self.rect.right = platform.rect.left
                elif dx < 0:
                    self.rect.left = platform.rect.right

        # Flight (cyber suit)
        if self.cyber_suit:
            fly_speed = 7
            if keys[pygame.K_UP] or keys[pygame.K_w]:
                self.vel_y = -fly_speed
            elif keys[pygame.K_DOWN] or keys[pygame.K_s]:
                self.vel_y = fly_speed
            else:
                self.vel_y = 0
        else:
            # Gravity
            self.vel_y += 0.5
            if self.vel_y > 10:
                self.vel_y = 10
        self.rect.y += int(self.vel_y)

        # Vertical collision
        self.on_ground = False
        for platform in platforms:
            if self.rect.colliderect(platform.rect):
                if self.vel_y > 0:
                    self.rect.bottom = platform.rect.top
                    self.vel_y = 0
                    self.on_ground = True
                elif self.vel_y < 0:
                    self.rect.top = platform.rect.bottom
                    self.vel_y = 0

        # Prevent going out of bounds
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > 1600:
            self.rect.right = 1600
        if self.rect.top < 0:
            self.rect.top = 0
        if self.rect.bottom > 900:
            self.rect.bottom = 900
            self.on_ground = True

        # Jump (only if not flying)
        if not self.cyber_suit:
            if (keys[pygame.K_UP] or keys[pygame.K_w]) and self.on_ground:
                self.vel_y = -15

        # Laser gun (only shoot if ammo > 0)
        if keys[pygame.K_SPACE] and self.laser_cooldown == 0 and ammo_count > 0:
            if self.blaster_upgrade:
                lasers.add(Laser(self.rect.centerx + self.direction * 20, self.rect.centery, self.direction, upgraded=True))
                self.laser_cooldown = 7
            else:
                lasers.add(Laser(self.rect.centerx + self.direction * 20, self.rect.centery, self.direction))
                self.laser_cooldown = 15
            # Ammo decrement is handled in the level logic
        if self.laser_cooldown > 0:
            self.laser_cooldown -= 1

class Laser(pygame.sprite.Sprite):
    def __init__(self, x, y, direction, upgraded=False):
        super().__init__()
        if upgraded:
            self.image = pygame.Surface((36, 8))
            self.image.fill((0, 255, 255))
            pygame.draw.rect(self.image, (255, 255, 0), (32, 2, 4, 4))
            self.speed = 20
        else:
            self.image = pygame.Surface((20, 4))
            self.image.fill((255, 0, 0))
            self.speed = 12
        self.rect = self.image.get_rect(center=(x, y))
        self.direction = direction

    def update(self):
        self.rect.x += self.speed * self.direction
        if self.rect.right < 0 or self.rect.left > 1600:
            self.kill()
