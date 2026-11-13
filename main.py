from levels import LEVELS
import pygame
import asyncio
import time

pygame.init()
SCREENWIDTH, SCREENHEIGHT = 1280, 800
screen = pygame.display.set_mode((SCREENWIDTH, SCREENHEIGHT),pygame.SCALED | pygame.FULLSCREEN)
clock = pygame.time.Clock()
pygame.mouse.set_visible(False)
pygame.event.set_grab(False)
#---------------------------------------------------------------------------------------------------------------------
class Player:
    def __init__(self, x, y, filename, player_num):
        img = pygame.image.load(filename)
        self.scale = 0.25
        self.image = pygame.transform.scale(img, (int(img.get_width()*self.scale), int(img.get_height()*self.scale)))
        self.rect = self.image.get_rect()
        self.rect.bottom = y
        self.rect.left = x
        self.player_num = player_num

        self.x = float(self.rect.left)        #set as floats, rect loses accuracy as int()
        self.y = float(self.rect.bottom)
        self.dx = 0
        self.dy = 0
        self.is_moving_left = False
        self.is_moving_right = False
        self.is_in_air = False
        self.visible = True

        self.accel = 0.1      # how fast you speed up
        self.friction = 0.2   #how fast you slow down when no key is held                   ICE IS 0.02
        self.max_speed = 5     # top horizontal speed
        self.gravity = 0.3
        self.jump_acceleration = 10

    def spawn(self,x,y):                                                                    #spawn/respawn character to beginnign
            self.x, self.y = float(x), float(y)
            self.rect.left, self.rect.bottom = x, y
            self.dx, self.dy = 0, 0

    def jump(self):                                                                         #jump
        if not self.is_in_air: self.dy = -self.jump_acceleration

    def set_invisible(self): self.visible = True                                            #set players invisible  LEAVE DO NOT CHANGE PLEASE

    def set_visible(self): self.visible = False                                             #set players visible    LEAVE DO NOT CHANGE PLEASE

    def is_on_platform(self, platforms):                                                    #check for floors
        feet = pygame.Rect(self.rect.left, self.rect.bottom, self.rect.width, 1)
        for rect in platforms:
            if rect.colliderect(feet):
                return rect
            
    def is_touching_coin(self, coins):
        for coin_rect in coins.coins:
            if coin_rect.colliderect(self.rect) and coin_rect not in coins.collected_coins:
                return coin_rect

    def is_adjacent(self, rect1, rect2):
        if rect1.inflate(2,2).colliderect(rect2):
            game.reset_level()
            return

    def update(self, platforms, coins, kill_platforms, gates):
        if self.is_moving_left: self.dx -= self.accel                                       #movement physics based on keys
        if self.is_moving_right: self.dx += self.accel
            
        if self.is_moving_left == self.is_moving_right:                                     #movement when both keys or no keys (cancel out)
            if self.dx > 0:
                self.dx = max(0, self.dx - self.friction)
            elif self.dx < 0:
                self.dx = min(0, self.dx + self.friction)
        self.dx = max(-self.max_speed, min(self.max_speed, self.dx))

        self.x += self.dx                                                                   # x axis, and wall collision
        self.rect.left = round(self.x)
        for p in platforms:
            if self.rect.colliderect(p):
                if self.dx > 0:
                    self.rect.right = p.left
                elif self.dx < 0:
                    self.rect.left = p.right
                self.x = float(self.rect.left)
                self.dx = 0

        self.dy = min(self.dy + self.gravity, 15)                                           # cap fall speed (< wall thickness)
        self.y += self.dy
        self.rect.bottom = round(self.y)
        for p in platforms:
            if self.rect.colliderect(p):
                if self.dy > 0:
                    self.rect.bottom = p.top
                elif self.dy < 0:
                    self.rect.top = p.bottom
                self.y = float(self.rect.bottom)
                self.dy = 0

        grounded = self.is_on_platform(platforms)
        self.is_in_air = grounded is None
        if grounded and self.dy > 0:          
            self.dy = 0
            self.rect.bottom = grounded.top
            self.y = float(self.rect.bottom)

        if rect:= self.is_touching_coin(coins):                                             #collect coin
            coins.collect_coin(rect)

        for plat_rect in kill_platforms:                                                    #kill platforms
            self.is_adjacent(self.rect, plat_rect) 

        if self.rect.colliderect(gates.gates_rects[self.player_num][0]):                    #gates
            gates.players_in_rect[self.player_num]=1
        else:
            gates.players_in_rect[self.player_num]=0

    def draw(self):
        if self.visible:
            screen.blit(self.image, self.rect)
#---------------------------------------------------------------------------------------------------------------------
class MainScreen:
    def __init__(self):
        self.font = pygame.font.SysFont(None, 48)

    def draw(self):
        screen.fill((20, 20, 40))
        text = self.font.render("Press M to play/ESC to quit", True, (255, 255, 255))
        screen.blit(text, text.get_rect(center=(SCREENWIDTH // 2, SCREENHEIGHT // 2)))
#---------------------------------------------------------------------------------------------------------------------
class LevelScreen:
    def __init__(self):
        self.number_of_levels = len(LEVELS)
        self.number_of_screens = -(-self.number_of_levels // 5)   # trick for ceiling division (negate, floor, then negate again)
        self.current_screen = 0
        self.level_list = [i + 1 for i in range(self.number_of_levels)]
        self.current_rects = []
        self.font = pygame.font.SysFont(None, 48)
        self.small_font = pygame.font.SysFont(None, 24)
        self.box_size = 200
        self.box_gap = 40

    def get_clicked_level(self, pos):
        for rect, level_num in self.current_rects:
            if rect.collidepoint(pos):
                return level_num
        return None

    def draw_screen(self):
        screen.fill((20, 20, 40))
        self.current_screen = self.current_screen % self.number_of_screens
        start = self.current_screen * 5
        levels_on_screen = self.level_list[start:start + 5]
        self.current_rects = []
        for i in range(len(levels_on_screen)):
            level_num = levels_on_screen[i]
            x = 80 + (self.box_size + self.box_gap) * i
            y = 200 if i % 2 == 0 else 450
            rect = pygame.Rect(x, y, self.box_size, self.box_size)
            self.current_rects.append((rect, level_num))

            pygame.draw.rect(screen, (0, 0, 0), rect, 0, 50)
            hovered = rect.collidepoint(pygame.mouse.get_pos())
            pygame.draw.rect(screen, (255, 215, 0) if hovered else (255, 255, 255), rect, 3, 50)

            number = self.font.render(str(level_num), True, (255, 255, 255))
            screen.blit(number, number.get_rect(center=rect.center))

            name = self.small_font.render(LEVELS[level_num - 1]["name"], True, (200, 200, 200))
            screen.blit(name, name.get_rect(midbottom=(rect.centerx, rect.bottom - 15)))

        title = self.font.render("TiTlE sElEcTiOn ScReEn", True, (255, 255, 255))
        screen.blit(title, title.get_rect(center=(SCREENWIDTH/2, 100)))

        page_text = f"< page {self.current_screen + 1}/{self.number_of_screens} >     Backspace to go back"
        page = self.small_font.render(page_text, True, (200, 200, 200))
        screen.blit(page, page.get_rect(center=(SCREENWIDTH // 2, SCREENHEIGHT - 50)))
#---------------------------------------------------------------------------------------------------------------------
class Platforms:
    def __init__(self, level):
        walls = [
            pygame.Rect(-20, -10, 20, SCREENHEIGHT+20),           # left
            pygame.Rect(-10, SCREENHEIGHT, SCREENWIDTH+20, 20),   # bottom
            pygame.Rect(SCREENWIDTH, -10, 20, SCREENHEIGHT+20),   # right
            pygame.Rect(-10, -20, SCREENWIDTH+20, 20),            # top
        ]
        level_rects = [pygame.Rect(*p) for p in level["platforms"]]
        self.rects = walls + level_rects

    def draw_platforms(self):
        for rectangle in self.rects:
            pygame.draw.rect(screen, (0, 0, 0), rectangle)
#---------------------------------------------------------------------------------------------------------------------
class KillPlatforms:
    def __init__(self, level):
        self.rects = [pygame.Rect(*p) for p in level["kill platforms"]]

    def draw_platforms(self):
        for rectangle in self.rects:
            pygame.draw.rect(screen, (255, 0, 0), rectangle)
#---------------------------------------------------------------------------------------------------------------------
class Gates:
    def __init__(self, level):
        # [[player1 gate rect, image path], [player2 gate rect, image path]]
        self.gates_rects = [[pygame.Rect(rect), path] for rect, path in level["gates"]]
        self.ticks = 300                 # count to 300 (~3 seconds) time in a gate for each player
        self.font = pygame.font.SysFont(None, 48)
        self.players_in_rect = [0, 0]    # if both players in gate: +=1
        self.draw_scale = 1.
        self.images = []
        for rect, path in self.gates_rects:
            img = pygame.image.load(path).convert()
            size = (int(rect.width * self.draw_scale), int(rect.height * self.draw_scale))
            self.images.append(pygame.transform.scale(img, size))

    def update_ticks(self):
        if all(self.players_in_rect):
            self.ticks -= 1
        else:
            self.ticks = 300

    def draw_gates(self):
        for i in range(len(self.gates_rects)):
            image = self.images[i]
            gate_rect = self.gates_rects[i][0]
            screen.blit(image, image.get_rect(midbottom=gate_rect.midbottom))

    def print_time(self, level):
        self.update_ticks()
        if self.ticks != 300:
            seconds_left = self.ticks / 100
            text = self.font.render(f"{seconds_left:.1f}", True, (255, 255, 255))
            timer_area = pygame.Rect(level["gates timer pos"])
            screen.blit(text, text.get_rect(center=timer_area.center))
#---------------------------------------------------------------------------------------------------------------------
class Score:
    def __init__(self):
        self.coin_height = 50
        self.coin_width = 25
        self.score = 0
        self.collected_by_level = {}
        self.coins = []
        self.collected_coins = []
        self.font = pygame.font.SysFont(None, 48)

    def set_level(self, level, level_index):
        self.coins = [pygame.Rect(x, y, self.coin_width, self.coin_height) for x, y in level["coins"]]
        if level_index not in self.collected_by_level:
            self.collected_by_level[level_index] = []
        self.collected_coins = self.collected_by_level[level_index]

    def reset(self):
        self.score = 0
        for coins in self.collected_by_level.values():
            coins.clear()

    def reset_level(self):
        self.score -= len(self.collected_coins) * 25
        self.collected_coins.clear()

    def collect_coin(self, rect):
        if rect not in self.collected_coins:
            self.collected_coins.append(rect)
            self.score += 25

    def draw_coins(self):
        for rectangle in self.coins:
            if rectangle not in self.collected_coins:
                pygame.draw.rect(screen, (40, 190, 10), rectangle)

    def print_score(self, level):
        text = self.font.render(f"SCORE: {self.score}", True, (255, 255, 255))
        screen.blit(text, text.get_rect(center=level["score pos"]))
#---------------------------------------------------------------------------------------------------------------------
class Game:
    def __init__(self):
        self.player1 = Player(0, 0, "animations/blue_player.png", 0)
        self.player2 = Player(0, 0, "animations/red_player.png", 1)
        self.player_list = [self.player1, self.player2]
        self.menu = MainScreen()
        self.level_screen = LevelScreen()
        self.is_running = True
        self.previous_state = "level"
        self.state = "menu"                                                 # "menu", "playing", "level"
        self.score = Score()  
        self.level_index = 0
        self.load_level(0)
        self.printables = Printables()

    def load_level(self, index):
            self.level_index = index % len(LEVELS)      # wrap around after the last level
            self.level = LEVELS[self.level_index]
            self.bg = pygame.transform.scale(pygame.image.load(self.level["bg"]).convert(), (SCREENWIDTH,SCREENHEIGHT)) if self.level["bg_type"] == "file" else self.level["bg"]
            self.platforms = Platforms(self.level)
            self.kill_platforms = KillPlatforms(self.level)
            self.score.set_level(self.level, self.level_index)
            self.gates = Gates(self.level)
            self.player1.spawn(*self.level["spawns"]["p1"])
            self.player2.spawn(*self.level["spawns"]["p2"])

    def reset_level(self):
        self.score.reset_level()
        self.load_level(self.level_index)

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.is_running = False
            elif event.type in (pygame.KEYDOWN, pygame.KEYUP):
                down = event.type == pygame.KEYDOWN
                if event.key == pygame.K_a:     self.player1.is_moving_left = down
                if event.key == pygame.K_d:     self.player1.is_moving_right = down
                if event.key == pygame.K_LEFT:  self.player2.is_moving_left = down
                if event.key == pygame.K_RIGHT: self.player2.is_moving_right = down
                if down:
                    if event.key == pygame.K_r: self.reset_level()
                    if event.key == pygame.K_ESCAPE: self.is_running = False
                    if event.key == pygame.K_n and self.state == "playing": self.load_level(self.level_index + 1)
                    if event.key == pygame.K_m:
                        if self.state != "menu": self.previous_state = self.state; self.state = "menu"
                        else: temp = self.state; self.state = self.previous_state; self.previous_state = temp
                    if event.key == pygame.K_BACKSPACE:
                        if self.state != "level": self.previous_state = self.state; self.state = "level"
                        else: temp = self.state; self.state = self.previous_state; self.previous_state = temp
                    if self.state == "level": self.level_screen.current_screen += 1 if event.key == pygame.K_RIGHT else 0
                    if self.state == "level": self.level_screen.current_screen -= 1 if event.key == pygame.K_LEFT else 0
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.state == "level":
                level_num = self.level_screen.get_clicked_level(event.pos)
                if level_num is not None:
                    self.load_level(level_num - 1)      # level numbers start at 1, indexes at 0
                    self.previous_state = "level"
                    self.state = "playing"
        if self.state == "playing":
            keys = pygame.key.get_pressed()
            if keys[pygame.K_w]:  self.player1.jump()
            if keys[pygame.K_UP]: self.player2.jump()         

    def update(self):
        if self.state == "menu":
            self.menu.draw()
            pygame.mouse.set_visible(True)
            pygame.event.set_grab(False)
        elif self.state == "playing":
            pygame.mouse.set_visible(False)
            pygame.event.set_grab(True)
            self.printables.draw(self.level, self.bg, self.platforms, self.kill_platforms, self.score, self.player_list, self.gates)
            if self.gates.ticks <= 0:
                self.load_level(self.level_index + 1)
        elif self.state == "level":
            self.level_screen.draw_screen()
            pygame.mouse.set_visible(True)
            pygame.event.set_grab(False)
#---------------------------------------------------------------------------------------------------------------------
class Printables:
    def draw(self, level, bg, platforms, kill_platforms, score, players, gates):
        # order of printables = bg, plat, gates, kill plat, score, players
        
        screen.blit(bg, (0, 0)) if level["bg_type"] == "file" else screen.fill(bg)
        platforms.draw_platforms()
        gates.draw_gates()
        kill_platforms.draw_platforms()
        score.draw_coins()
        score.print_score(level)
        gates.print_time(level)
        for player in players:
            player.update(platforms.rects, score, kill_platforms.rects,gates)
            player.draw()     
#---------------------------------------------------------------------------------------------------------------------

game = Game()
while game.is_running:
    game.handle_events()
    game.update()
    pygame.display.update()
    clock.tick(101)
pygame.quit()