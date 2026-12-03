import pygame, random
class Sounds:


    def __init__(self):
        if not pygame.mixer.get_init(): pygame.mixer.init()
                                                                            # a hash after object means it has been used succesfully
        self.EFFECTS = {
        "closedoor": "sounds/close_door.mp3",#
        "endlevel": "sounds/creaking_iron_door.mp3",#
        "hover":"sounds/hover_sound.mp3",#
        "opendoor": "sounds/open_door.mp3"#
        }
        self.MUSIC = ["sounds/horror_bg_1.mp3", "sounds/horror_bg_2.mp3", ]#
        self.SCARE = ["sounds/jump_scare.mp3", "sounds/weir_glitch_bg.mp3", "sounds/cannon.mp3", "sounds/whitenoise.mp3"]#

        self.music_on = True

    def play(self, name):
        (sound:=pygame.mixer.Sound(self.EFFECTS[name])).play()
        sound.set_volume(0.5)

    def update_music(self):
        if self.music_on and not pygame.mixer.music.get_busy():
            maxnum = 20
            randnum = random.randint(0,20)
            pygame.mixer.music.load(random.choice(self.SCARE) if randnum in [random.randint(0,maxnum), random.randint(0,maxnum), random.randint(0,maxnum), random.randint(0,maxnum)] else random.choice(self.MUSIC))
            pygame.mixer.music.play()

ssounds = Sounds()