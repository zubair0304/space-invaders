import pygame
from barriers import implement_every_barrier, COLOUR_OF_BARRIER,damage_barriers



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

        if event.type == pygame.MOUSEBUTTONDOWN:
             mouse_x,mouse_y = event.pos    
             bullet_rect = pygame.Rect(mouse_x,mouse_y,4,8)
             damage_barriers(blocks,bullet_rect)
            
            
    screen.fill((0,0,0))

    for block in blocks:
        pygame.draw.rect(screen,COLOUR_OF_BARRIER,block)


    pygame.display.flip()
    clock.tick(60)
pygame.quit()

