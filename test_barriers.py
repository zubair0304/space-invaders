
import pygame
from barriers import implement_every_barrier,damage_barriers


def test_barrier_created():
    blocks = implement_every_barrier(900)
    assert len(blocks) == 176

def test_collision_of_bullets():
           blocks = implement_every_barrier(900)
           bullet = pygame.Rect(122,530,4,8)
           assert damage_barriers(blocks,bullet)
           assert len(blocks) == 175

def test_missed_bullet():
    blocks = implement_every_barrier(900)
    bullet = pygame.Rect(0,0,4,8)
    assert not damage_barriers(blocks,bullet)
    assert len(blocks) == 176

def test_repeat_of_damage():
    blocks = implement_every_barrier(900)
    bullet1 = pygame.Rect(122,530,4,8)
    bullet2 = pygame.Rect(130,530,4,8)
    assert damage_barriers(blocks,bullet1)
    assert damage_barriers(blocks,bullet2)
    assert len(blocks) == 174

def test_barrier_empty():
    blocks = []
    bullet = pygame.Rect(122,520,4,8)
    assert not damage_barriers(blocks,bullet)
    assert len(blocks) == 0



      