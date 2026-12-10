from levels import LEVELS, SCREENWIDTH, SCREENHEIGHT
from ssounds import ssounds
import pygame
import socket, select, json, time
import random
#---------------------------------------------------------------------------------------------------------------------
pygame.init()
screen = pygame.display.set_mode((SCREENWIDTH, SCREENHEIGHT),pygame.SCALED | pygame.FULLSCREEN) #
clock = pygame.time.Clock()
pygame.mouse.set_visible(False)
pygame.event.set_grab(False)
sounds = ssounds
#---------------------------------------------------------------------------------------------------------------------
font = pygame.font.SysFont(None, 48)
#---------------------------------------------------------------------------------------------------------------------
def draw_lines(lines, fill=True):
    if fill: screen.fill((20, 20, 40))
    for i, line in enumerate(lines):
        text = font.render(line, True, (255, 255, 255))
        screen.blit(text, text.get_rect(center=(SCREENWIDTH // 2, SCREENHEIGHT // 2 - 50 + i * 60)))
#---------------------------------------------------------------------------------------------------------------------
class DevMode:
    def __init__(self):
        self.state = True
#---------------------------------------------------------------------------------------------------------------------
class Network:
    def __init__(self):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.other = None
        self.last_heard = time.time()                                                       # time since last heard
        self.PORT = 50007

    def host(self):                                                                         # host listens on port
        self.sock.bind(("", self.PORT))

    def get_my_ip(self):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.connect(("8.8.8.8", 80))
            return sock.getsockname()[0]
        except OSError:
            return "not connected to a network"

    def check_for_player(self):                                                             # return when player 2 says hello (player 2 check)
        if select.select([self.sock], [], [], 0)[0]:
            data, address = self.sock.recvfrom(4096)
            self.other = address
            self.last_heard = time.time()
            self.send({"hello": True}) # reply for reverse on client
            return True
        return False

    def join(self, ip):                                                                     # client only
        self.sock.settimeout(1)
        for attempt in range(3):
            try:
                self.sock.sendto(json.dumps({"pneumonultramicroscopicsilicovolcanoconiosis": True}).encode(), (ip, self.PORT))
                data, address = self.sock.recvfrom(4096)                                    # wait a second for response
                self.other = address
                self.last_heard = time.time()
                self.sock.settimeout(None)
                return True
            except socket.timeout:                                                          #try again
                continue
            except OSError:
                return False
        return False

    def send(self, data):                                                                   # send messages
        self.sock.sendto(json.dumps(data).encode(), self.other)

    def receive(self):                                                                      # get messages
        newest = None
        while select.select([self.sock], [], [], 0)[0]:
            data, address = self.sock.recvfrom(4096)
            if address == self.other:
                newest = json.loads(data)
                self.last_heard = time.time()
        if time.time() - self.last_heard > 3:
            raise ConnectionError("no messages for 3 seconds, the other player left")
        return newest

    def close(self):
        self.sock.close()
#---------------------------------------------------------------------------------------------------------------------
class Player:
    def __init__(self, x, y, filename, player_num):
        img = pygame.image.load(filename).convert_alpha()                                   #convert_alpha makes it much faster to draw
        self.scale = 0.25
        self.image = pygame.transform.scale(img, (int(img.get_width()*self.scale), int(img.get_height()*self.scale)))
        self.rect = self.image.get_rect()
        self.player_num = player_num

        self.spawn(x, y)                                                                    #sets the rect position, x, y, dx and dy
        self.is_moving_left = False
        self.is_moving_right = False
        self.is_in_air = False
        self.visible = True
        self.remote = False                                                                 #True on the host for player 2: the client sends where it is

        self.accel = 0.1      # how fast you speed up
        self.friction = 0.2   #how fast you slow down when no key is held                   ICE IS 0.02
        self.max_speed = 5     # top horizontal speed
        self.gravity = 0.3
        self.jump_acceleration = 10

    def spawn(self,x,y):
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
        for coin_rect, colour in coins.rectcolour:
            if coin_rect.colliderect(self.rect) and coin_rect not in coins.collected_coins:
                if ["Silver", "Bronze"][self.player_num] == colour: return coin_rect

    def is_adjacent(self, rect1, rect2, colour):
        if rect1.inflate(2,2).colliderect(rect2):
            if colour == 2:
                game.reset_level()
            elif colour == 0 and self.player_num == 1:
                game.reset_level()
            elif colour == 1 and self.player_num == 0:
                game.reset_level()

    def update(self, platforms, coins, kill_platforms, gates):
        if not self.remote: self.move(platforms)
        self.interact(coins, kill_platforms, gates)

    def move(self, platforms):                                                              #physics: keys, gravity, walls and floors
        for p in platforms:
            if self.rect.colliderect(p):
                overlap = self.rect.clip(p)
                if overlap.width < overlap.height:
                    if self.rect.centerx < p.centerx: self.rect.right = p.left
                    else: self.rect.left = p.right
                    self.x = float(self.rect.left)
                elif self.rect.centery < p.centery:
                    self.rect.bottom = p.top
                    self.y = float(self.rect.bottom)
                else:
                    self.rect.top = p.bottom
                    self.y = float(self.rect.bottom)
                    self.dy = max(self.dy, 0)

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

    def interact(self, coins, kill_platforms, gates):                                       #coins, kill platforms and gates (online- only the host does it)
        if rect:= self.is_touching_coin(coins):
            coins.collect_coin(rect)

        for plat_rect, colour in kill_platforms:
            self.is_adjacent(self.rect, plat_rect, colour)

        gates.players_in_rect[self.player_num] = self.rect.colliderect(gates.gates_rects[self.player_num][0])

    def draw(self):
        if self.visible:
            screen.blit(self.image, self.rect)
#---------------------------------------------------------------------------------------------------------------------
class Button:
    def __init__(self, text, center, size):
        self.font = pygame.font.SysFont(None, 48)
        self.text = self.font.render(text, True, (255, 255, 255))
        self.rect = pygame.Rect(0, 0, *size)
        self.rect.center = center
        self.hovered = None

    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)

    def draw(self):
        pygame.draw.rect(screen, (0, 0, 0), self.rect, 0, 50)
        temp = self.hovered
        self.hovered = self.rect.collidepoint(pygame.mouse.get_pos())
        if not temp and self.hovered:
            sounds.play("hover")
        pygame.draw.rect(screen, (255, 215, 0) if self.hovered else (255, 255, 255), self.rect, 3, 50)
        screen.blit(self.text, self.text.get_rect(center=self.rect.center))
#---------------------------------------------------------------------------------------------------------------------
class MainScreen:
    def __init__(self):
        self.font = pygame.font.SysFont(None, 48)
        self.text = self.font.render("ESC to quit", True, (255, 255, 255))   #rendered once
        self.play_button = Button("PLAY", ((SCREENWIDTH // 2)-200, SCREENHEIGHT // 2), (200, 200))      #opens the level screen
        self.party_button = Button("ONLINE", ((SCREENWIDTH // 2)+200, SCREENHEIGHT // 2), (200, 200))

    def draw(self):
        screen.fill((20, 20, 40))
        self.play_button.draw(); self.party_button.draw()
        screen.blit(self.text, self.text.get_rect(center=(SCREENWIDTH // 2, SCREENHEIGHT // 2 + 175)))
#---------------------------------------------------------------------------------------------------------------------
class LevelScreen:
    def __init__(self):
        self.number_of_levels = len(LEVELS)
        self.number_of_screens = -(-self.number_of_levels // 5)   # trick for ceiling division (negate, floor, then negate again)
        self.current_screen = 0
        self.font = pygame.font.SysFont(None, 48)
        self.small_font = pygame.font.SysFont(None, 24)
        self.title = self.font.render("TiTlE sElEcTiOn ScReEn", True, (255, 255, 255))
        self.box_size = 200
        self.box_gap = 40

        self.buttons = []                                         # (button, level number, name text)
        for index, level in enumerate(LEVELS):
            i = index % 5
            x = 80 + (self.box_size + self.box_gap) * i
            y = 200 if i % 2 == 0 else 450
            center = (x + self.box_size // 2, y + self.box_size // 2)
            button = Button(str(index + 1), center, (self.box_size, self.box_size))
            name = self.small_font.render(level["name"], True, (200, 200, 200))
            self.buttons.append((button, index + 1, name))
        self.current_buttons = []

    def get_clicked_level(self, pos):
        for button, level_num, name in self.current_buttons:
            if button.is_clicked(pos):
                return level_num
        return None

    def draw_screen(self):
        screen.fill((20, 20, 40))
        self.current_screen = self.current_screen % self.number_of_screens
        start = self.current_screen * 5
        self.current_buttons = self.buttons[start:start + 5]

        for button, level_num, name in self.current_buttons:
            button.draw()                                         # box, hover colour, hover sound and number
            screen.blit(name, name.get_rect(midbottom=(button.rect.centerx, button.rect.bottom - 15)))

        screen.blit(self.title, self.title.get_rect(center=(SCREENWIDTH/2, 100)))

        page_text = f"< page {self.current_screen + 1}/{self.number_of_screens} >     ESC to go back"
        page = self.small_font.render(page_text, True, (200, 200, 200))
        screen.blit(page, page.get_rect(center=(SCREENWIDTH // 2, SCREENHEIGHT - 50)))
#---------------------------------------------------------------------------------------------------------------------
class EndScreen:
    def __init__(self):
        self.font = pygame.font.SysFont(None, 48)
        self.small_font = pygame.font.SysFont(None, 24)
        self.box = pygame.Rect((SCREENWIDTH/2)-200, (SCREENHEIGHT/2)-225, 400, 450)
        self.buttons = {
            "next": Button("NEXT LEVEL", (self.box.centerx, self.box.top + 190), (280, 60)),
            "retry": Button("RETRY", (self.box.centerx, self.box.top + 270), (280, 60)),
            "levels": Button("LEVELS", (self.box.centerx, self.box.top + 350), (280, 60)),
        }
        self.dim = pygame.Surface((SCREENWIDTH, SCREENHEIGHT))                                 #black layer to darken the level behind the box
        self.dim.set_alpha(150)
        self.background = None

    def open(self, title):
        self.title = self.font.render(title, True, (255, 255, 255))
        self.background = screen.copy()
        self.background.blit(self.dim, (0, 0))

    def get_clicked_button(self, pos):
        for name, button in self.buttons.items():
            if button.is_clicked(pos):
                return name
        return None

    def draw_endscreen(self, score):
        screen.blit(self.background, (0, 0))
        pygame.draw.rect(screen, (0, 0, 0), self.box, 0, 50)
        pygame.draw.rect(screen, (255, 255, 255), self.box, 3, 50)
        screen.blit(self.title, self.title.get_rect(center=(self.box.centerx, self.box.top + 60)))
        text = self.small_font.render(f"SCORE: {score}", True, (200, 200, 200))
        screen.blit(text, text.get_rect(center=(self.box.centerx, self.box.top + 110)))
        for button in self.buttons.values():
            button.draw()
#---------------------------------------------------------------------------------------------------------------------
class Platforms:
    def __init__(self, level):
        self.platform_moving = [None, None, None, None]
        walls = [
            pygame.Rect(-20, -10, 20, SCREENHEIGHT+20),           # left
            pygame.Rect(-10, SCREENHEIGHT, SCREENWIDTH+20, 20),   # bottom
            pygame.Rect(SCREENWIDTH, -10, 20, SCREENHEIGHT+20),   # right
            pygame.Rect(-10, -20, SCREENWIDTH+20, 20),            # top
        ]
        level_rects = []
        for platform in level["platforms"]:
            level_rects.append(pygame.Rect(*platform[0:4]))
            self.platform_moving.append(list(platform[4:8]) + [platform[1] if platform[6] == "updown" else platform[0], 1] if len(platform) == 8 else None) 
            #min,max,direction (updown/leftright), time
        self.rects = walls + level_rects

    def draw_platforms(self):
        for index,rectangle in enumerate(self.rects):
            if (id:=self.platform_moving[index]) != None:
                pixelsToMove = ((id[1]-id[0])/id[3])/101
                id[4] += pixelsToMove * id[5]
                if id[4] >= id[1]: id[4], id[5] = id[1], -1
                elif id[4] <= id[0]: id[4], id[5] = id[0], 1
                if id[2] == "updown":
                    rectangle.y = round(id[4])
                else:
                    rectangle.x = round(id[4])
            pygame.draw.rect(screen, (0, 0, 0), rectangle)
#---------------------------------------------------------------------------------------------------------------------    
class KillPlatforms:
    def __init__(self, level):
        self.kill_platforms = level["kill platforms"]
        self.rects = [[pygame.Rect(rect), colour] for rect, colour in zip(self.kill_platforms[::2], self.kill_platforms[1::2])]

    def draw_platforms(self):
        for rect, colour in self.rects:
            if colour == 0:
                pygame.draw.rect(screen, (0, 0, 255), rect)
            elif colour == 1:
                pygame.draw.rect(screen, (255, 0, 0), rect)
            elif colour == 2:
                pygame.draw.rect(screen, (0, 255, 0), rect)
#---------------------------------------------------------------------------------------------------------------------
class Gates:
    def __init__(self, level):
        # [[player1 gate rect, image path], [player2 gate rect, image path]]
        self.gates_rects = [[pygame.Rect(rect), path] for rect, path in level["gates"]]
        self.max_ticks = 300             # count to 300 (~3 seconds) time in a gate for each player
        self.ticks = self.max_ticks
        self.font = pygame.font.SysFont(None, 48)
        self.players_in_rect = [0, 0]    # if both players in gate: +=1
        self.draw_scale = 1.
        self.images = []
        for rect, path in self.gates_rects:
            img = pygame.image.load(path).convert()
            size = (int(rect.width * self.draw_scale), int(rect.height * self.draw_scale))
            self.images.append(pygame.transform.scale(img, size))

    def update_ticks(self):
        if all(self.players_in_rect):                                                                   #if both players are in the gate
            self.ticks -= 1
        else:
            self.ticks = self.max_ticks

    def draw_gates(self):
        for image, (gate_rect, path) in zip(self.images, self.gates_rects):
            screen.blit(image, image.get_rect(midbottom=gate_rect.midbottom))

    def print_time(self, level, simulate=True):
        if simulate: self.update_ticks()                                                               #client gets ticks from the host instead
        if self.ticks != self.max_ticks:
            seconds_left = self.ticks / 100
            text = self.font.render(f"{seconds_left:.1f}", True, (255, 255, 255))
            timer_area = pygame.Rect(level["gates timer pos"])
            screen.blit(text, text.get_rect(center=timer_area.center))
#---------------------------------------------------------------------------------------------------------------------
class Score:
    def __init__(self):
        self.coin_value = 25
        self.score = 0
        self.collected_by_level = {}
        self.coins = []
        self.coin_colours = []
        self.cframes = []
        self.collected_coins = []
        self.font = pygame.font.SysFont(None, 48)
        self.rectcolour = []
        self.scale = 0.05
        self.frames = {}                                                                 # {"Bronze": [30 images], "Silver": [30 images]}
        for colour, folder in (("Bronze", "FIRE"), ("Silver", "ICE")):                   # loaded ONCE here, not every frame
            self.frames[colour] = []
            for n in range(1, 31):
                img = pygame.image.load(f"animations/COIN_{folder}/{colour}_{n}.png").convert_alpha()
                size = (int(img.get_width() * self.scale), int(img.get_height() * self.scale))
                self.frames[colour].append(pygame.transform.scale(img, size))

    def set_level(self, level, level_index):
        self.coins = [pygame.Rect(0, 0, 30, 50) for x, y, z in level["coins"]]
        for coin, (x, y, z) in zip(self.coins, level["coins"]):
            coin.center = (x, y)                                                         # levels.py position = centre of the coin
        self.coin_colours = [z for x, y, z in level["coins"]]
        self.cframes = [random.randint(1, 30) for _ in self.coins]
        self.rectcolour = list(zip(self.coins, self.coin_colours))
        self.collected_coins = self.collected_by_level.setdefault(level_index, [])

    def reset(self):
        self.score = 0
        for coins in self.collected_by_level.values():
            coins.clear()

    def reset_level(self):
        self.score -= len(self.collected_coins) * self.coin_value
        self.collected_coins.clear()

    def collect_coin(self, rect):
        if rect not in self.collected_coins:
            self.collected_coins.append(rect)
            self.score += self.coin_value

    def draw_coins(self):
        for index, rectangle in enumerate(self.coins):
            image = self.frames[self.coin_colours[index]][int(round(self.cframes[index])) - 1]   # frame 1-30 -> list index 0-29
            self.cframes[index] += 0.1
            if self.cframes[index] >= 30: self.cframes[index] = 1
            if rectangle not in self.collected_coins:
                screen.blit(image, image.get_rect(center=rectangle.center))   # picture centred on the hitbox

    def print_score(self, level):
        text = self.font.render(f"SCORE: {self.score}", True, (255, 255, 255))
        screen.blit(text, text.get_rect(center=level["score pos"]))
#---------------------------------------------------------------------------------------------------------------------
class PartyScreen:
    def __init__(self):
        self.font = pygame.font.SysFont(None, 48)
        self.create_party_button = Button("CREATE PARTY", ((SCREENWIDTH // 2)-300, SCREENHEIGHT // 2), (300, 200))
        self.join_party_button = Button("JOIN PARTY", ((SCREENWIDTH // 2)+300, SCREENHEIGHT // 2), (300, 200))

    def draw(self):
        screen.fill((20,20,40))
        self.create_party_button.draw(); self.join_party_button.draw()
#---------------------------------------------------------------------------------------------------------------------
class Game:
    def __init__(self):
        self.player1 = Player(0, 0, "animations/blue_player.png", 0)
        self.player2 = Player(0, 0, "animations/red_player.png", 1)
        self.player_list = [self.player1, self.player2]
        self.menu = MainScreen()
        self.level_screen = LevelScreen()
        self.end_screen = EndScreen()
        self.party_screen = PartyScreen()
        self.printables = Printables()
        self.is_running = True
        self.state = "menu"                                                 # "menu", "level", "playing", "end", "party", "hosting", "joining", "client"
        self.score = Score()
        self.level_loads = 0
        self.load_level(0)
        self.mode = "solo"
        self.net = None
        self.ip_text = ""
        self.join_message = ""
        self.my_ip = ""
        self.host_state = "level"
        self.host_round = -1

    def load_level(self, index):
        self.level_loads += 1
        self.level_index = index % len(LEVELS)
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

    def leave_party(self):                                                  # back to solo, e.g. ESC or the other player left
        if self.net: self.net.close()
        self.net = None
        self.mode = "solo"
        self.state = "menu"
        self.player2.is_moving_left = self.player2.is_moving_right = False
        self.player2.remote = False

    def play_host_change_sound(self, old, new):                             # client copies the host's sounds
        if new == "end" and old == "playing":
            sounds.play("endlevel")
        elif new == "playing":
            sounds.play("opendoor")
        elif new == "level":
            sounds.play("closedoor")

    def update_network(self):                                               # run every frame when online
        try:
            if self.mode == "host":
                p2 = self.net.receive()
                if p2 and p2.get("round") == self.level_loads:
                    self.player2.spawn(p2["x"], p2["y"])
                self.net.send({
                    "state": self.state,
                    "level": self.level_index,
                    "round": self.level_loads,
                    "player1": [round(self.player1.x), round(self.player1.y)],
                    "score": self.score.score,
                    "coins": [i for i, coin in enumerate(self.score.coins) if coin in self.score.collected_coins],
                    "ticks": self.gates.ticks,
                    "platforms": [id[4:6] for id in self.platforms.platform_moving if id],
                })
            elif self.mode == "client":
                game_data = self.net.receive()
                if game_data and "state" in game_data:
                    old_state = self.host_state
                    self.host_state = game_data["state"]
                    if self.host_state != old_state:
                        self.play_host_change_sound(old_state, self.host_state)
                    if game_data["round"] != self.host_round:
                        self.host_round = game_data["round"]
                        self.load_level(game_data["level"])
                    self.player1.spawn(*game_data["player1"])
                    self.score.score = game_data["score"]
                    self.score.collected_coins[:] = [self.score.coins[i] for i in game_data["coins"]]
                    self.gates.ticks = game_data["ticks"]
                    moving = [id for id in self.platforms.platform_moving if id]
                    for id, (pos, way) in zip(moving, game_data.get("platforms", [])):
                        id[4], id[5] = pos, way

                if self.host_state == "playing":
                    keys = pygame.key.get_pressed()
                    self.player2.is_moving_left = keys[pygame.K_a] or keys[pygame.K_LEFT]
                    self.player2.is_moving_right = keys[pygame.K_d] or keys[pygame.K_RIGHT]
                    if keys[pygame.K_w] or keys[pygame.K_UP]: self.player2.jump()
                    self.player2.move(self.platforms.rects)
                self.net.send({"x": round(self.player2.x), "y": round(self.player2.y), "round": self.host_round})
        except OSError:                                                     # connection lost
            self.leave_party()
            sounds.play("closedoor")

    def go_forward(self, state):                                            # step closer to playing
        self.state = state
        sounds.play("opendoor")

    def go_back(self, state):                                               # step closer to the menu
        self.state = state
        sounds.play("closedoor")

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.is_running = False
            elif self.mode == "client":                                     # the host runs everything, client can only leave
                self.handle_client_event(event)
            elif self.state == "joining":                                   # typing the host's IP
                self.handle_join_typing(event)
            elif event.type in (pygame.KEYDOWN, pygame.KEYUP):
                self.handle_key(event)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self.handle_click(event.pos)

        if self.state == "playing":                                         # held keys: jumping
            keys = pygame.key.get_pressed()
            if keys[pygame.K_w]: self.player1.jump()
            if keys[pygame.K_UP] and self.mode == "solo": self.player2.jump()

    def handle_client_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.leave_party()
            self.go_back("menu")

    def handle_join_typing(self, event):
        if event.type != pygame.KEYDOWN:
            return
        if event.key == pygame.K_ESCAPE:
            self.go_back("party")
        elif event.key == pygame.K_BACKSPACE:
            self.ip_text = self.ip_text[:-1]
        elif event.key == pygame.K_RETURN:
            draw_lines(["Connecting..."]); pygame.display.update()
            self.net = Network()
            if self.net.join(self.ip_text):
                self.mode = "client"
                self.host_state = "level"
                self.host_round = -1
                self.go_forward("client")
            else:
                self.net.close()
                self.net = None
                self.join_message = "Couldn't connect, check the IP"
                sounds.play("closedoor")                                    # failed join
        elif event.unicode in list("0123456789."):
            self.ip_text += event.unicode

    def handle_key(self, event):
        down = event.type == pygame.KEYDOWN
        if event.key == pygame.K_a: self.player1.is_moving_left = down
        if event.key == pygame.K_d: self.player1.is_moving_right = down
        if self.mode == "solo":
            if event.key == pygame.K_LEFT:  self.player2.is_moving_left = down
            if event.key == pygame.K_RIGHT: self.player2.is_moving_right = down
        if not down:
            return

        if event.key == pygame.K_ESCAPE:
            self.handle_escape()
        elif self.state == "level":                                         # flip level pages
            if event.key == pygame.K_RIGHT: self.level_screen.current_screen += 1
            if event.key == pygame.K_LEFT:  self.level_screen.current_screen -= 1

    def handle_escape(self):                                                # (playing <-> end screen) -> level screen -> menu -> quit
        if self.state == "menu":                                            # menu -> quit
            self.is_running = False
        elif self.state == "playing":                                       # playing -> paused
            self.end_screen.open("PAUSED")
            self.state = "end"
            sounds.play("endlevel")
        elif self.state == "end" and self.gates.ticks > 0:                 # paused -> playing
            self.go_forward("playing")
        elif self.state == "end":                                          # level complete -> level screen
            self.go_back("level")
        elif self.state == "level" and self.mode == "host":                 # host leaves the party
            self.leave_party()
            self.go_back("menu")
        elif self.state == "hosting":                                       # stop waiting for player 2
            self.leave_party()
            self.go_back("party")
        else:                                                               # level screen / party screen -> menu
            self.go_back("menu")

    def handle_click(self, pos):                                            # only real button presses make a sound
        if self.state == "menu":
            if self.menu.play_button.is_clicked(pos):
                self.go_forward("level")
            elif self.menu.party_button.is_clicked(pos):
                self.go_forward("party")

        elif self.state == "party":
            if self.party_screen.create_party_button.is_clicked(pos):
                self.net = Network(); self.net.host()
                self.my_ip = self.net.get_my_ip()
                self.mode = "host"
                self.player2.remote = True
                self.go_forward("hosting")
            elif self.party_screen.join_party_button.is_clicked(pos):
                self.ip_text = ""; self.join_message = ""
                self.go_forward("joining")

        elif self.state == "level":
            level_num = self.level_screen.get_clicked_level(pos)
            if level_num is not None:
                self.load_level(level_num - 1)                              # level numbers start at 1, indexes at 0
                self.go_forward("playing")

        elif self.state == "end":
            button = self.end_screen.get_clicked_button(pos)
            if button == "next":
                self.load_level(self.level_index + 1)
                self.go_forward("playing")
            elif button == "retry":
                self.reset_level()
                self.go_forward("playing")
            elif button == "levels":
                self.go_back("level")

    def update(self):
        if self.net and self.net.other: self.update_network()
        in_level = self.state == "playing" or (self.state == "client" and self.host_state == "playing")
        pygame.mouse.set_visible(not in_level)
        pygame.event.set_grab(in_level)
        if self.state == "menu":
            self.menu.draw()
        elif self.state == "playing":
            self.printables.draw(self.level, self.bg, self.platforms, self.kill_platforms, self.score, self.player_list, self.gates)
            if self.gates.ticks <= 0:
                self.end_screen.open("LEVEL COMPLETE")
                self.state = "end"
                sounds.play("endlevel")
        elif self.state == "level":
            self.level_screen.draw_screen()
        elif self.state == "end":
            self.end_screen.draw_endscreen(self.score.score)
        elif self.state == "party":
            self.party_screen.draw()
        elif self.state == "hosting":
            draw_lines(["WAITING FOR PLAYER 2...", f"Your IP: {self.my_ip}", "ESC to cancel"])
            if self.net.check_for_player(): self.go_forward("level")         # player 2 joined
        elif self.state == "joining":
            draw_lines(["TYPE THE HOST'S IP:", self.ip_text + "_", self.join_message, "ENTER to join     ESC to go back"])
        elif self.state == "client":
            if self.host_state in ("playing", "end"):
                self.printables.draw(self.level, self.bg, self.platforms, self.kill_platforms, self.score, self.player_list, self.gates, False)
                if self.host_state == "end":
                    draw_lines(["LEVEL COMPLETE" if self.gates.ticks <= 0 else "PAUSED", "Waiting for the host..."], fill=False)
            else:
                draw_lines(["CONNECTED!", "Waiting for the host to pick a level...", "ESC to leave"])
#---------------------------------------------------------------------------------------------------------------------
class Printables:
    def draw(self, level, bg, platforms, kill_platforms, score, players, gates, simulate=True):   #simulate=False on client, host does physics
        # order of printables = bg, plat, gates, kill plat, score, players
        screen.blit(bg, (0, 0)) if level["bg_type"] == "file" else screen.fill(bg)
        platforms.draw_platforms()
        gates.draw_gates()
        kill_platforms.draw_platforms()
        score.draw_coins()
        score.print_score(level)
        gates.print_time(level, simulate)
        for player in players:
            if simulate: player.update(platforms.rects, score, kill_platforms.rects,gates)
            player.draw()
#---------------------------------------------------------------------------------------------------------------------
game = Game()
while game.is_running:
    sounds.update_music()
    game.handle_events()
    game.update()
    pygame.display.update()
    clock.tick(101)
if game.net: game.net.close()
pygame.mixer.quit()
pygame.quit()
