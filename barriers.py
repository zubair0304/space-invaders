import pygame

#barrier configuration
BARRIER_COUNT = 4
SIZE_OF_BLOCK = 8
COLOUR_OF_BARRIER = (50,205,50)


# 0 repesents the empty space and 1 shows a solid barrier block
BARRIER_PATTERN = [
   "111111111",
   "111111111",
   "111111111",
   "111111111",
   "011000011",
   "011000011",
]

# calcuates the full width of one barrier in pixels
BARRIER_WIDTH = len(BARRIER_PATTERN[0]) * SIZE_OF_BLOCK
# barriers starting vertical position
BARRIER_TOP = 420

# Implementating a single barrier block
def implement_block(x,y):
    return pygame.Rect(x,y,SIZE_OF_BLOCK,SIZE_OF_BLOCK)


# Implement blocks for one barrier 
def implement_barrier(x,y):
    blocks = []

    for row in range (len(BARRIER_PATTERN)):
        for column in range (len(BARRIER_PATTERN[row])):
            if BARRIER_PATTERN[row][column] == "1":
               block_x = x + column * SIZE_OF_BLOCK
               block_y = y + row * SIZE_OF_BLOCK
               blocks.append(implement_block(block_x,block_y))

    return blocks


# Create all four barriers 
def implement_every_barrier(screen_width):
    blocks = []
    gap = (screen_width - BARRIER_COUNT * BARRIER_WIDTH) // (BARRIER_COUNT + 1)

    for i in range(BARRIER_COUNT):
        x = gap + i * (BARRIER_WIDTH + gap)
        blocks.extend(implement_barrier(x,BARRIER_TOP))
    return blocks 



# Check for bullet collision or damage
def damage_barriers(blocks,bullet_rect):
    for block in blocks[:]: 
        if block.colliderect(bullet_rect):
           blocks.remove(block)
           return True
    return False
                