import pygame
from player import Player, Laser
from my_platform import Platform
from enemy import Enemy

class Level2:
    def __init__(self, screen, level_number=2):
        self.screen = screen
        self.level_number = level_number
        self.completed = False
        self.player = Player(50, 720, cyber_suit=True, blaster_upgrade=True)
        self.heart_count = 3
        self.ammo_count = 15
        self.platforms = pygame.sprite.Group(
            Platform(0, 800, 1600, 20),
            Platform(200, 700, 200, 20),
            Platform(500, 600, 200, 20),
            Platform(900, 500, 200, 20),
            Platform(1300, 400, 200, 20),
            Platform(1100, 200, 200, 20),
            Platform(1450, 120, 120, 20)
        )
        self.lasers = pygame.sprite.Group()
        from enemy import Enemy
        from alien import Alien
        self.enemies = pygame.sprite.Group(
            Enemy(400, 770),
            Enemy(1100, 400),
            Enemy(1500, 300),
            Alien(600, 570),
            Alien(1200, 180)
        )
        self.bg_color = (30, 10, 60)
        self.dead = False
        self.immunity_timer = 0
        self.door = pygame.Rect(1530, 20, 50, 50)
        self.coin_count = 0
        self.hearts = [pygame.Rect(600, 570, 24, 24)]
        self.ammo = [pygame.Rect(1200, 180, 24, 24)]
        self.coins = [pygame.Rect(800, 480, 20, 20), pygame.Rect(1450, 100, 20, 20)]

    def handle_event(self, event):
        if self.dead:
            if event.type == pygame.KEYDOWN:
                self.heart_count = 3
                self.player.rect.topleft = (50, 720)
                self.dead = False
                self.immunity_timer = 300
        # Reload mechanic
        if event.type == pygame.KEYDOWN and self.ammo_count == 0:
            if event.key == pygame.K_r:
                self.ammo_count = 20

    def update(self):
        # Update immunity timer
        if self.immunity_timer > 0:
            self.immunity_timer -= 1
        if self.dead:
            return
        if self.immunity_timer == 0:
            for enemy in self.enemies:
                if self.player.rect.colliderect(enemy.rect):
                    self.heart_count -= 1
                    self.player.rect.topleft = (50, 720)
                    self.immunity_timer = 300
                    break
        if self.heart_count <= 0:
            self.dead = True
            return
        prev_laser_count = len(self.lasers)
        self.player.update(self.platforms, self.lasers, self.ammo_count)
        if len(self.lasers) > prev_laser_count:
            self.ammo_count -= 1
        self.lasers.update()
        self.enemies.update(self.platforms)
        for laser in self.lasers:
            hit = pygame.sprite.spritecollideany(laser, self.enemies)
            if hit:
                hit.kill()
                laser.kill()
        for heart in self.hearts[:]:
            if self.player.rect.colliderect(heart):
                self.hearts.remove(heart)
                self.heart_count += 1
        for ammo in self.ammo[:]:
            if self.player.rect.colliderect(ammo):
                self.ammo.remove(ammo)
                self.ammo_count += 3
        for coin in self.coins[:]:
            if self.player.rect.colliderect(coin):
                self.coins.remove(coin)
                self.coin_count += 1
        if self.player.rect.colliderect(self.door):
            self.completed = True

    def draw(self):
        # Background gradient
        for i in range(0, 900, 10):
            color = (30, 10 + i // 10, 60 + i // 20)
            pygame.draw.rect(self.screen, color, (0, i, 1600, 10))
        # Stars
        for x in range(0, 1600, 80):
            for y in range(0, 900, 120):
                pygame.draw.circle(self.screen, (255, 255, 255), (x + (y % 60), y + (x % 40)), 2)
        self.platforms.draw(self.screen)
        self.enemies.draw(self.screen)
        self.lasers.draw(self.screen)
        # Draw collectibles
        for heart in self.hearts:
            pygame.draw.ellipse(self.screen, (255, 0, 100), heart)
            pygame.draw.ellipse(self.screen, (255, 0, 100), heart.move(8, 0))
            pygame.draw.polygon(self.screen, (255, 0, 100), [heart.topleft, heart.topright, heart.midbottom])
        for ammo in self.ammo:
            pygame.draw.rect(self.screen, (200, 200, 0), ammo)
            pygame.draw.rect(self.screen, (255, 255, 255), ammo.inflate(-10, -10))
        for coin in self.coins:
            pygame.draw.ellipse(self.screen, (255, 215, 0), coin)
            pygame.draw.ellipse(self.screen, (255, 255, 255), coin.inflate(-10, -10))
        # Draw portal/door
        pygame.draw.ellipse(self.screen, (0, 255, 255), self.door)
        pygame.draw.ellipse(self.screen, (255, 255, 255), self.door, 4)
        font = pygame.font.SysFont(None, 28)
        portal_text = font.render("EXIT", True, (0, 0, 0))
        self.screen.blit(portal_text, (self.door.x + 5, self.door.y + 15))
        self.screen.blit(self.player.image, self.player.rect)
        # Draw counters
        font2 = pygame.font.SysFont(None, 36)
        heart_text = font2.render(f"Hearts: {self.heart_count}", True, (255, 0, 100))
        ammo_text = font2.render(f"Ammo: {self.ammo_count}", True, (200, 200, 0))
        coin_text = font2.render(f"Coins: {self.coin_count}", True, (255, 215, 0))
        level_text = font2.render(f"Level: {self.level_number}", True, (0, 255, 255))
        self.screen.blit(heart_text, (20, 20))
        self.screen.blit(ammo_text, (20, 60))
        self.screen.blit(coin_text, (20, 100))
        self.screen.blit(level_text, (20, 140))
        # Draw immunity indicator
        if self.immunity_timer > 0 and not self.dead:
            font_big = pygame.font.SysFont(None, 48)
            imm_text = font_big.render("IMMUNE", True, (0, 255, 255))
            self.screen.blit(imm_text, (self.player.rect.x - 10, self.player.rect.y - 40))
        # Death screen
        if self.dead:
            font_big = pygame.font.SysFont(None, 48)
            death_text = font_big.render("You Died! Press any key to respawn", True, (255, 0, 0))
            self.screen.blit(death_text, (500, 400))
