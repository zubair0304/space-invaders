import pygame
from barriers import implement_every_barrier, COLOUR_OF_BARRIER

pygame.init()

SCREEN_WIDTH = 900
SCREEN_HEIGHT = 700

screen = pygame.display.set_mode((SCREEN_WIDTH,SCREEN_HEIGHT))
pygame.display.set_caption("Demonstration of Barrier")

blocks = implement_every_barrier(SCREEN_WIDTH)

clock = pygame.time.Clock()
running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    screen.fill((0,0,0))

    for block in blocks:
        pygame.draw.rect(screen,COLOUR_OF_BARRIER,block)


    pygame.display.flip()
    clock.tick(60)
pygame.quit()

