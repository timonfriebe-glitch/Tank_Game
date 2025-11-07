import pygame
pygame.init()
#run game engine
WIDTH, HEIGHT = 1100, 800
x, y = 400., 300.
speed = 0.5
Radius = 30
farbe_hintergrund, Farbe_Kreis = (0, 0, 0), (255, 255, 255)
    # (0, 0, 0) and (255, 255, 255) are RGB Codes
screen = pygame.display.set_mode((WIDTH, HEIGHT))
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            exit()
        #screen open until closed

    # Keys sind eine Liste True/False befehle der Tasten
    keys = pygame.key.get_pressed()

    if keys[pygame.K_LEFT]:
        x -= speed
    if keys[pygame.K_RIGHT]:
        x += speed
    if keys[pygame.K_UP]:
        y -= speed
    if keys[pygame.K_DOWN]:
        y += speed
        #movement

    x = max(Radius, min(x, WIDTH - Radius))
    y = max(Radius, min(y, HEIGHT - Radius))

    screen.fill(farbe_hintergrund)
    # (x,y) = mittelpunkt ; 30 = radius
    pygame.draw.circle(screen,Farbe_Kreis, (x, y), Radius)
    # "Zeichnet" den neuen Frame
    pygame.display.flip()
