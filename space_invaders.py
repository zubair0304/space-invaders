import array
import io
import math
import os
import random
import sys
import wave

import pygame

# ======================================================================
#  CONFIGURATION
# ======================================================================

SCREEN_WIDTH  = 800
SCREEN_HEIGHT = 600
FPS           = 60
TITLE         = "Space Invaders"
SAMPLE_RATE   = 22050

# ------------------------------- colours ------------------------------
BLACK             = (8, 8, 16)
WHITE             = (235, 235, 245)
STAR_COLOUR       = (70, 70, 110)
BARRIER_COLOUR    = (60, 220, 100)
PLAYER_COLOUR     = (90, 240, 140)
PLAYER_BULLET_COL = (255, 245, 140)
ALIEN_BULLET_COL  = (255, 90, 90)
SQUID_COLOUR      = (255, 120, 200)
CRAB_COLOUR       = (120, 220, 255)
OCTOPUS_COLOUR    = (255, 210, 90)
HUD_COLOUR        = (200, 205, 225)
DANGER_COLOUR     = (255, 90, 90)
BTN_BG_SELECTED   = (40, 45, 70)
BTN_BG_NORMAL     = (15, 15, 25)
BTN_BORDER_NORMAL = (60, 60, 90)

# ------------------------------- barriers -----------------------------
BARRIER_COUNT = 4
BARRIER_BLOCK = 8
BARRIER_TOP   = 420
BARRIER_BLAST = 14

# -------------------------------- fleet -------------------------------
FLEET_COLS       = 6
FLEET_ROW_LAYOUT = [
    ("squid",   1),
    ("crab",    1),
    ("octopus", 1),
]
FLEET_CELL_W     = 70
FLEET_CELL_H     = 50
FLEET_TOP        = 80
FLEET_MARGIN     = 18
FLEET_DROP       = 20
FLEET_BASE_SPEED = 55.0
FLEET_SPEED_GAIN = 130.0
FLEET_FLOOR      = BARRIER_TOP - 50

# -------------------------------- player ------------------------------
PLAYER_Y            = SCREEN_HEIGHT - 30
PLAYER_SPEED        = 360.0
PLAYER_LIVES        = 3
SHOOT_COOLDOWN      = 0.22
PLAYER_BULLET_SPEED = 760.0
RESPAWN_INVULN      = 2.0

# ----------------------------- alien bullets --------------------------
ALIEN_BULLET_SPEED = 320.0
MAX_ALIEN_BULLETS  = 6

# ------------------------------ sprites -------------------------------
SQUID_PATTERN = [
    "...XX...", "..XXXX..", ".XXXXXX.", "XX.XX.XX",
    "XXXXXXXX", "..X..X..", ".X.XX.X.", "X.X..X.X",
]
CRAB_PATTERN = [
    "..X.....X..", "...X...X...", "..XXXXXXX..", ".XX.XXX.XX.",
    "XXXXXXXXXXX", "X.XXXXXXX.X", "X.X.....X.X", "...XX.XX...",
]
OCTOPUS_PATTERN = [
    "....XXXX....", ".XXXXXXXXXX.", "XXXXXXXXXXXX", "XXX..XX..XXX",
    "XXXXXXXXXXXX", "...XX..XX...", "..XX.XX.XX..", "XX........XX",
]
PLAYER_PATTERN = [
    ".....X.....", "....XXX....", "....XXX....", ".XXXXXXXXX.",
    "XXXXXXXXXXX", "XXXXXXXXXXX", "XXXXXXXXXXX", "XXXXXXXXXXX",
]
BARRIER_PATTERN = [
    "..XXXXX..", ".XXXXXXX.", "XXXXXXXXX",
    "XXXXXXXXX", "XXXXXXXXX", "XXX...XXX",
]

MENU_ITEMS = ["PLAY", "SETTINGS", "QUIT"]


def build_sprite(pattern, colour, scale):
    width  = max(len(row) for row in pattern)
    height = len(pattern)
    surface = pygame.Surface((width * scale, height * scale), pygame.SRCALPHA)
    for y, row in enumerate(pattern):
        for x, char in enumerate(row):
            if char == "X":
                surface.fill(colour, (x * scale, y * scale, scale, scale))
    return surface


# ======================================================================
#  SOUND SYNTHESIS (Sound Effects Only)
# ======================================================================

def _make_wav(frequency, duration, volume=0.3, wave_type="square", sweep=0.0):
    n_samples = int(SAMPLE_RATE * duration)
    samples   = array.array("h")
    fade      = max(1, int(SAMPLE_RATE * 0.01))

    for i in range(n_samples):
        t = i / SAMPLE_RATE
        f = frequency * (1.0 - sweep * (i / n_samples)) if sweep else frequency
        if wave_type == "square":
            value = 1.0 if math.sin(2 * math.pi * f * t) >= 0 else -1.0
        elif wave_type == "noise":
            value = random.uniform(-1.0, 1.0)
        else:
            value = math.sin(2 * math.pi * f * t)

        env = 1.0
        if i < fade: env = i / fade
        elif i > n_samples - fade: env = (n_samples - i) / fade

        sample = max(-1.0, min(1.0, value)) * volume * env
        samples.append(int(sample * 32767))

    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(samples.tobytes())
    buf.seek(0)
    return buf

def _load_sound(frequency, duration, **kwargs):
    try:
        return pygame.mixer.Sound(file=_make_wav(frequency, duration, **kwargs))
    except Exception:
        return None


# ======================================================================
#  SETTINGS
# ======================================================================

class Settings:
    DIFFICULTIES = ["EASY", "NORMAL", "HARD"]
    DIFFICULTY_TUNING = {
        "EASY":   {"fleet_speed": 0.70, "alien_bullet_speed": 0.75, "fire_rate": 1.50},
        "NORMAL": {"fleet_speed": 1.00, "alien_bullet_speed": 1.00, "fire_rate": 1.00},
        "HARD":   {"fleet_speed": 1.35, "alien_bullet_speed": 1.30, "fire_rate": 0.70},
    }
    PLAYER_SPEEDS = [0.70, 1.00, 1.35]
    SPEED_NAMES   = ["SLOW", "NORMAL", "FAST"]

    def __init__(self):
        self.difficulty  = "NORMAL"
        self.lives       = PLAYER_LIVES
        self.speed_index = 1

    @property
    def tuning(self):
        return self.DIFFICULTY_TUNING[self.difficulty]

    @property
    def player_speed_mult(self):
        return self.PLAYER_SPEEDS[self.speed_index]


# ======================================================================
#  GAME OBJECTS
# ======================================================================

class Bullet:
    def __init__(self, centre_x, centre_y, velocity_y, width, height, colour):
        self.rect = pygame.Rect(0, 0, width, height)
        self.rect.centerx = int(centre_x)
        self.rect.centery = int(centre_y)
        self.velocity_y = velocity_y
        self.colour = colour

    def update(self, dt):
        self.rect.y += self.velocity_y * dt

    def is_off_screen(self):
        return self.rect.bottom < -20 or self.rect.top > SCREEN_HEIGHT + 20

    def draw(self, surface):
        pygame.draw.rect(surface, self.colour, self.rect, border_radius=2)


class Invader:
    def __init__(self, kind, sprite, points, centre, col, row):
        self.kind   = kind
        self.sprite = sprite
        self.points = points
        self.rect   = sprite.get_rect(center=centre)
        self.col    = col
        self.row    = row


class Player:
    def __init__(self, sprite, centre_x, bottom_y, speed=PLAYER_SPEED):
        self.sprite       = sprite
        self.rect         = sprite.get_rect(midbottom=(centre_x, bottom_y))
        self.speed        = speed
        self.invulnerable = 0.0
        self.cooldown     = 0.0

    def respawn(self, centre_x, bottom_y):
        self.rect.midbottom = (centre_x, bottom_y)
        self.invulnerable   = RESPAWN_INVULN
        self.cooldown       = 0.0


# ======================================================================
#  THE GAME
# ======================================================================

class SpaceInvaders:

    def __init__(self):
        pygame.mixer.pre_init(SAMPLE_RATE, -16, 2, 512) 
        pygame.init()
        pygame.mixer.set_num_channels(8) 
        pygame.display.set_caption(TITLE)

        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock  = pygame.time.Clock()

        font_path = "retro_font.ttf"
        if os.path.exists(font_path):
            self.font_big   = pygame.font.Font(font_path, 40)
            self.font_med   = pygame.font.Font(font_path, 22)
            self.font_small = pygame.font.Font(font_path, 14)
        else:
            self.font_big   = pygame.font.SysFont("couriernew", 40, bold=True)
            self.font_med   = pygame.font.SysFont("couriernew", 22, bold=True)
            self.font_small = pygame.font.SysFont("couriernew", 14, bold=True)

        self.sprites = {
            "squid":   build_sprite(SQUID_PATTERN,   SQUID_COLOUR,   3),
            "crab":    build_sprite(CRAB_PATTERN,    CRAB_COLOUR,    3),
            "octopus": build_sprite(OCTOPUS_PATTERN, OCTOPUS_COLOUR, 3),
        }
        self.player_sprite = build_sprite(PLAYER_PATTERN, PLAYER_COLOUR, 4)

        self.stars = [(random.randrange(SCREEN_WIDTH),
                       random.randrange(SCREEN_HEIGHT),
                       random.choice((1, 1, 1, 2)))
                      for _ in range(90)]

        self._init_sounds()
        self._init_bg_music()

        self.settings       = Settings()
        self.menu_index     = 0
        self.settings_index = 0

        self.reset()
        self.state = "menu"
        
        # Starts the music immediately on launch
        self.start_music()

    def _init_sounds(self):
        self.sounds = {}
        try:
            if pygame.mixer.get_init() is None:
                pygame.mixer.init(frequency=SAMPLE_RATE, size=-16, channels=2, buffer=512)

            self.sounds["shoot"] = _load_sound(920, 0.06, volume=0.25, wave_type="square", sweep=0.4)
            self.sounds["invader_die"] = _load_sound(240, 0.14, volume=0.35, wave_type="noise", sweep=0.7)
            self.sounds["main_invader_die"] = _load_sound(180, 0.32, volume=0.40, wave_type="square", sweep=0.85)
            self.sounds["player_die"] = _load_sound(320, 0.40, volume=0.40, wave_type="noise", sweep=0.9)
            self.sounds = {k: v for k, v in self.sounds.items() if v is not None}
        except pygame.error:
            pass

    def _init_bg_music(self):
        self.has_external_music = False
        try:
            if pygame.mixer.get_init() is None:
                return
            
            # Look strictly for theme_song.mp3 or theme_song.wav
            if os.path.exists("theme_song.mp3"):
                pygame.mixer.music.load("theme_song.mp3")
                pygame.mixer.music.set_volume(0.4) 
                self.has_external_music = True
                print(">>> MUSIC FOUND: theme_song.mp3 loaded successfully! <<<")
            elif os.path.exists("theme_song.wav"):
                pygame.mixer.music.load("theme_song.wav")
                pygame.mixer.music.set_volume(0.4)
                self.has_external_music = True
                print(">>> MUSIC FOUND: theme_song.wav loaded successfully! <<<")
            else:
                print(">>> ERROR: theme_song.mp3 was NOT found in the folder. <<<")
                print(">>> Please check that the file is named exactly 'theme_song.mp3' <<<")
        except Exception as e:
            print(f">>> ERROR loading music: {e} <<<")

    def start_music(self):
        try:
            if pygame.mixer.get_init() is None:
                return
            if self.has_external_music:
                pygame.mixer.music.play(-1) # -1 means loop forever
        except Exception:
            pass

    def _play(self, name):
        snd = self.sounds.get(name)
        if snd is not None:
            snd.play()

    def reset(self):
        self.score  = 0
        self.lives  = self.settings.lives
        self.player = Player(self.player_sprite, SCREEN_WIDTH // 2, PLAYER_Y,
                             PLAYER_SPEED * self.settings.player_speed_mult)

        self.player_bullets = []
        self.alien_bullets  = []
        self.invaders       = self.create_fleet()
        self.total_invaders = len(self.invaders)

        self.fleet_direction = 1
        self.fleet_speed     = FLEET_BASE_SPEED
        self.invader_fire_timer = 1.6
        self.barriers           = self.create_barriers()

        self.restart_delay = 0.8
        self.state         = "playing"

    def create_fleet(self):
        start_x   = (SCREEN_WIDTH - FLEET_COLS * FLEET_CELL_W) // 2
        invaders  = []
        row_index = 0

        for kind, row_count in FLEET_ROW_LAYOUT:
            sprite = self.sprites[kind]
            for _ in range(row_count):
                for col in range(FLEET_COLS):
                    centre = (start_x + col * FLEET_CELL_W + FLEET_CELL_W // 2,
                              FLEET_TOP + row_index * FLEET_CELL_H + FLEET_CELL_H // 2)
                    invaders.append(Invader(kind, sprite, 1, centre, col, row_index))
                row_index += 1
        return invaders

    def create_barriers(self):
        cols  = len(BARRIER_PATTERN[0])
        width = cols * BARRIER_BLOCK
        spacing = (SCREEN_WIDTH - BARRIER_COUNT * width) / (BARRIER_COUNT + 1)

        barriers = []
        for index in range(BARRIER_COUNT):
            left = spacing + index * (width + spacing)
            blocks = []
            for r, row in enumerate(BARRIER_PATTERN):
                for c, char in enumerate(row):
                    if char == "X":
                        blocks.append(pygame.Rect(left + c * BARRIER_BLOCK,
                                                  BARRIER_TOP + r * BARRIER_BLOCK,
                                                  BARRIER_BLOCK, BARRIER_BLOCK))
            barriers.append(blocks)
        return barriers

    def handle_keydown(self, key):
        if self.state == "menu":
            if key == pygame.K_UP:
                self.menu_index = (self.menu_index - 1) % len(MENU_ITEMS)
            elif key == pygame.K_DOWN:
                self.menu_index = (self.menu_index + 1) % len(MENU_ITEMS)
            elif key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                return self.activate_menu_item()
            elif key == pygame.K_ESCAPE:
                return False

        elif self.state == "settings":
            rows = self.setting_rows()
            if key == pygame.K_UP:
                self.settings_index = (self.settings_index - 1) % len(rows)
            elif key == pygame.K_DOWN:
                self.settings_index = (self.settings_index + 1) % len(rows)
            elif key == pygame.K_LEFT:
                self.change_setting(-1)
            elif key == pygame.K_RIGHT:
                self.change_setting(+1)
            elif key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                if self.settings_index == len(rows) - 1:
                    self.state = "menu"
            elif key == pygame.K_ESCAPE:
                self.state = "menu"

        elif self.state == "playing":
            if key == pygame.K_ESCAPE:
                self.state = "paused"
            elif key == pygame.K_r:
                self.reset()

        elif self.state == "paused":
            if key == pygame.K_ESCAPE:
                self.state = "playing"
            elif key == pygame.K_r:
                self.reset()
            elif key == pygame.K_q:
                self.state = "menu"

        else:
            if key == pygame.K_SPACE and self.restart_delay <= 0:
                self.reset()
            elif key == pygame.K_ESCAPE:
                self.state = "menu"
        return True

    def activate_menu_item(self):
        choice = MENU_ITEMS[self.menu_index]
        if choice == "PLAY":
            self.reset()
        elif choice == "SETTINGS":
            self.settings_index = 0
            self.state = "settings"
        elif choice == "QUIT":
            return False
        return True

    def setting_rows(self):
        s = self.settings
        return [
            ("DIFFICULTY",   s.difficulty),
            ("LIVES",        str(s.lives)),
            ("PLAYER SPEED", Settings.SPEED_NAMES[s.speed_index]),
            ("BACK",         ""),
        ]

    def change_setting(self, direction):
        s = self.settings
        if self.settings_index == 0:
            order = Settings.DIFFICULTIES
            i = order.index(s.difficulty)
            s.difficulty = order[(i + direction) % len(order)]
        elif self.settings_index == 1:
            s.lives = max(1, min(5, s.lives + direction))
        elif self.settings_index == 2:
            s.speed_index = max(0, min(len(Settings.PLAYER_SPEEDS) - 1,
                                       s.speed_index + direction))

    def run(self):
        running = True
        while running:
            dt = min(self.clock.tick(FPS) / 1000.0, 1 / 30)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if not self.handle_keydown(event.key):
                        running = False

            self.update(dt)
            self.draw()
            pygame.display.flip()

        pygame.quit()
        sys.exit()

    def update(self, dt):
        if self.state != "playing":
            self.restart_delay = max(0.0, self.restart_delay - dt)
            return

        self.update_player(dt)
        self.update_bullets(dt)
        self.update_fleet(dt)
        self.update_invader_fire(dt)
        self.check_collisions()

    def update_player(self, dt):
        keys = pygame.key.get_pressed()
        direction = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            direction -= 1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            direction += 1

        self.player.rect.x += direction * self.player.speed * dt
        if self.player.rect.left < 12: self.player.rect.left = 12
        if self.player.rect.right > SCREEN_WIDTH - 12: self.player.rect.right = SCREEN_WIDTH - 12

        self.player.cooldown = max(0.0, self.player.cooldown - dt)
        if self.player.invulnerable > 0:
            self.player.invulnerable = max(0.0, self.player.invulnerable - dt)

        if keys[pygame.K_SPACE] and self.player.cooldown <= 0:
            self.fire_player_bullet()

    def fire_player_bullet(self):
        self.player_bullets.append(
            Bullet(self.player.rect.centerx, self.player.rect.top - 8, -PLAYER_BULLET_SPEED, 5, 16, PLAYER_BULLET_COL)
        )
        self.player.cooldown = SHOOT_COOLDOWN
        self._play("shoot")

    def update_bullets(self, dt):
        for b in self.player_bullets: b.update(dt)
        self.player_bullets = [b for b in self.player_bullets if not b.is_off_screen()]
        for b in self.alien_bullets: b.update(dt)
        self.alien_bullets = [b for b in self.alien_bullets if not b.is_off_screen()]

    def update_fleet(self, dt):
        if not self.invaders: return

        remaining  = len(self.invaders) / self.total_invaders
        base_speed = FLEET_BASE_SPEED + (1.0 - remaining) * FLEET_SPEED_GAIN
        self.fleet_speed = base_speed * self.settings.tuning["fleet_speed"]

        step = self.fleet_direction * self.fleet_speed * dt
        for inv in self.invaders: inv.rect.x += step

        left  = min(inv.rect.left  for inv in self.invaders)
        right = max(inv.rect.right for inv in self.invaders)

        if left < FLEET_MARGIN or right > SCREEN_WIDTH - FLEET_MARGIN:
            for inv in self.invaders: inv.rect.x -= step
            lowest = max(inv.rect.bottom for inv in self.invaders)
            if lowest + FLEET_DROP >= FLEET_FLOOR:
                self.state = "gameover"
            else:
                for inv in self.invaders: inv.rect.y += FLEET_DROP
            self.fleet_direction *= -1

    def update_invader_fire(self, dt):
        if not self.invaders: return
        self.invader_fire_timer -= dt
        if self.invader_fire_timer > 0: return

        self.invader_fire()
        remaining = len(self.invaders) / self.total_invaders
        rate = self.settings.tuning["fire_rate"]
        self.invader_fire_timer = random.uniform((0.55 + 0.55 * remaining) * rate,
                                                 (1.20 + 1.20 * remaining) * rate)

    def invader_fire(self):
        if len(self.alien_bullets) >= MAX_ALIEN_BULLETS: return
        columns = {}
        for inv in self.invaders: columns.setdefault(inv.col, []).append(inv)
        shooter = max(random.choice(list(columns.values())), key=lambda i: i.rect.bottom)
        speed = ALIEN_BULLET_SPEED * self.settings.tuning["alien_bullet_speed"]
        self.alien_bullets.append(Bullet(shooter.rect.centerx, shooter.rect.bottom + 6, speed, 6, 16, ALIEN_BULLET_COL))

    def check_collisions(self):
        self.resolve_player_bullets()
        self.resolve_alien_bullets()
        if not self.invaders: self.state = "win"
        for inv in self.invaders:
            if inv.rect.bottom >= self.player.rect.top - 10:
                self.state = "gameover"
                break

    def resolve_player_bullets(self):
        for bullet in list(self.player_bullets):
            target = next((inv for inv in self.invaders if bullet.rect.colliderect(inv.rect)), None)
            if target:
                self.invaders.remove(target)
                self.score += target.points
                self.player_bullets.remove(bullet)
                self._play("main_invader_die" if target.kind == "squid" else "invader_die")
                continue
            if self.damage_barriers(bullet.rect):
                self.player_bullets.remove(bullet)

    def resolve_alien_bullets(self):
        for bullet in list(self.alien_bullets):
            if self.damage_barriers(bullet.rect):
                self.alien_bullets.remove(bullet)
                continue
            if self.player.invulnerable > 0: continue
            if self.player.rect.colliderect(bullet.rect):
                self.alien_bullets.remove(bullet)
                self.lose_life()

    def damage_barriers(self, rect):
        for blocks in self.barriers:
            for block in blocks:
                if rect.colliderect(block):
                    self.explode_barrier(blocks, block.center)
                    return True
        return False

    def explode_barrier(self, blocks, centre):
        cx, cy = centre
        blocks[:] = [b for b in blocks if math.hypot(b.centerx - cx, b.centery - cy) > BARRIER_BLAST]

    def lose_life(self):
        self.lives -= 1
        self.alien_bullets.clear()
        self._play("player_die")
        if self.lives <= 0:
            self.lives = 0
            self.state = "gameover"
        else:
            self.player.respawn(SCREEN_WIDTH // 2, PLAYER_Y)
        self.restart_delay = 0.8

    def _format_score(self, value):
        return "0" if value == 0 else f"{value:02d}"

    def draw(self):
        self.screen.fill(BLACK)
        for x, y, size in self.stars:
            self.screen.fill(STAR_COLOUR, (x, y, size, size))

        if self.state == "menu":
            self.draw_menu()
            return
        if self.state == "settings":
            self.draw_settings()
            return

        for blocks in self.barriers:
            for block in blocks:
                pygame.draw.rect(self.screen, BARRIER_COLOUR, block)
        for inv in self.invaders:
            self.screen.blit(inv.sprite, inv.rect)
        for b in self.player_bullets: b.draw(self.screen)
        for b in self.alien_bullets: b.draw(self.screen)

        if self.player.invulnerable <= 0 or int(self.player.invulnerable * 12) % 2 == 0:
            self.screen.blit(self.player_sprite, self.player.rect)

        self.draw_hud()

        if self.state == "paused":
            self.draw_pause_overlay()
        elif self.state != "playing":
            self.draw_overlay()

    def draw_hud(self):
        score = self.font_med.render(f"SCORE {self._format_score(self.score)}", True, HUD_COLOUR)
        self.screen.blit(score, (22, 16))

        label = self.font_small.render("LIVES", True, HUD_COLOUR)
        self.screen.blit(label, (SCREEN_WIDTH - 180, 22))

        bat_x = SCREEN_WIDTH - 110
        bat_y = 16
        bat_w = 90
        bat_h = 26
        
        pygame.draw.rect(self.screen, HUD_COLOUR, (bat_x, bat_y, bat_w, bat_h), width=2, border_radius=4)
        pygame.draw.rect(self.screen, HUD_COLOUR, (bat_x + bat_w, bat_y + 8, 4, 10), border_radius=2)

        total_slots = self.settings.lives
        inner_pad = 4
        available_w = bat_w - (inner_pad * 2)
        available_h = bat_h - (inner_pad * 2)
        
        if total_slots > 0:
            segment_w = (available_w - (total_slots - 1) * 2) / total_slots
            
            for i in range(total_slots):
                seg_x = bat_x + inner_pad + i * (segment_w + 2)
                seg_rect = pygame.Rect(seg_x, bat_y + inner_pad, segment_w, available_h)
                
                if i < self.lives:
                    pygame.draw.rect(self.screen, PLAYER_COLOUR, seg_rect, border_radius=1)
                else:
                    pygame.draw.rect(self.screen, STAR_COLOUR, seg_rect, width=1, border_radius=1)

        pygame.draw.line(self.screen, (40, 40, 70), (0, 62), (SCREEN_WIDTH, 62), 2)

    def draw_menu(self):
        title = self.font_big.render("SPACE INVADERS", True, PLAYER_COLOUR)
        self.screen.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, 130)))

        endgame_text = "0.02 -> ENDGAME"
        text_surf = self.font_med.render(endgame_text, True, WHITE)
        shadow_surf = self.font_med.render(endgame_text, True, BLACK)
        
        text_rect = text_surf.get_rect(center=(SCREEN_WIDTH // 2, 190))
        
        self.screen.blit(shadow_surf, (text_rect.x + 2, text_rect.y + 2))
        self.screen.blit(shadow_surf, (text_rect.x - 2, text_rect.y - 2))
        self.screen.blit(text_surf, text_rect)

        for i, item in enumerate(MENU_ITEMS):
            selected = (i == self.menu_index)
            colour   = PLAYER_BULLET_COL if selected else HUD_COLOUR
            
            btn_width = 220
            btn_height = 50
            btn_rect = pygame.Rect(0, 0, btn_width, btn_height)
            btn_rect.center = (SCREEN_WIDTH // 2, 300 + i * 70)
            
            if selected:
                pygame.draw.rect(self.screen, BTN_BG_SELECTED, btn_rect, border_radius=8)
                pygame.draw.rect(self.screen, PLAYER_BULLET_COL, btn_rect, width=2, border_radius=8)
                text = f"> {item} <"
            else:
                pygame.draw.rect(self.screen, BTN_BG_NORMAL, btn_rect, border_radius=8)
                pygame.draw.rect(self.screen, BTN_BORDER_NORMAL, btn_rect, width=2, border_radius=8)
                text = item

            label = self.font_med.render(text, True, colour)
            self.screen.blit(label, label.get_rect(center=btn_rect.center))

    def draw_settings(self):
        title = self.font_big.render("SETTINGS", True, PLAYER_COLOUR)
        self.screen.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, 60)))

        inst_title = self.font_med.render("HOW TO PLAY", True, SQUID_COLOUR)
        self.screen.blit(inst_title, (50, 150))
        
        instructions = [
            "MOVE : LEFT / RIGHT ARROWS",
            "SHOOT: HOLD SPACEBAR",
            "PAUSE: ESC KEY",
            "",
            "DESTROY ALL INVADERS",
            "TO WIN. DON'T LET THEM",
            "REACH THE BOTTOM!"
        ]
        for i, line in enumerate(instructions):
            txt = self.font_small.render(line, True, HUD_COLOUR)
            self.screen.blit(txt, (50, 190 + i * 25))

        set_title = self.font_med.render("GAME SETTINGS", True, SQUID_COLOUR)
        self.screen.blit(set_title, (450, 150))

        rows = self.setting_rows()
        for i, (label_text, value_text) in enumerate(rows):
            selected = (i == self.settings_index)
            colour   = PLAYER_BULLET_COL if selected else HUD_COLOUR
            y        = 190 + i * 40

            if selected:
                cursor = self.font_small.render(">", True, PLAYER_BULLET_COL)
                self.screen.blit(cursor, (430, y))

            label = self.font_small.render(label_text, True, colour)
            self.screen.blit(label, (460, y))

            if value_text:
                display_val = f"< {value_text} >" if selected else value_text
                value = self.font_small.render(display_val, True, colour)
                self.screen.blit(value, (650 - value.get_width(), y))

        hint = self.font_small.render("UP/DOWN TO NAVIGATE  |  LEFT/RIGHT TO CHANGE  |  ESC TO GO BACK", True, HUD_COLOUR)
        self.screen.blit(hint, hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 40)))

    def draw_pause_overlay(self):
        veil = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        veil.fill((0, 0, 0, 175))
        self.screen.blit(veil, (0, 0))

        title = self.font_big.render("PAUSED", True, WHITE)
        self.screen.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 60)))

        lines = ["ESC   RESUME", "R     RESTART", "Q     MAIN MENU"]
        for i, line in enumerate(lines):
            text = self.font_small.render(line, True, HUD_COLOUR)
            self.screen.blit(text, text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 10 + i * 34)))

    def draw_overlay(self):
        veil = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        veil.fill((0, 0, 0, 175))
        self.screen.blit(veil, (0, 0))

        if self.state == "win":
            title, colour = "YOU WIN!", (120, 255, 150)
        else:
            title, colour = "GAME OVER", (255, 90, 90)

        text = self.font_big.render(title, True, colour)
        self.screen.blit(text, text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 70)))

        score_text = f"FINAL SCORE  {self._format_score(self.score)}"
        score = self.font_med.render(score_text, True, WHITE)
        self.screen.blit(score, score.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 5)))

        if self.restart_delay <= 0:
            prompt = self.font_small.render("SPACE  PLAY AGAIN      ESC  MAIN MENU", True, HUD_COLOUR)
            self.screen.blit(prompt, prompt.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 70)))


if __name__ == "__main__":
    SpaceInvaders().run()