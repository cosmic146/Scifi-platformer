import pygame
from player import Player, Laser
from my_platform import Platform
from enemy import Enemy
from alien import Alien
import random

POWERS = [
    'cannon',      # Big bullets
    'flight',      # Flight suit
    'super_suit',  # Lots of health
]

class EndlessLevel:
    def __init__(self, screen, level_number):
        self.screen = screen
        self.level_number = level_number
        self.completed = False
        # Power rotation
        self.power = POWERS[(level_number - 1) % len(POWERS)]
        # Player powers
        cyber_suit = self.power == 'flight'
        blaster_upgrade = self.power == 'cannon'
        extra_health = self.power == 'super_suit'
        self.player = Player(100, 720, cyber_suit=cyber_suit, blaster_upgrade=blaster_upgrade)
        self.heart_count = 3 if not extra_health else 8
        self.ammo_count = 20
        # Platform layout: staircase if not flight, random if flight
        if cyber_suit:
            self.platforms = pygame.sprite.Group(
                Platform(0, 800, 1600, 20),
                *[Platform(random.randint(100, 1400), 700 - i * 100, random.randint(120, 300), 20) for i in range(7)]
            )
        else:
            # Staircase path to the door
            stairs = [Platform(0, 800, 1600, 20)]
            step_x, step_y = 200, 700
            for i in range(7):
                stairs.append(Platform(step_x, step_y, 200, 20))
                step_x += 180
                step_y -= 90
            self.platforms = pygame.sprite.Group(*stairs)
        self.lasers = pygame.sprite.Group()
        # Random enemies
        self.enemies = pygame.sprite.Group(
            *[random.choice([Enemy(random.randint(200, 1400), random.randint(100, 800)),
                             Alien(random.randint(200, 1400), random.randint(100, 800))]) for _ in range(4 + level_number // 2)]
        )
        self.bg_color = (30 + (level_number * 10) % 100, 10 + (level_number * 7) % 80, 60 + (level_number * 13) % 120)
        self.dead = False
        self.immunity_timer = 0
        self.door = pygame.Rect(1500, 60, 40, 60)
        self.coin_count = 0
        self.hearts = [pygame.Rect(random.randint(200, 1400), random.randint(100, 700), 24, 24) for _ in range(1 + level_number // 3)]
        self.ammo = [pygame.Rect(random.randint(200, 1400), random.randint(100, 700), 24, 24) for _ in range(1 + level_number // 4)]
        self.coins = [pygame.Rect(random.randint(200, 1400), random.randint(100, 700), 20, 20) for _ in range(2 + level_number // 2)]

    def handle_event(self, event):
        if self.dead:
            if event.type == pygame.KEYDOWN:
                self.heart_count = 3 if self.power != 'super_suit' else 8
                self.player.rect.topleft = (100, 720)
                self.dead = False
                self.immunity_timer = 300
        if event.type == pygame.KEYDOWN and self.ammo_count == 0:
            if event.key == pygame.K_r:
                self.ammo_count = 20

    def update(self):
        if self.immunity_timer > 0:
            self.immunity_timer -= 1
        if self.dead:
            return
        if self.immunity_timer == 0:
            for enemy in self.enemies:
                if self.player.rect.colliderect(enemy.rect):
                    self.heart_count -= 1
                    self.player.rect.topleft = (100, 720)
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
        self.screen.fill(self.bg_color)
        self.platforms.draw(self.screen)
        self.enemies.draw(self.screen)
        self.lasers.draw(self.screen)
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
        pygame.draw.rect(self.screen, (30, 200, 255), self.door)
        pygame.draw.rect(self.screen, (255, 255, 255), self.door, 4)
        font = pygame.font.SysFont(None, 28)
        door_text = font.render("NEXT", True, (255, 255, 255))
        self.screen.blit(door_text, (self.door.x - 10, self.door.y - 30))
        self.screen.blit(self.player.image, self.player.rect)
        font2 = pygame.font.SysFont(None, 36)
        heart_text = font2.render(f"Hearts: {self.heart_count}", True, (255, 0, 100))
        ammo_text = font2.render(f"Ammo: {self.ammo_count}", True, (200, 200, 0))
        coin_text = font2.render(f"Coins: {self.coin_count}", True, (255, 215, 0))
        level_text = font2.render(f"Level: {self.level_number}", True, (0, 255, 255))
        power_text = font2.render(f"Power: {self.power.replace('_', ' ').title()}", True, (255, 255, 0))
        self.screen.blit(heart_text, (20, 20))
        self.screen.blit(ammo_text, (20, 60))
        self.screen.blit(coin_text, (20, 100))
        self.screen.blit(level_text, (20, 140))
        self.screen.blit(power_text, (20, 180))
        if self.immunity_timer > 0 and not self.dead:
            font_big = pygame.font.SysFont(None, 48)
            imm_text = font_big.render("IMMUNE", True, (0, 255, 255))
            self.screen.blit(imm_text, (self.player.rect.x - 10, self.player.rect.y - 40))
        if self.dead:
            font_big = pygame.font.SysFont(None, 48)
            death_text = font_big.render("You Died! Press any key to respawn", True, (255, 0, 0))
            self.screen.blit(death_text, (500, 400))
