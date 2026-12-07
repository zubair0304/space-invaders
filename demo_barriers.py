import pygame
from barriers import implement_every_barrier, COLOUR_OF_BARRIER,damage_barriers


# initalise pygame in order for the barriers demonstration
pygame.init()

SCREEN_WIDTH = 900
SCREEN_HEIGHT = 700

# make the window and create a title.
screen = pygame.display.set_mode((SCREEN_WIDTH,SCREEN_HEIGHT))
pygame.display.set_caption("Demonstration of Barrier")

# create four barriers before the game loop begins.
blocks = implement_every_barrier(SCREEN_WIDTH)

# generates a clock to control the frame rate
clock = pygame.time.Clock()
running = True

# let the demonstration keep running until the window is closed.
while running:
    for event in pygame.event.get():
# deal with the window when its closed
        if event.type == pygame.QUIT:
            running = False
        # activate a bullet impact using the mouse click
        if event.type == pygame.MOUSEBUTTONDOWN:
             mouse_x,mouse_y = event.pos    
        # make a bullet rectangle at the position of the mouse  
             bullet_rect = pygame.Rect(mouse_x,mouse_y,4,8)
        # see if theres a damaged block and remove it
             damage_barriers(blocks,bullet_rect)
            

     # make the screen clear and make it black       
    screen.fill((0,0,0))

     # draw the reamining green barrier blocks
    for block in blocks:
        pygame.draw.rect(screen,COLOUR_OF_BARRIER,block)

      # display the updated frame
    pygame.display.flip()
    # limit the frame to 60
    clock.tick(60)
    # shut the pygame when the window is closed
pygame.quit()

