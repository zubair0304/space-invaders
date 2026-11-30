import unittest
import pygame
from barriers import implement_every_barrier,damage_barriers

class TestingforBarriers(unittest.TestCase):
       def test_barrier_created(self):
           blocks = implement_every_barrier(900)
           self.assertEqual(len(blocks),176)

       def test_collision_of_bullets(self):
           blocks = implement_every_barrier(900)
           bullet = pygame.Rect(122,530,4,8)
           self.assertTrue(damage_barriers(blocks,bullet))
           self.assertEqual(len(blocks), 175)

       def test_missed_bullet(self):
            blocks = implement_every_barrier(900)
            bullet = pygame.Rect(0,0,4,8)
            self.assertFalse(damage_barriers(blocks,bullet))
            self.assertEqual(len(blocks), 176)

       def test_repeat_of_damage(self):
             blocks = implement_every_barrier(900)
             bullet1 = pygame.Rect(122,530,4,8)
             bullet2 = pygame.Rect(130,530,4,8)
             self.assertTrue(damage_barriers(blocks,bullet1))
             self.assertTrue(damage_barriers(blocks,bullet2))
             self.assertEqual(len(blocks),174)

       def test_barrier_empty(self):
            blocks = []
            bullet = pygame.Rect(122,520,4,8)
            self.assertFalse(damage_barriers(blocks,bullet))
            self.assertEqual(len(blocks),0)



      