SCREENWIDTH, SCREENHEIGHT = 1280, 800
BLUE = (0, 0, 255)
RED = (255, 0, 0)
# kill platform colours: 0 = blue (kills red), 1 = red (kills blue), 2 = green (kills both)

LEVELS = [
    {  # ---------------------------------------------------------------- Level 1
        "name": "Level 1",
        "bg_type": "rgb",
        "bg": (38, 23, 15),
        "spawns": {"p1": (0, SCREENHEIGHT), "p2": (50, SCREENHEIGHT)},
        "platforms": [
            (0, 700, 1100, 50),     # floor (gap on the right)
            (700, 575, 200, 20),
            (400, 450, 200, 20),
            (100, 325, 200, 20),
            (400, 200, 200, 20),
            (700, 100, 580, 20),    # top ledge with the gates
        ],
        "coins": [
            (0, 650),
            (487, 400),
            (187, 275),
            (487, 150),
        ],
        "score pos": (550, 725),
        "kill platforms": [],
        "gates": [
            [(900, 0, 80, 100), "animations/blue door.jpeg"],
            [(1100, 0, 80, 100), "animations/red door.jpeg"],
        ],
        "gates timer pos": (100, 325, 200, 20),
    },
    {  # ---------------------------------------------------------------- Level 2
        "name": "Level 2",
        "bg_type": "file",
        "bg": "animations/brick_wall.png",
        "spawns": {"p1": (0, SCREENHEIGHT), "p2": (1250, SCREENHEIGHT)},
        "platforms": [
            (0, 700, 400, 50),   
            (880, 700, 400, 50),
            (540, 600, 200, 50),
            (0, 500, 400, 50),   
            (880, 500, 400, 50),
            (540, 400, 200, 50),
            (0, 300, 400, 50),   
            (880, 300, 400, 50),
            (540, 200, 200, 50),
            (0, 100, 400, 50),   
            (880, 100, 400, 50),
            (625, 0, 30, SCREENHEIGHT),
        ],
        "coins": [
            (300, 450),
        ],
        "score pos": (640, 625),
        "kill platforms": [
            (500, SCREENHEIGHT - 20, 80, 20), 2,
            (SCREENWIDTH - 580, SCREENHEIGHT - 20, 80, 20), 2,
            (0, 150, 50, 150), 2,
            (0, 350, 50, 150), 2,
            (0, 550, 50, 150), 2,
            (SCREENWIDTH - 50, 150, 50, 150), 2,
            (SCREENWIDTH - 50, 350, 50, 150), 2,
            (SCREENWIDTH - 50, 550, 50, 150), 2,
        ],
        "gates": [
            [(40, 40, 80, 120), "animations/blue door.jpeg"],
            [(SCREENWIDTH - 80, 40, 80, 120), "animations/red door.jpeg"],
        ],
        "gates timer pos": (100, 325, 200, 20),
    },
    {  # ---------------------------------------------------------------- Level 3
        "name": "Level 3",
        "bg_type": "rgb",
        "bg": (65, 35, 10),
        "spawns": {"p1": (30, 390), "p2": (1200, 100)},
        "platforms": [
            (0, 390, 400, 50),
            (0, 150, 400, 50),
            (500, 390, 70, 50),
            (460, 190, 90, 50),
            (680, 290, 100, 50),
            (780, 0, 30, SCREENHEIGHT),
            (950, 100, 330, 50),
            (950, 100, 30, 600),
            (950, 250, 200, 50),
            (1150, 350, 130, 50),
            (950, 450, 200, 50),
            (1150, 550, 130, 50),
            (950, 650, 200, 50),
        ],
        "coins": [
            (523, 340),
            (1100, 50),
        ],
        "score pos": (500, 265),
        "kill platforms": [
            (0, 500, 100, 50), 2,
        ],
        "gates": [
            [(40, 90, 40, 60), "animations/blue door.jpeg"],
            [(SCREENWIDTH - 250, 190, 40, 60), "animations/red door.jpeg"],
        ],
        "gates timer pos": (100, 325, 200, 20),
    },
    {  # ---------------------------------------------------------------- Level 4
        "name": "Level 4",
        "bg_type": "file",
        "bg": "animations/image.png",
        "spawns": {"p1": (30, 390), "p2": (1200, 100)},
        "platforms": [
            # left section (player 1)
            (0, 390, 400, 50),
            (0, 150, 400, 50),
            (500, 390, 70, 50),
            (430, 190, 120, 50),
            (680, 290, 100, 50),
            (780, 0, 30, SCREENHEIGHT),
            (950, 100, 330, 50),
            (950, 100, 30, 600),
            (950, 250, 200, 50),
            (1150, 350, 130, 50),
            (950, 450, 200, 50),
            (1150, 550, 130, 50),
            (950, 650, 200, 50),
        ],
        "coins": [
            (523, 340),
            (1100, 50),
        ],
        "score pos": (200, 75),
        "kill platforms": [
            (400, 400, 30, 400), 2,
        ],
        "gates": [
            [(300, 300, 300, 300), "animations/blue door.jpeg"],
            [(SCREENWIDTH - 300, SCREENHEIGHT - 300, 300, 300), "animations/red door.jpeg"],
        ],
        "gates timer pos": (100, 325, 200, 20),
    },
    {  # ---------------------------------------------------------------- Level 5
        "name": "Level 5",
        "bg_type": "file",
        "bg": "animations/ccoolbgciber.jpg",
        "spawns": {"p1": (0, SCREENHEIGHT), "p2": (1250, SCREENHEIGHT)},
        "platforms": [
            (350, 700, 100, 50),
        ],
        "coins": [],
        "score pos": (400, 725),
        "kill platforms": [
            (0, 500, 100, 50), 2,
        ],
        "gates": [
            [(300, 300, 300, 300), "animations/blue door.jpeg"],
            [(SCREENWIDTH - 300, SCREENHEIGHT - 300, 300, 300), "animations/red door.jpeg"],
        ],
        "gates timer pos": (100, 325, 200, 20),
    },

]