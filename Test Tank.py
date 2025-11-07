import pygame
import math
import random


def handle_input(keys,angle, power, shot_active,
                 last_input_time, input_delay,
                 last_print_time, print_delay):
    now = pygame.time.get_ticks()
    vx = vy = None

    if not shot_active:
        changed = False
        if now - last_input_time >= input_delay:
            if keys[pygame.K_LEFT]:
                angle += 1; changed = True
            if keys[pygame.K_RIGHT]:
                angle -= 1; changed = True
            if keys[pygame.K_UP]:
                power += 1; changed = True
            if keys[pygame.K_DOWN]:
                power -= 1; changed = True
            if changed:
                last_input_time = now

        # Grenzen nachführen
        angle = max(0, min(angle, 90))
        power = max(0, min(power, 30))

        # Schuss
        if keys[pygame.K_SPACE]:
            ang = math.radians(angle)
            vx = power * math.cos(ang)
            vy = -power * math.sin(ang)
            shot_active = True

    # Dauer-Print mit Throttle
    if now - last_print_time >= print_delay:
        print(f"Winkel: {angle:>3}°   Stärke: {power}")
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


def draw_scene(
    screen,
    font,
    font_ui,
    proj_x,
    proj_y,
    tank1_x,
    tank1_y,
    tank2_x,
    tank2_y,
    tank_width,
    tank_height,
    Radius,
    score,
    hit_display,
    WIDTH,
    HEIGHT,
    farbe_hintergrund,
    Farbe_Kreis
):
    # Hintergrund
    screen.fill(farbe_hintergrund)

    # Projektil
    pygame.draw.circle(screen, Farbe_Kreis, (int(proj_x), int(proj_y)), int(Radius))

    # Tanks
    pygame.draw.rect(screen, (0, 255, 0), (tank1_x, tank1_y, tank_width, tank_height))  # Spieler 1
    pygame.draw.rect(screen, (255, 0, 0), (tank2_x, tank2_y, tank_width, tank_height))  # Spieler 2

    # Punkteanzeige
    score_surf = font_ui.render(f"Punkte: {score}", True, (255, 255, 255))
    screen.blit(score_surf, (10, 10))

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
spawn = (40.0, 750.0)
proj_x, proj_y = spawn
Radius = 10
# Tankpositionen
tank_width, tank_height = 40, 20
tank1 = Tank(5, 750, tank_width, tank_height, (0, 255, 0))     # Spieler 1
tank2 = Tank(WIDTH - 80, 750, tank_width, tank_height, (255, 0, 0))  # Spieler 2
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
    keys,
    angle, power, shot_active,
    last_input_time, input_delay,
    last_print_time, print_delay
)
    if new_vx is not None:
        vx, vy = new_vx, new_vy


    # Optional: Statusausgabe (hier ohne Throttle)
    # print(f"Winkel: {angle:>3}°   Stärke: {power}")

    # Physik
    proj_x, proj_y, vx, vy, gravity = update_projectile(
        proj_x, proj_y, vx, vy, gravity, time_scale, shot_active
    )

    # Trefferprüfung Tank 2
    if (tank2_x <= proj_x <= tank2_x + tank_width) and (tank2_y <= proj_y <= tank2_y + tank_height):
        print("Treffer!")
        hit_display = 120
        shot_active = False
        vx = 0.0
        vy = 0.0
        gravity = 0.3
        proj_x, proj_y = spawn
        # neuen Zufallsort für Tank 2
        tank2_x = random.randint(WIDTH // 2, WIDTH - tank_width - 10)
        tank2_y = 750
        score += 1

    # Bodencheck
    if proj_y > HEIGHT - Radius:
        proj_y = HEIGHT - Radius
        vy = 0.0
        vx = 0.0
        shot_active = False
        gravity = 0.3
        proj_x, proj_y = spawn  # Startposition reset

    # Zeichnen
    draw_scene(screen, font, font_ui,
        proj_x, proj_y,
        tank1_x,
        tank1_y,
        tank2_x,
        tank2_y,
        tank_width,
        tank_height,
        Radius,
        score,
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