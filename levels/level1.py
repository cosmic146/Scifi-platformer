import pygame
from player import Player, Laser
from my_platform import Platform
from enemy import Enemy

class Level1:
    def __init__(self, screen, level_number=1):
        self.screen = screen
        self.level_number = level_number
        self.completed = False
        self.player = Player(100, 720)
        self.heart_count = 5  # Start with 5 hearts
        self.ammo_count = 20  # Start with 20 ammo
        self.platforms = pygame.sprite.Group(
            Platform(0, 800, 1600, 20),      # Ground
            Platform(200, 700, 200, 20),    # Step 1
            Platform(400, 600, 200, 20),    # Step 2
            Platform(600, 500, 200, 20),    # Step 3
            Platform(800, 400, 200, 20),    # Step 4
            Platform(1000, 300, 200, 20),   # Step 5
            Platform(1200, 200, 200, 20),   # Step 6
            Platform(1400, 120, 150, 20)    # Top
        )
        self.door = pygame.Rect(1500, 60, 40, 60)
        self.coin_count = 0
        # Collectibles
        self.hearts = [pygame.Rect(350, 570, 24, 24)]
        self.ammo = [pygame.Rect(750, 540, 24, 24)]
        self.coins = [pygame.Rect(950, 390, 20, 20), pygame.Rect(1450, 70, 20, 20)]
        self.lasers = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group(
            Enemy(500, 770),
            Enemy(900, 470),
            Enemy(1300, 100)
        )
        self.bg_color = (10, 10, 30)
        self.dead = False
        self.immunity_timer = 0  # Frames of immunity after respawn

    def handle_event(self, event):
        if self.dead:
            if event.type == pygame.KEYDOWN:
                self.heart_count = 5
                self.player.rect.topleft = (100, 720)
                self.dead = False
                self.immunity_timer = 300  # 5 seconds at 60 FPS

    def update(self):
        # Update immunity timer
        if self.immunity_timer > 0:
            self.immunity_timer -= 1
        # Check collision with enemies (lose heart, respawn player)
        if self.dead:
            return
        if self.immunity_timer == 0:
            for enemy in self.enemies:
                if self.player.rect.colliderect(enemy.rect):
                    self.heart_count -= 1
                    # Respawn player at start
                    self.player.rect.topleft = (100, 720)
                    self.immunity_timer = 300  # 5 seconds at 60 FPS
                    break
        # Game over if hearts reach zero
        if self.heart_count <= 0:
            self.dead = True
            return
        prev_laser_count = len(self.lasers)
        self.player.update(self.platforms, self.lasers, self.ammo_count)
        # Decrement ammo if a new laser was fired
        if len(self.lasers) > prev_laser_count:
            self.ammo_count -= 1
        self.lasers.update()
        self.enemies.update(self.platforms)
        # Laser hits enemy
        for laser in self.lasers:
            hit = pygame.sprite.spritecollideany(laser, self.enemies)
            if hit:
                hit.kill()
                laser.kill()
        # Collect hearts
        for heart in self.hearts[:]:
            if self.player.rect.colliderect(heart):
                self.hearts.remove(heart)
                self.heart_count += 1
        # Collect ammo
        for ammo in self.ammo[:]:
            if self.player.rect.colliderect(ammo):
                self.ammo.remove(ammo)
                self.ammo_count += 3  # Each pickup gives 3 ammo
        # Collect coins
        for coin in self.coins[:]:
            if self.player.rect.colliderect(coin):
                self.coins.remove(coin)
                self.coin_count += 1
        # Level complete if player enters the door
        if self.player.rect.colliderect(self.door):
            self.completed = True

    def draw(self):
        self.screen.fill(self.bg_color)
        self.platforms.draw(self.screen)
        self.enemies.draw(self.screen)
        self.lasers.draw(self.screen)
        # Draw hearts
        for heart in self.hearts:
            pygame.draw.ellipse(self.screen, (255, 0, 100), heart)
            pygame.draw.ellipse(self.screen, (255, 0, 100), heart.move(8, 0))
            pygame.draw.polygon(self.screen, (255, 0, 100), [heart.topleft, heart.topright, heart.midbottom])
        # Draw ammo
        for ammo in self.ammo:
            pygame.draw.rect(self.screen, (200, 200, 0), ammo)
            pygame.draw.rect(self.screen, (255, 255, 255), ammo.inflate(-10, -10))
        # Draw coins
        for coin in self.coins:
            pygame.draw.ellipse(self.screen, (255, 215, 0), coin)
            pygame.draw.ellipse(self.screen, (255, 255, 255), coin.inflate(-10, -10))
        # Draw door (visual, glowing, sci-fi)
        pygame.draw.rect(self.screen, (30, 200, 255), self.door)  # Bright blue door
        pygame.draw.rect(self.screen, (255, 255, 255), self.door, 4)  # White border
        # Door glow effect
        glow_rect = self.door.inflate(20, 20)
        pygame.draw.ellipse(self.screen, (30, 200, 255, 80), glow_rect, 2)
        # Door sign
        font = pygame.font.SysFont(None, 28)
        door_text = font.render("LEVEL 2", True, (255, 255, 255))
        self.screen.blit(door_text, (self.door.x - 10, self.door.y - 30))
        self.screen.blit(self.player.image, self.player.rect)
        # Draw counters
        font = pygame.font.SysFont(None, 36)
        heart_text = font.render(f"Hearts: {self.heart_count}", True, (255, 0, 100))
        ammo_text = font.render(f"Ammo: {self.ammo_count}", True, (200, 200, 0))
        coin_text = font.render(f"Coins: {self.coin_count}", True, (255, 215, 0))
        level_text = font.render(f"Level: {self.level_number}", True, (0, 255, 255))
        self.screen.blit(heart_text, (20, 20))
        self.screen.blit(ammo_text, (20, 60))
        self.screen.blit(coin_text, (20, 100))
        self.screen.blit(level_text, (20, 140))
        # Draw immunity indicator
        if self.immunity_timer > 0 and not self.dead:
            font_big = pygame.font.SysFont(None, 48)
            imm_text = font_big.render("IMMUNE", True, (0, 255, 255))
            self.screen.blit(imm_text, (self.player.rect.x - 10, self.player.rect.y - 40))
        if self.dead:
            death_text = font.render("You Died! Press any key to respawn", True, (255, 0, 0))
            self.screen.blit(death_text, (500, 400))
