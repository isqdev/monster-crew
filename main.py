import pygame
import sys

WIDTH, HEIGHT = 1024, 768
FPS = 60
GRAVITY = 0.6
JUMP_STRENGTH = -14
PLAYER_SPEED = 5

C_BG            = (245, 230, 200)
C_WALLPAPER     = (220, 195, 165)
C_FLOOR_SLAB    = (160, 120,  80)
C_GROUND_FLOOR  = (140, 100,  60)
C_SOFA          = ( 80, 110, 160)
C_TABLE         = (120,  80,  40)
C_SHELF         = (100, 140,  80)
C_BED           = (200, 160, 200)
C_WARDROBE      = ( 80,  60,  40)
C_PLAYER        = (220,  60,  60)
C_PLAYER_EYES   = (255, 255, 255)
C_OUTLINE       = ( 60,  40,  20)
C_WINDOW        = (180, 220, 255)
C_WINDOW_FRAME  = (100,  70,  40)
C_DOOR          = (120,  80,  40)
C_DOOR_KNOB     = (220, 180,  50)
C_CEILING       = (200, 170, 130)
C_LADDER        = (190, 140,  60)
C_LADDER_RUNG   = (160, 110,  40)


class Platform:
    def __init__(self, x, y, w, h, color, label=""):
        self.rect  = pygame.Rect(x, y, w, h)
        self.color = color
        self.label = label

    def draw(self, surface, font):
        pygame.draw.rect(surface, self.color, self.rect)
        pygame.draw.rect(surface, C_OUTLINE,  self.rect, 2)
        if self.label and font:
            txt = font.render(self.label, True, (255, 255, 255))
            surface.blit(txt, (self.rect.x + 4, self.rect.y - 16))


class Ladder:
    CLIMB_SPEED = 3

    def __init__(self, x, y, w, h):
        self.rect = pygame.Rect(x, y, w, h)

    def draw(self, surface):
        rail_w = 6
        pygame.draw.rect(surface, C_LADDER, (self.rect.x, self.rect.y, rail_w, self.rect.h))
        pygame.draw.rect(surface, C_LADDER, (self.rect.right - rail_w, self.rect.y, rail_w, self.rect.h))
        pygame.draw.rect(surface, C_OUTLINE, (self.rect.x, self.rect.y, rail_w, self.rect.h), 1)
        pygame.draw.rect(surface, C_OUTLINE, (self.rect.right - rail_w, self.rect.y, rail_w, self.rect.h), 1)

        for ry in range(self.rect.y + 20, self.rect.bottom, 30):
            pygame.draw.rect(surface, C_LADDER_RUNG, (self.rect.x + rail_w, ry, self.rect.w - rail_w * 2, 6))
            pygame.draw.rect(surface, C_OUTLINE, (self.rect.x + rail_w, ry, self.rect.w - rail_w * 2, 6), 1)


class Player:
    W, H = 28, 40

    def __init__(self, x, y):
        self.rect    = pygame.Rect(x, y, self.W, self.H)
        self.vx      = 0.0
        self.vy      = 0.0
        self.on_ground = False
        self.on_ladder = False

    def handle_input(self, ladders):
        keys = pygame.key.get_pressed()
        self.vx = 0
        if keys[pygame.K_LEFT]  or keys[pygame.K_a]:
            self.vx = -PLAYER_SPEED
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.vx =  PLAYER_SPEED

        touching_ladder = False
        for lad in ladders:
            if self.rect.colliderect(lad.rect):
                touching_ladder = True
                break

        if touching_ladder and (keys[pygame.K_UP] or keys[pygame.K_w] or keys[pygame.K_DOWN] or keys[pygame.K_s]):
            self.on_ladder = True
        if not touching_ladder:
            self.on_ladder = False

        if self.on_ladder:
            self.vy = 0
            if keys[pygame.K_UP] or keys[pygame.K_w]:
                self.vy = -Ladder.CLIMB_SPEED
            if keys[pygame.K_DOWN] or keys[pygame.K_s]:
                self.vy = Ladder.CLIMB_SPEED
            if keys[pygame.K_SPACE] and not (keys[pygame.K_UP] or keys[pygame.K_w]):

                self.on_ladder = False
                self.vy = JUMP_STRENGTH
                self.on_ground = False
        else:
            if (keys[pygame.K_SPACE] or keys[pygame.K_UP] or keys[pygame.K_w]) and self.on_ground:
                self.vy = JUMP_STRENGTH
                self.on_ground = False

    def apply_gravity(self):
        if self.on_ladder:
            return
        self.vy += GRAVITY
        if self.vy > 20:
            self.vy = 20

    def move_and_collide(self, platforms):
        self.rect.x += int(self.vx)
        self.rect.clamp_ip(pygame.Rect(0, 0, WIDTH, HEIGHT))
        for p in platforms:
            if self.rect.colliderect(p.rect):
                if self.vx > 0:
                    self.rect.right = p.rect.left
                elif self.vx < 0:
                    self.rect.left  = p.rect.right

        self.on_ground = False
        self.rect.y += int(self.vy)
        for p in platforms:
            if self.rect.colliderect(p.rect):
                if self.vy > 0:
                    self.rect.bottom = p.rect.top
                    self.vy = 0
                    self.on_ground = True
                elif self.vy < 0:
                    self.rect.top = p.rect.bottom
                    self.vy = 0

        if self.rect.bottom >= HEIGHT:
            self.rect.bottom = HEIGHT
            self.vy = 0
            self.on_ground = True

    def draw(self, surface):

        pygame.draw.rect(surface, C_PLAYER, self.rect, border_radius=6)
        pygame.draw.rect(surface, C_OUTLINE, self.rect, 2, border_radius=6)

        ex = self.rect.x + self.W // 4
        ey = self.rect.y + 10
        pygame.draw.circle(surface, C_PLAYER_EYES, (ex,              ey), 5)
        pygame.draw.circle(surface, C_PLAYER_EYES, (ex + self.W // 2, ey), 5)
        pygame.draw.circle(surface, C_OUTLINE,     (ex,              ey), 5, 1)
        pygame.draw.circle(surface, C_OUTLINE,     (ex + self.W // 2, ey), 5, 1)


def draw_background(surface):
    surface.fill(C_BG)

    for y in range(0, HEIGHT, 40):
        pygame.draw.rect(surface, C_WALLPAPER, (0, y, WIDTH, 6))

    pygame.draw.rect(surface, C_CEILING, (0, 0, WIDTH, 14))


    pygame.draw.rect(surface, C_DOOR, (880, 620, 60, 110))
    pygame.draw.rect(surface, C_DOOR_KNOB, (886, 675, 10, 10))
    pygame.draw.rect(surface, C_OUTLINE, (880, 620, 60, 110), 2)

    _draw_window(surface,  80, 640, 100, 80)
    _draw_window(surface, 250, 640, 100, 80)

    _draw_window(surface,  80, 390, 100, 70)
    _draw_window(surface, 750, 390, 100, 70)

    _draw_window(surface, 400, 140, 90, 60)

    pygame.draw.line(surface, C_OUTLINE, (0, 490), (WIDTH, 490), 3)
    pygame.draw.line(surface, C_OUTLINE, (0, 245), (WIDTH, 245), 3)


def _draw_window(surface, x, y, w, h):
    pygame.draw.rect(surface, C_WINDOW,       (x,       y,       w,       h))
    pygame.draw.rect(surface, C_WINDOW_FRAME, (x,       y,       w,       h), 4)
    pygame.draw.line(surface, C_WINDOW_FRAME, (x + w//2, y), (x + w//2, y + h), 3)
    pygame.draw.line(surface, C_WINDOW_FRAME, (x, y + h//2), (x + w, y + h//2), 3)


def build_platforms():
    platforms = []
    ladders   = []

    platforms.append(Platform(0, 730, WIDTH, 38, C_GROUND_FLOOR, "Ground Floor"))

    ladders.append(Ladder(880, 490, 44, 240))

    platforms.append(Platform(0, 490, 870, 22, C_FLOOR_SLAB, "Second Floor"))

    ladders.append(Ladder(50, 245, 44, 245))

    platforms.append(Platform(100, 245, 620, 22, C_FLOOR_SLAB, "Attic"))

    # furniture attic
    platforms.append(Platform(150, 185, 200, 24, C_BED,      "Bed"))
    platforms.append(Platform(430, 195, 80,  24, C_TABLE,    "Nightstand"))

    return platforms, ladders

def draw_hud(surface, font):
    lines = [
        "← → / A D : Move",
        "Space : Jump",
        "↑ ↓ / W S on ladder : Climb",
    ]
    for i, line in enumerate(lines):
        txt = font.render(line, True, (60, 40, 20))
        surface.blit(txt, (10, 10 + i * 20))


def main():
    pygame.init()
    screen  = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("House Platformer")
    clock   = pygame.time.Clock()
    font    = pygame.font.SysFont("segoeui", 13, bold=True)
    hud_font = pygame.font.SysFont("segoeui", 14)

    platforms, ladders = build_platforms()
    player = Player(WIDTH // 2, 680)

    running = True
    while running:
        clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False

        player.handle_input(ladders)
        player.apply_gravity()
        player.move_and_collide(platforms)

        draw_background(screen)
        for lad in ladders:
            lad.draw(screen)
        for p in platforms:
            p.draw(screen, font)
        player.draw(screen)
        draw_hud(screen, hud_font)

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()

