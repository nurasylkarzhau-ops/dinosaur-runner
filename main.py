from pathlib import Path
import pygame

WIDTH, HEIGHT = 900, 450
FLOOR = HEIGHT - 50
FPS = 30
ASSETS = Path(__file__).resolve().parent / 'assets'
INK = (40, 45, 50)


def load_image(name, size, fallback):
    try:
        return pygame.transform.scale(pygame.image.load(str(ASSETS / name)).convert_alpha(), size)
    except (OSError, pygame.error):
        image = pygame.Surface(size, pygame.SRCALPHA)
        fallback(image)
        return image


def draw_dinosaur(image):
    pygame.draw.polygon(image, INK, [(2, 24), (18, 36), (24, 23), (31, 23), (31, 3), (58, 3), (58, 23), (44, 23), (44, 43), (35, 49), (35, 59), (27, 59), (27, 45), (20, 45), (20, 59), (12, 59), (12, 40)])
    pygame.draw.rect(image, (255, 255, 255), (48, 8, 5, 5))


def draw_cactus(image):
    green = (45, 120, 75)
    pygame.draw.rect(image, green, (12, 1, 8, 59), border_radius=4)
    pygame.draw.rect(image, green, (2, 18, 7, 22), border_radius=3)
    pygame.draw.rect(image, green, (2, 33, 17, 7))
    pygame.draw.rect(image, green, (23, 9, 7, 24), border_radius=3)
    pygame.draw.rect(image, green, (16, 27, 14, 7))


def draw_ground(image):
    pygame.draw.line(image, INK, (0, 0), (WIDTH, 0), 3)
    for x in range(15, WIDTH, 65):
        pygame.draw.line(image, (150, 150, 150), (x, 15), (x + 18, 15), 2)


def load_sound(name):
    if pygame.mixer.get_init():
        try:
            return pygame.mixer.Sound(str(ASSETS / name))
        except (OSError, pygame.error):
            pass
    return None


class Dinosaur:
    def __init__(self, image, jump_sound=None):
        self.image = image
        self.rect = image.get_rect(bottomleft=(50, FLOOR))
        self.vel_y = 0
        self.gravity = 1
        self.jump_height = -20
        self.is_jumping = False
        self.jump_sound = jump_sound

    def update(self):
        if self.is_jumping:
            self.vel_y += self.gravity
            self.rect.y += self.vel_y
            if self.rect.bottom >= FLOOR:
                self.rect.bottom = FLOOR
                self.vel_y = 0
                self.is_jumping = False

    def jump(self):
        if not self.is_jumping:
            self.is_jumping = True
            self.vel_y = self.jump_height
            if self.jump_sound:
                self.jump_sound.play()

    def draw(self, win):
        win.blit(self.image, self.rect)


class Obstacle:
    def __init__(self, image):
        self.image = image
        self.rect = image.get_rect(bottomleft=(WIDTH, FLOOR))
        self.vel = 12
        self.passed = False

    def update(self):
        self.rect.x -= self.vel

    def reset(self, score):
        self.rect.left = WIDTH
        self.vel = 12 + score // 5
        self.passed = False

    def draw(self, win):
        win.blit(self.image, self.rect)


class Ground:
    def __init__(self, image):
        self.image = image
        self.x = 0
        self.vel = 12

    def update(self):
        self.x = (self.x - self.vel) % WIDTH

    def draw(self, win):
        win.blit(self.image, (self.x - WIDTH, FLOOR))
        win.blit(self.image, (self.x, FLOOR))


def main():
    pygame.init()
    win = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption('Dinosaur Runner')
    clock = pygame.time.Clock()
    try:
        font = pygame.font.Font(str(ASSETS / 'PressStart2P-Regular.ttf'), 24)
    except (OSError, pygame.error):
        font = pygame.font.Font(None, 36)

    dino_img = load_image('dynosaur.png', (60, 60), draw_dinosaur)
    obstacle_img = load_image('catuss.webp', (30, 60), draw_cactus)
    ground_img = load_image('road.png', (WIDTH, 90), draw_ground)
    jump_sound = load_sound('jump.mp3')
    die_sound = load_sound('die.mp3')
    music_ready = False
    if pygame.mixer.get_init():
        try:
            pygame.mixer.music.load(str(ASSETS / 'airship.mp3'))
            pygame.mixer.music.set_volume(0.3)
            music_ready = True
        except (OSError, pygame.error):
            pass

    dino = Dinosaur(dino_img, jump_sound)
    obstacle = Obstacle(obstacle_img)
    ground = Ground(ground_img)
    running, active, started = True, False, False
    score = record = 0

    def centered(text, y):
        label = font.render(text, True, INK)
        win.blit(label, label.get_rect(center=(WIDTH // 2, y)))

    while running:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                running = False
            elif event.type == pygame.KEYDOWN and event.key in (pygame.K_SPACE, pygame.K_UP):
                if not active:
                    dino = Dinosaur(dino_img, jump_sound)
                    obstacle = Obstacle(obstacle_img)
                    ground = Ground(ground_img)
                    score = 0
                    active = started = True
                    if music_ready:
                        pygame.mixer.music.play(-1)
                else:
                    dino.jump()
        if not running:
            break

        if active:
            dino.update()
            obstacle.update()
            ground.update()
            if dino.rect.colliderect(obstacle.rect):
                active = False
                if die_sound:
                    die_sound.play()
                if music_ready:
                    pygame.mixer.music.stop()
            else:
                if not obstacle.passed and obstacle.rect.right <= dino.rect.left:
                    score += 1
                    record = max(record, score)
                    obstacle.passed = True
                if obstacle.rect.right <= 0:
                    obstacle.reset(score)
                    ground.vel = obstacle.vel

        win.fill((255, 255, 255))
        ground.draw(win)
        dino.draw(win)
        obstacle.draw(win)
        win.blit(font.render(f'Score: {score}', True, INK), (10, 10))
        label = font.render(f'Record: {record}', True, INK)
        win.blit(label, (WIDTH - label.get_width() - 10, 10))
        if not active:
            centered('Game over!' if started else 'Dinosaur Runner', HEIGHT // 2 - 25)
            centered('Press SPACE to start', HEIGHT // 2 + 25)
        pygame.display.flip()
    pygame.quit()


if __name__ == '__main__':
    main()
