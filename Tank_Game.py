import pygame  # type: ignore
import math
import random

class Tank:
    def __init__(self, x, y, width, height, color):
        self.x = float(x)
        self.y = float(y)
        self.width = int(width)
        self.height = int(height)
        self.color = color  # (R,G,B)

    def rect_tuple(self) -> tuple:
        return (int(self.x), int(self.y), self.width, self.height)

    def draw(self, screen) -> None:
        pygame.draw.rect(screen, self.color, self.rect_tuple())

    def relocate_random(self, min_x, max_x, fixed_y=None) -> None:
        self.x = random.randint(min_x, max_x - self.width)
        if fixed_y is not None:
            self.y = fixed_y


class Player:
    def __init__(self, name, tank, color_label=None, keymap=None):
        self.name = name
        self.tank = tank
        self.score = 0
        self.color_label = color_label
        self.keymap = keymap or {
            "left": pygame.K_LEFT,
            "right": pygame.K_RIGHT,
            "up": pygame.K_UP,
            "down": pygame.K_DOWN,
            "fire": pygame.K_SPACE,
        }



    def add_score(self, n=1):
        self.score += n

    def draw(self, screen):
        self.tank.draw(screen)

def handle_input(keys,
                 angle, power, shot_active,
                 last_input_time, input_delay,
                 last_print_time, print_delay):
    now = pygame.time.get_ticks()
    km = active.keymap  # aktiver Spieler liefert die Tastenbelegung
    vx = vy = None

    if not shot_active:
        changed = False
        if now - last_input_time >= input_delay:
            if keys[km["left"]]:
                angle += 1; changed = True
            if keys[km["right"]]:
                angle -= 1; changed = True
            if keys[km["up"]]:
                power += 1; changed = True
            if keys[km["down"]]:
                power -= 1; changed = True
            if changed:
                last_input_time = now

        # Grenzen nachführen
        angle = max(0, min(angle, 90))
        power = max(0, min(power, 30))

        # Schuss
        if keys[km["fire"]]:
            ang = math.radians(angle)
            vx = power * math.cos(ang)
            vy = -power * math.sin(ang)
            shot_active = True

    # Dauer-Print mit Throttle
    if now - last_print_time >= print_delay:
        print(f"Winkel: {int(angle):>3}°   Stärke: {int(power)}")
        last_print_time = now

    return (angle, power, shot_active, vx, vy,
            last_input_time, last_print_time)


def update_projectile(proj_x, proj_y, vx, vy, gravity, time_scale, shot_active):
    if not shot_active:
        return proj_x, proj_y, vx, vy, gravity

    vy += gravity * time_scale
    proj_x += vx * time_scale
    proj_y += vy * time_scale

    return proj_x, proj_y, vx, vy, gravity

def tank_muzzle(tank, radius):
    return (tank.x + tank.width * 0.5, tank.y - radius)


def proj_hits(cx, cy, r, rect_tuple):
    rx, ry, rw, rh = rect_tuple
    nx = max(rx, min(cx, rx + rw))
    ny = max(ry, min(cy, ry + rh))
    dx = cx - nx
    dy = cy - ny
    return dx*dx + dy*dy <= r*r


def draw_scene(
    screen, font, font_ui,
    proj_x, proj_y,
    p1, p2,
    tank_width, tank_height,
    Radius, hit_display,
    WIDTH, HEIGHT,
    farbe_hintergrund, Farbe_Kreis
):
    # Hintergrund
    screen.fill(farbe_hintergrund)

    # Projektil
    pygame.draw.circle(screen, Farbe_Kreis, (int(proj_x), int(proj_y)), int(Radius))

    # Tanks/Spieler
    for pl in (p1, p2):
        pl.draw(screen)

    # Punkteanzeige (zeigt p1)
    score_surf = font_ui.render(f"Punkte {p1.name}: {p1.score}", True, (255, 255, 255))
    screen.blit(score_surf, (10, 10))

    turn_surf = font_ui.render(f"Zug: {active.name}", True, (255,255,255))
    screen.blit(turn_surf, (10, 40))

    # Trefferanzeige
    if hit_display > 0:
        text = font.render("Treffer!", True, (255, 255, 0))
        screen.blit(text, (WIDTH // 2 - text.get_width() // 2,
                           HEIGHT // 2 - text.get_height() // 2))

pygame.init()
pygame.font.init()
font = pygame.font.SysFont(None, 48)   # Standard-Schrift, Größe 48
font_ui = pygame.font.SysFont(None, 32)  # UI-Schrift
score = 0  # Punkte Spieler 1

# --- Grundparameter ---
WIDTH, HEIGHT = 1100, 800
Radius = 10

# Tankpositionen
tank_width, tank_height = 40, 20
p1 = Player(
    name="Spieler 1",
    tank=Tank(5, 750, tank_width, tank_height, (0, 255, 0)),
    color_label="grün",
)
p2 = Player(
    name="Spieler 2",
    tank=Tank(WIDTH - 80, 750, tank_width, tank_height, (255, 0, 0)),
    color_label="rot",
    keymap={
        "left":  pygame.K_a,
        "right": pygame.K_d,
        "up":    pygame.K_w,
        "down":  pygame.K_s,
        "fire":  pygame.K_LCTRL,
    }
)

players = [p1, p2]
active = p1          # wessen Zug
target  = p2         # wer das Ziel ist
proj_x, proj_y = tank_muzzle(active.tank, Radius)
last_input_time = 0
input_delay = 100      # ms
last_print_time = 0
print_delay = 200      # ms

farbe_hintergrund, Farbe_Kreis = (0, 0, 0), (255, 255, 255)

# --- Physik & Schusssteuerung ---
vx = 0.0
vy = 0.0
gravity = 0.3
time_scale = 0.75
angle = 45.0
power = 10.0
hit_display = 0
shot_active = False

# --- Setup ---
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()

# --- Game Loop ---
while True:
    # Ereignisse
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            exit()

    keys = pygame.key.get_pressed()
    (angle, power, shot_active, new_vx, new_vy,
    last_input_time, last_print_time) = handle_input(
        keys, angle, power, shot_active,
        last_input_time, input_delay,
        last_print_time, print_delay,)


    if new_vx is not None:
        # Mündung am aktiven Tank: mittig oben
        proj_x = active.tank.x + active.tank.width  * 0.5
        proj_y = active.tank.y - Radius
        vx, vy = new_vx, new_vy
        shot_active = True



    # Optional: Statusausgabe (hier ohne Throttle)
    # print(f"Winkel: {angle:>3}°   Stärke: {power}")

    # Physik
    proj_x, proj_y, vx, vy, gravity = update_projectile(
    proj_x, proj_y, vx, vy, gravity, time_scale, shot_active
    )

    # Trefferprüfung gegen den Zielspieler
    if proj_hits(proj_x, proj_y, Radius, target.tank.rect_tuple()):
        print("Treffer!")
        hit_display = 120
        shot_active = False
        vx = vy = 0.0
        gravity = 0.3
        # Punkt für den Schützen
        active.add_score(1)
        # Ziel neu positionieren
        target.tank.relocate_random(WIDTH // 2, WIDTH - 10, fixed_y=750)
        # Projektil parken (auf Schützen zurück)
        proj_x = active.tank.x + active.tank.width  * 0.5
        proj_y = active.tank.y - Radius
    # Zug wechseln
        active, target = target, active

    if proj_y > HEIGHT - Radius:
        vy = vx = 0.0
    shot_active = False
    gravity = 0.3
    proj_x = active.tank.x + active.tank.width  * 0.5
    proj_y = active.tank.y - Radius
    # Zug wechseln
    active, target = target, active


    # Zeichnen
    draw_scene(
        screen,
        font,
        font_ui,
        proj_x,
        proj_y,
        p1,
        p2,
        tank_width,
        tank_height,
        Radius,
        hit_display,
        WIDTH,
        HEIGHT,
        farbe_hintergrund,
        Farbe_Kreis
)
    if hit_display > 0:
        hit_display -= 1

    pygame.display.flip()
    clock.tick(60)