import pygame
import random
import time
import asyncio

pygame.init()

SCREENWIDTH = 854
SCREENHEIGHT = 480
screen = pygame.display.set_mode((SCREENWIDTH, SCREENHEIGHT))

clock = pygame.time.Clock()
running = True
pygame.mouse.set_visible(False)
pygame.event.set_grab(True)
number_of_platforms = random.randint(5,20)

class Platforms():
    def __init__(self):
        self.platforms = [[0,SCREENWIDTH,100]]
    def is_on_platform(self,rect):
        XMIN = rect[0]-(rect[2]/2)
        XMAX = rect[0]+(rect[2]/2)
        YMIN = rect[1]+(rect[3]/2)
        for platform in self.platforms:
            if XMIN > platform[0] and XMAX < platform[1] and YMIN == platform[2]:
                return True
            else: return False
'''
    def create_platform(self, start_pos_x, end_pos_x, pos_y):
        self.platforms.append([start_pos_x, end_pos_x, pos_y])
    def draw(self, i):
        SCALE_FACTOR = (self.platforms[i, 1] - self.platforms[i, 0]) / 32
        Platform_Image = pygame.image.load('platform.png')
        pygame.Surface.blit(Platform_Image, (self.platforms[i,0], self.platforms[i, 2]), area=SCALE_FACTOR, special_flags=0)'''
        
class Player:
    def __init__(self, x, y, filename, score, scale):
        img = pygame.image.load(filename)
        self.image = pygame.transform.scale(img,(
            int(img.get_width()*scale),int(img.get_height()*scale)))
        self.rect = self.image.get_rect()                               # x cord, y cord, x width, y width
        self.x_pos = int(x)
        self.y_pos = int(y)
        self.y_velocity = 0
        self.x_velocity = 0
        self.is_moving_left = False
        self.is_moving_right = False

        self.is_jumping = False

    def jump(self):
        if not self.is_jumping:
            self.y_velocity -= 5
            self.is_jumping = True

    def draw(self):
        self.is_on_platform = platforms.is_on_platform(self.rect)
        self.x_pos += self.x_velocity
        self.y_pos += self.y_velocity
        has_moved = False  
        if self.rect.bottom < SCREENHEIGHT:
            self.y_velocity+= 10
        elif self.rect.bottom > SCREENHEIGHT:
            self.rect.bottom = 0
        screen.blit(self.image, self.rect)

player1 = Player(400, 300, "animations/blue_player.png", 0, 0.25)
player2 = Player(700, 300, "animations/red_player.png", 0, 0.25)
platforms = Platforms()

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_a:
                player1.is_moving_left = True
            if event.key == pygame.K_d:
                player1.is_moving_right = True
            if event.key == pygame.K_LEFT:
                player2.is_moving_left = True
            if event.key == pygame.K_RIGHT:
                player2.is_moving_right = True
            if event.key == pygame.K_ESCAPE:
                running = False
        if event.type == pygame.KEYUP:
            if event.key == pygame.K_a:
                player1.is_moving_left = False
            if event.key == pygame.K_d:
                player1.is_moving_right = False
            if event.key == pygame.K_LEFT:
                player2.is_moving_left = False
            if event.key == pygame.K_RIGHT:
                player2.is_moving_right = False
    keys = pygame.key.get_pressed()
    if keys[pygame.K_w]:
        player1.jump()
    if keys[pygame.K_UP]:
        player2.jump()

    screen.fill((38,23,15))
    #rand = (random.choice([x for x in range(0,128)])),random.choice([x for x in range(0,128)]),random.choice([x for x in range(0,128)])
    #screen.fill(rand)
    'Platforms.create_platform(0, 580, 400, 400)'
    player1.draw()
    player2.draw()
    pygame.display.update()
    clock.tick(256)
pygame.quit()   