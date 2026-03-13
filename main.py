import pygame
import random
import sys

# Initialize Pygame
pygame.init()
pygame.mixer.init()

# Sounds
playerBullet_sound = pygame.mixer.Sound('PlayerShoot.wav')
enemyBullet_sound = pygame.mixer.Sound('EnemyShoot.wav')
playerDeath_sound = pygame.mixer.Sound('death.wav')
enemyDeath_sound = pygame.mixer.Sound('EnemyDead.mp3')

# Game Constants
WIDTH, HEIGHT = 630, 800
FPS = 60
PLAYER_SPEED = 4
BULLET_SPEED = 6
ENEMY_SPEED = 5
ENEMY_FIRE_RATE = 4000  # 4 seconds in ms

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)

# Set up game screen
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("2D Shooter Wrap-Around")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 30)

# --- Sprite Classes ---
class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        # Load Frames of Moving Animation
        self.move_frames = [
            pygame.image.load("MySpaceShipMove1.png").convert_alpha(),
            pygame.image.load("MySpaceShipMove2.png").convert_alpha(),
            pygame.image.load("MySpaceShipMove3.png").convert_alpha()
        ]

        # 2. Load Frames of Shooting Animation
        self.shoot_frames = [
            pygame.image.load("MySpaceshipShoot1.png").convert_alpha(),
            pygame.image.load("MySpaceshipShoot2.png").convert_alpha(),
            pygame.image.load("MySpaceshipShoot3.png").convert_alpha()
        ]
        
        # Initial setup
        self.image = self.move_frames[0]
        self.rect = self.image.get_rect()
        self.rect.center = (WIDTH // 2, HEIGHT - 50)
        
        self.direction = 1 
        self.is_shooting = False
        self.shoot_timer = 0
        self.anim_frame = 0

    def update(self):
        # Movement logic
        self.rect.x += PLAYER_SPEED * self.direction
        if self.rect.left > WIDTH: self.rect.right = 0
        if self.rect.right < 0: self.rect.left = WIDTH

        # Animation Speed
        self.anim_frame = (self.anim_frame + 0.1) % 3
        
        # Switch between the player's two animation sets
        if self.is_shooting:
            self.image = self.shoot_frames[int(self.anim_frame)]
            # Check if 200ms have passed to stop shooting animation
            if pygame.time.get_ticks() - self.shoot_timer > 200:
                self.is_shooting = False
        else:
            self.image = self.move_frames[int(self.anim_frame)]


    def change_direction(self):
        self.direction *= -1

    def shoot(self):
        self.is_shooting = True
        self.shoot_timer = pygame.time.get_ticks()
        return Bullet(self.rect.centerx, self.rect.top, -BULLET_SPEED, GREEN)

class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.image.load("Enemy.png").convert_alpha()
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.speedx = random.choice([-2, 2])
        self.last_shot = pygame.time.get_ticks()

    def update(self):
        # The Enemy moves horizontally
        self.rect.x += self.speedx
        # Bounce off sides
        if self.rect.right >= WIDTH or self.rect.left <= 0:
            self.speedx *= -1
            self.rect.y += 10 # Move down slightly on edge hit

        # Enemy's constant vertical movement
        self.rect.y += 1
        
        # Wrap top to bottom
        if self.rect.top > HEIGHT:
            self.rect.bottom = 0

        # Periodic Shooting
        now = pygame.time.get_ticks()
        if now - self.last_shot > ENEMY_FIRE_RATE:
            self.last_shot = now
            new_bullet = Bullet(self.rect.centerx, self.rect.bottom, BULLET_SPEED, RED)
            enemy_bullets.add(new_bullet)
            all_sprites.add(new_bullet)
            enemyBullet_sound.play()

class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, speed, color):
        super().__init__()
        self.image = pygame.Surface((5, 10))
        self.image.fill(color)
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y
        self.speed = speed

    def update(self):
        self.rect.y += self.speed
        if self.rect.bottom < 0 or self.rect.top > HEIGHT:
            self.kill()

# --- Game Setup ---
all_sprites = pygame.sprite.Group()
enemies = pygame.sprite.Group()
player_bullets = pygame.sprite.Group()
enemy_bullets = pygame.sprite.Group()

player = Player()
all_sprites.add(player)

for i in range(3):
    e = Enemy(random.randrange(0, WIDTH-30), random.randrange(0, 100))
    all_sprites.add(e)
    enemies.add(e)

score = 0
game_over = False

# --- Main Game Loop ---
running = True
while running:
    clock.tick(FPS)
    
    # Events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                if game_over:
                    # Reset Game
                    game_over = False
                    all_sprites.empty()
                    enemies.empty()
                    player_bullets.empty()
                    enemy_bullets.empty()
                    player = Player()
                    all_sprites.add(player)
                    for i in range(3):
                        e = Enemy(random.randrange(0, WIDTH-30), random.randrange(0, 100))
                        all_sprites.add(e)
                        enemies.add(e)
                    score = 0
                else:
                    player.change_direction()
                    bullet = player.shoot()
                    playerBullet_sound.play()
                    all_sprites.add(bullet)
                    player_bullets.add(bullet)

    if not game_over:
        # Update
        all_sprites.update()

        # Collisions: Player Bullets vs Enemies
        hits = pygame.sprite.groupcollide(enemies, player_bullets, True, True)
        for hit in hits:
            score += 1
            enemyDeath_sound.play()
            # Create two new enemies
            for _ in range(2):
                new_e = Enemy(random.randrange(0, WIDTH-30), random.randrange(-100, -30))
                all_sprites.add(new_e)
                enemies.add(new_e)

        # Collisions: Enemies vs Player
        if pygame.sprite.spritecollide(player, enemies, False) or \
           pygame.sprite.spritecollide(player, enemy_bullets, False):
            game_over = True
            playerDeath_sound.play()

    # Draw
    screen.fill(BLACK)
    all_sprites.draw(screen)
    
    # Score Display
    score_text = font.render(f"Score: {score}", True, WHITE)
    screen.blit(score_text, (10, 10))

    if game_over:
        go_text = font.render("You Died. Press Space to Retry", True, RED)
        screen.blit(go_text, (WIDTH//2 - 220, HEIGHT//2))

    pygame.display.flip()

pygame.quit()
sys.exit()