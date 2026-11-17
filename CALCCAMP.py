import ti_draw
import ti_system
import time
import random
import math

# TODO:
# Draw player differently depending on facing direction
# Health
# Dying
# - permadeath or reload from last save or checkpoints?

# Enemies
# - entities could be deleted from screen_entities list to remove until screen is reloaded or not deleted but have a killed flag set and check time to respawn
# - malevolent mini math critter, gets turned into normal mini math critter when defeated

# Battles
# - function that suspends main loop, uses wait_key to progress through fight, can use time.sleep for animation
# - draw battle helper function
# - modifies player hp and consumables, can kill entities
# - Fight class with draw function, moveset (array of animation functions with damage and effect data?), animations
# - Enemy drops after fight?

# - TODO: BattleEntityState class that holds the state of the combatants during a battle
# - TODO: Create functions to reduce duplicate code in battle function, pass in BattleEntityState object

# Interactions
# - projectiles to avoid fight or create obstacles for player
# Consumables
# - help you heal, attack, etc.
# Abstract dialog from sign class into DialogEntity class? 
# Abstract interactions?
# - make interactable entity that DialogEntity / sign inherits with interact_behavior
# Keys/quest items
# - entities that modify persistent variable or player variable
# Saving/loading
# - checkpoints?


# screen is 20x13 tiles, tiles are 16x16 px
# 1 px empty margin on top and bottom
# maybe add bigger margin for UI?
V_MARGIN = 1
TILE_SIZE = 16
SCREEN_WIDTH = ti_draw.get_screen_dim()[0] + 1
SCREEN_HEIGHT = ti_draw.get_screen_dim()[1] + 1

KEY_TO_NUM = {
    92 : 1,
    93 : 2,
    94 : 3,
    82 : 4,
    83 : 5,
    84 : 6,
    72 : 7,
    73 : 8,
    74 : 9
}

class BattleEntity:
    __slots__ = ("hp", "moves", "draw_func", "name")
    # draw_func takes in x and y so moves can redraw the entity in a different location
    def __init__(self, name, hp, moves, draw_func):
        self.hp = hp
        self.name = name
        self.moves = moves
        self.draw_func = draw_func

    # pick a move at random based on weights
    def choose_move(self):
        return random.choice(self.moves)


class Move:
    __slots__ = ("name", "damage", "effect_func", "distract", "make_vulnerable")
    # make_vulnerable only for player
    def __init__(self, name, damage, effect_func, distract = False, make_vulnerable = False):
        self.name = name
        self.damage = damage
        self.effect_func = effect_func
        self.distract = distract
        self.make_vulnerable =  make_vulnerable


# class containing all moves
class Moves:
    def bonk(entity, is_player, bkg_color, pos_x, pos_y): # uses is_player to mirror movements
        ti_draw.set_color(*bkg_color)
        exact_fill_rect(pos_x - 40, pos_y - 40, 80, 80)
        entity.draw_func(pos_x + (50 if is_player else -50), pos_y)
        time.sleep(1.0)
    BONK = Move("bonk", 5, bonk, make_vulnerable = True)
    bonk = staticmethod(bonk)
    
    def throw(entity, is_player, bkg_color, pos_x, pos_y): # uses is_player to mirror movements
        x_offset = (50 if is_player else -50)
        y_offset = -10
        movement = (7 if is_player else -7)
        total_steps = 10
        for i in range(total_steps - 1):
            ti_draw.set_color(255, 255, 0)
            exact_fill_rect(pos_x + x_offset + movement * i, pos_y + y_offset, 7, 5)
            ti_draw.set_color(*bkg_color)
            exact_fill_rect(pos_x + x_offset + movement * (i - 1), pos_y + y_offset, 7, 5)
            time.sleep(0.1)
        exact_fill_rect(pos_x + x_offset + movement * total_steps, pos_y + y_offset, 7, 5)
    THROW = Move("throw", 3, throw)
    throw = staticmethod(throw)

    def mathy_stuff(entity, is_player, bkg_color, pos_x, pos_y): # uses is_player to mirror movements
        x_offset = (100 if is_player else -100)
        ti_draw.set_color(180, 220, 255)
        ti_draw.fill_circle(pos_x, pos_y, 50)
        entity.draw_func(pos_x, pos_y)
        time.sleep(0.5)
        ti_draw.set_color(*bkg_color)
        exact_fill_rect(pos_x - 51, pos_y - 51, 102, 102)
        ti_draw.set_color(255, 80, 0)
        ti_draw.fill_circle(pos_x + x_offset, pos_y, 80)
        ti_draw.set_color(255, 255, 100)
        ti_draw.fill_circle(pos_x + x_offset, pos_y, 65)
        ti_draw.set_color(255, 255, 200)
        ti_draw.fill_circle(pos_x + x_offset, pos_y, 50)
        entity.draw_func(pos_x + x_offset, pos_y)
        time.sleep(0.5)
        ti_draw.set_color(255, 255, 230)
        exact_fill_rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT)
        time.sleep(0.1)
        ti_draw.set_color(255, 255, 100)
        exact_fill_rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT)
        time.sleep(0.2)
    MATHY_STUFF = Move("mathy stuff", 10, mathy_stuff)
    mathy_stuff = staticmethod(mathy_stuff)
    
    def mouse_ball(entity, is_player, bkg_color, pos_x, pos_y): # uses is_player to mirror movements
        x_offset = (50 if is_player else -50)
        
        x = pos_x + x_offset
        bw = 20
        by = 40
        r = 8
        
        FLOOR_Y = 120
        y = pos_y
        c = pos_y - FLOOR_Y # initial y
        v = 16.0 # initial velocity
        t = 0
        T_STEP = 0.2
        G = 64
        while v > 20 or y == pos_y:
            ti_draw.set_color(*bkg_color)
            exact_fill_rect(x - 0.5 * bw, by, bw, FLOOR_Y - by + r + 1)

            ti_draw.set_color(100, 150, 220)
            ti_draw.fill_circle(x, min(y - (v * t - G * t ** 2), FLOOR_Y), r)
            
            discriminant = math.sqrt(v**2-4*G*c)
            if t > (v + discriminant)/(2*G):
                v = discriminant * 0.95
                y = FLOOR_Y
                c = y - FLOOR_Y
                t = 0
            
            t += T_STEP
            time.sleep(T_STEP)

            if ti_system.get_key(0) == 105:
                break
        ti_draw.set_color(*bkg_color)
        exact_fill_rect(x - 0.5 * bw, by, bw, FLOOR_Y - by + r)
        
        ti_draw.set_color(100, 150, 220)
        ti_draw.fill_circle(x, FLOOR_Y, r)
    MOUSE_BALL = Move("mouse ball", 0, mouse_ball, True)
    mouse_ball = staticmethod(mouse_ball)
    
    

# abstract base class
class Entity:
    __slots__ = ("x", "y", "w", "h", "solid")
    def __init__(self, x, y, w = 1, h = 1, solid = False):
        # pos is tile coords
        self.solid = solid
        self.x = x
        self.y = y
        self.w = w
        self.h = h

    # to be overridden
    def update(self):
        # check collision with tiles and other entities here before movement
        pass

    # to be overridden
    def draw(self):
        pass
    
    def moveTo(self, x, y):
        if not (x == self.x and y == self.y):
            # add tiles to draw queue
            for i in range(self.w):
                for j in range(self.h):
                    add_tile_to_queue((self.x + i, self.y + j))
                    add_tile_to_queue((x + i, y + j))
            # move
            self.x = x
            self.y = y

    def onTile(self, x, y):
        return self.x <= x < self.x + self.w and self.y <= y < self.y + self.h


class Enemy(Entity):
    __slots__ = ()
    @staticmethod
    # centered at x, y
    def draw_battle(x, y):
        pass
    battle_entity = None
    
    def __init__(self, x, y, w = 1, h = 1):
        super().__init__(x, y, w, h)

    # passes self into battle function when battle starts to call kill if killed
    def kill(self):
        screen_entities.remove(self)


class Player(Entity):
    __slots__ = ("hp")
    def draw_battle(x, y):
        offset_x = x - 40
        offset_y = y - 40
        ti_draw.set_color(20, 100, 10)
        exact_fill_rect(offset_x + 20, offset_y + 40, 40, 40)
        ti_draw.set_color(240, 210, 127)
        ti_draw.fill_circle(offset_x + 40, offset_y + 20, 20)
    battle_entity = BattleEntity("You", 100, [Moves.BONK, Moves.THROW, Moves.MOUSE_BALL], draw_battle)
    draw_battle = staticmethod(draw_battle)
    
    def __init__(self, x, y):
        super().__init__(x, y)
        self.hp = self.battle_entity.hp
    
    def update(self):
        if key != 0:
            x = self.x
            y = self.y
            if key == 25:
                y -= 1
            elif key == 34:
                y += 1
            elif key == 24:
                x -= 1
            elif key == 26:
                x += 1
            
            changed_screen = False
            if x_passed_lower_bound(x):
                x = len(screen[y]) - 1
                changed_screen = change_screen(current_screen_x - 1, current_screen_y)
            elif y_passed_lower_bound(y):
                y = len(screen) - 1
                changed_screen = change_screen(current_screen_x, current_screen_y - 1)
            elif x_passed_upper_bound(x):
                x = 0
                changed_screen = change_screen(current_screen_x + 1, current_screen_y)
            elif y_passed_upper_bound(y):
                y = 0
                changed_screen = change_screen(current_screen_x, current_screen_y + 1)

            elif not is_tile_solid(x, y):
                hit_entity = None
                for e in screen_entities:
                    if e.solid and e.onTile(x, y):
                        hit_entity = e
                        break
                if isinstance(hit_entity, Sign):
                    show_dialog(hit_entity.dialog)
                if hit_entity is None:
                    self.moveTo(x, y)

            
            if changed_screen:
                self.moveTo(x, y)
            

    def draw(self):
        x = self.x * TILE_SIZE
        y = self.y * TILE_SIZE
        ti_draw.set_color(20, 100, 10)
        exact_fill_rect(x + 4, y + 8, 8, 8)
        ti_draw.set_color(240, 210, 127)
        ti_draw.fill_circle(x + 8, y + 4, 4)


class Sign(Entity):
    __slots__ = ("dialog")
    def __init__(self, x, y, dialog):
        super().__init__(x, y, solid = True)
        # array of dialog strings
        self.dialog = dialog
        
    def update(self):
        pass

    def draw(self):
        x = self.x * TILE_SIZE
        y = self.y * TILE_SIZE + V_MARGIN
        ti_draw.set_color(166, 112, 41)
        exact_fill_rect(x + 7, y + 8, 2, 8)
        ti_draw.set_color(227, 170, 48)
        exact_fill_rect(x, y, 16, 8)


class MathCritter(Entity):
    __slots__ = ()
    def __init__(self, x, y):
        super().__init__(x, y, 3, 2)
        
    def update(self):
        rnd = random.random()
        # move randomly and check collision
        x = self.x
        y = self.y
        collision = False
        if rnd < 0.1:
            for i in range(self.h):
                if is_tile_solid(x + self.w, y + i):
                    collision = True
                    break
            x += 1
        elif rnd < 0.2:
            for i in range(self.h):
                if is_tile_solid(x - 1, y + i):
                    collision = True
                    break
            x -= 1
        elif rnd < 0.3:
            for i in range(self.w):
                if is_tile_solid(x + i, y + self.h):
                    collision = True
                    break
            y += 1
        elif rnd < 0.4:
            for i in range(self.w):
                if is_tile_solid(x + i, y - 1):
                    collision = True
                    break
            y -= 1

        if collision == False:
            self.moveTo(x, y)
        

    BODY_XS = [2,  5, 16, 31, 42, 45, 45, 42, 31, 16, 5,  2]
    BODY_YS = [13, 8, 4,  4,  8,  13, 18, 23, 27, 27, 23, 18]
    FOOT1_XS = [10, 10, 16]
    FOOT2_XS = [30, 30, 36]
    FOOT_YS = [23, 29, 29]
    def draw(self):
        x = self.x * TILE_SIZE
        y = self.y * TILE_SIZE + V_MARGIN
        
        # blue body
        ti_draw.set_color(55, 121, 202)
        ti_draw.fill_poly([n + x for n in self.BODY_XS], [n + y for n in self.BODY_YS])
        
        # black marks and eyes
        ti_draw.set_color(0, 0, 0)
        exact_fill_rect(26 + x, 10 + y, 3, 2)
        exact_fill_rect(32 + x, 10 + y, 3, 2)
        
        exact_fill_rect(13 + x, 12 + y, 1, 1)
        exact_fill_rect(10 + x, 14 + y, 7, 1)
        exact_fill_rect(10 + x, 17 + y, 7, 1)
        
        # red mouth
        ti_draw.set_color(255, 0, 0)
        exact_fill_rect(30 + x, 14 + y, 2, 4)
        exact_fill_rect(34 + x, 14 + y, 2, 4)
        exact_fill_rect(31 + x, 15 + y, 4, 4)
        
        # light blue triangle feet
        ti_draw.set_color(176, 212, 255)
        global_ys = [n + y for n in self.FOOT_YS]
        ti_draw.fill_poly([n + x for n in self.FOOT1_XS], global_ys)
        ti_draw.fill_poly([n + x for n in self.FOOT2_XS], global_ys)


class MiniMathCritter(Enemy):
    __slots__ = ()
    def draw_battle(x, y):
        offset_x = x - 40
        offset_y = y - 40
        # red body
        ti_draw.set_color(255, 0, 0)
        exact_fill_rect(20 + offset_x, 15 + offset_y, 40, 45)
        exact_fill_rect(10 + offset_x, 20 + offset_y, 60, 35)
        exact_fill_rect(5 + offset_x, 25 + offset_y, 70, 25)
        
        # black marks and eyes
        ti_draw.set_color(0, 0, 0)
        exact_fill_rect(30 + offset_x, 30 + offset_y, 5, 5)
        exact_fill_rect(20 + offset_x, 30 + offset_y, 5, 5)
        exact_fill_rect(50 + offset_x, 35 + offset_y, 15, 5)
        exact_fill_rect(50 + offset_x, 45 + offset_y, 15, 5)
        
        # mouth
        # ti_draw.set_color(255, 0, 0)
        exact_fill_rect(15 + offset_x, 40 + offset_y, 20, 5)
        exact_fill_rect(20 + offset_x, 40 + offset_y, 10, 10)
        
        # light red triangle feet
        ti_draw.set_color(250, 150, 130)
        FOOT1_XS = [60 + offset_x, 45 + offset_x, 60 + offset_x]
        FEET_YS = [52 + offset_y, 67 + offset_y, 67 + offset_y]
        ti_draw.fill_poly(FOOT1_XS, FEET_YS)
        
        FOOT2_XS = [30 + offset_x, 15 + offset_x, 30 + offset_x]
        ti_draw.fill_poly(FOOT2_XS, FEET_YS)
        
    battle_entity = BattleEntity("Mini Math Critter", 20, [Moves.BONK, Moves.BONK, Moves.THROW, Moves.MATHY_STUFF], draw_battle)
    draw_battle = staticmethod(draw_battle)
    
    def __init__(self, x, y):
        super().__init__(x, y)

    def update(self):
        if abs(self.x - player.x) <= 3 and abs(self.y - player.y) <= 3:
            # TODO: maybe stop multiple battles per frame
            battle(self)

    def draw(self):
        x = self.x * TILE_SIZE
        y = self.y * TILE_SIZE + V_MARGIN
        # blue body
        ti_draw.set_color(55, 121, 202)
        exact_fill_rect(4 + x, 3 + y, 8, 9)
        exact_fill_rect(2 + x, 4 + y, 12, 7)
        exact_fill_rect(1 + x, 5 + y, 14, 5)
        # black marks and eyes
        ti_draw.set_color(0, 0, 0)
        exact_fill_rect(9 + x, 6 + y, 1, 1)
        exact_fill_rect(11 + x, 6 + y, 1, 1)
        exact_fill_rect(3 + x, 7 + y, 3, 1)
        exact_fill_rect(3 + x, 9 + y, 3, 1)
        # red mouth
        ti_draw.set_color(255, 0, 0)
        exact_fill_rect(9 + x, 8 + y, 4, 1)
        exact_fill_rect(10 + x, 8 + y, 2, 2)
        # light blue triangle feet
        ti_draw.set_color(176, 212, 255)
        exact_fill_rect(4 + x, 12 + y, 2, 2)
        exact_fill_rect(10 + x, 12 + y, 2, 2)
        ti_draw.draw_line(4 + x, 11 + y, 6 + x, 13 + y)
        ti_draw.draw_line(10 + x, 11 + y, 12 + x, 13 + y)



player = Player(5, 5)

# array mapping tile index to color
tile_colors = [
    (0, 0, 0),
    (50, 200, 50),
    (180, 180, 180)
]
# solid tile indices
solid_tiles = [
    2
]


# helper screen layouts (20 columns x 13 rows)
screen_00 = [
    [2]*9+[0]*2+[2]*9,
    [2]+[1]*18+[2],
    [2]+[1]*18+[2],
    [2]+[1]*18+[2],
    [2]+[1]*18+[2],
    [2]+[1]*18+[2],
    [1]*20,
    [2]+[1]*18+[2],
    [2]+[1]*18+[2],
    [2]+[1]*18+[2],
    [2]+[1]*18+[2],
    [2]+[1]*18+[2],
    [2]*9+[0]*2+[2]*9
]

# mostly grass with a pond/path of tile 0
screen_01 = [
    [2]*9+[0]*2+[2]*9,
    [2]+[1]*18+[2],
    [2]+[1]*18+[2],
    [2]+[1]*5+[0]*8+[1]*5+[2],
    [2]+[1]*5+[0]*8+[1]*5+[2],
    [2]+[1]*5+[0]*8+[1]*5+[2],
    [1]*6+[0]*8+[1]*5+[1],
    [2]+[1]*5+[0]*8+[1]*5+[2],
    [2]+[1]*18+[2],
    [2]+[1]*18+[2],
    [2]+[1]*18+[2],
    [2]+[1]*18+[2],
    [2]*9+[0]*2+[2]*9
]

# room-like area with wall obstacle
screen_10 = [
    [2]*9+[0]*2+[2]*9,
    [2]+[1]*18+[2],
    [2]+[1]*18+[2],
    [2]+[1]*18+[2],
    [2]+[1]*5+[2]*8+[1]*5+[2],
    [2]+[1]*5+[2]*8+[1]*5+[2],
    [1]*6+[2]*8+[1]*6,
    [2]+[1]*5+[2]*8+[1]*5+[2],
    [2]+[1]*18+[2],
    [2]+[1]*18+[2],
    [2]+[1]*18+[2],
    [2]+[1]*18+[2],
    [2]*9+[0]*2+[2]*9
]

# mixed screen
screen_11 = [
    [2]*9+[0]*2+[2]*9,
    [2]+[1]*18+[2],
    [2]+[1]*18+[2],
    [2]+[0]*18+[2],
    [2]+[0]*18+[2],
    [2]+[1]*18+[2],
    [1]*9+[2]*2+[1]*9,
    [2]+[1]*18+[2],
    [2]+[1]*18+[2],
    [2]+[0]*18+[2],
    [2]+[0]*18+[2],
    [2]+[1]*18+[2],
    [2]*9+[0]*2+[2]*9
]

screen_map = [
    [screen_00, screen_01],
    [screen_10, screen_11]
]

# 2d array, with y and x being the screen pos, with entities inside
entity_map = [
    [
        # screen (0,0)
        [
            Sign(10, 6, ["Welcome to the test area! \nWord ytuf dytfyt ytyti dytd yty ytdidt tiyr it tfytir riteity r7rir. \n dfg \n gu \ndfg\nfg", "Use arrow keys to move.", "Walls are solid tiles."])
        ],

        # screen (1,0)
        [
            MathCritter(10, 5)
        ]
    ],
    [
        # screen (0,1)
        [
            MiniMathCritter(10, 10)
        ],

        # screen (1,1)
        [
            Sign(6, 10, ["Welcome to the other test area!", "Use arrow keys to move.", "Walls are solid tiles."])
        ]
    ]
]


current_screen_x = 0
current_screen_y = 0
screen = []
screen_entities = []

# draw all entities in entity_draw_queue after all tiles are drawn in main loop
# stores entities
entity_draw_queue = set()
# stores positions of tiles to be redrawn
tile_draw_queue = set()


def change_screen(new_screen_x, new_screen_y):
    global current_screen_x
    global current_screen_y
    if 0 <= new_screen_x < len(screen_map[0]) and 0 <= new_screen_y < len(screen_map): # maybe make screen_map[0] a constant
        current_screen_x = new_screen_x
        current_screen_y = new_screen_y
        reload_screen(new_screen_x, new_screen_y)
        draw_screen()
        return True
    else:
        return False


def add_tile_to_queue(pos):
    global tile_draw_queue
    # if not pos in tile_draw_queue:
    tile_draw_queue.add(pos)

# should not be used outside of draw_tilesAndQueueEntities
def add_entity_to_queue(entity):
    global entity_draw_queue
    # if not entity in entity_draw_queue:
    entity_draw_queue.add(entity)


def reload_screen(x, y):
    global screen
    global screen_entities
    screen = screen_map[y][x]
    screen_entities = entity_map[y][x].copy()
    screen_entities.append(player)

def draw_tile(x, y):
    ti_draw.set_color(*tile_colors[screen[y][x]])
    exact_fill_rect(x * TILE_SIZE, y * TILE_SIZE + V_MARGIN, TILE_SIZE, TILE_SIZE)

def exact_fill_rect(x, y, w, h):
    ti_draw.fill_rect(x - 1, y - 1, w + 1, h + 1)

# bypasses queue
def draw_screen():
    global tile_draw_queue
    global entity_draw_queue
    ti_draw.set_color(0, 0, 0)
    exact_fill_rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT)
    tile_draw_queue.clear()
    entity_draw_queue.clear()
    length = len(screen[0])
    for y in range(len(screen)):
        row = screen[y]
        prev_color = row[0]
        prev_x = 0
        w = 1
        for x in range(1, length):
            color = row[x]
            if color != prev_color:
                ti_draw.set_color(*tile_colors[prev_color])
                exact_fill_rect(prev_x * TILE_SIZE, y * TILE_SIZE + V_MARGIN, w * TILE_SIZE, TILE_SIZE)
                prev_color = color
                prev_x = x
                w = 1
            else:
                w += 1
        ti_draw.set_color(*tile_colors[prev_color])
        exact_fill_rect(prev_x * TILE_SIZE, y * TILE_SIZE + V_MARGIN, w * TILE_SIZE, TILE_SIZE)
                
    for e in screen_entities:
        e.draw()

def draw_tiles_and_queue_entities():
    global tile_draw_queue
    for pos in tile_draw_queue:
        x, y = pos
        draw_tile(x, y)
        # add entities on tile to queue, check if they are already in queue
        for e in screen_entities:
            if e.onTile(x, y):
                add_entity_to_queue(e)
    tile_draw_queue.clear()

def draw_entity_queue():
    global entity_draw_queue
    for e in entity_draw_queue:
        e.draw()
    entity_draw_queue.clear()

def draw_all_queued():
    draw_tiles_and_queue_entities()
    draw_entity_queue()


def is_tile_solid(x, y):
    return screen[y][x] in solid_tiles

def is_tile_off_screen(x, y):
    return x_passed_lower_bound(x) or x_passed_upper_bound(x) or y_passed_lower_bound(y) or y_passed_upper_bound(y)
def x_passed_lower_bound(x):
    return x < 0
def x_passed_upper_bound(x):
    return x >= len(screen[0])
def y_passed_lower_bound(y):
    return y < 0
def y_passed_upper_bound(y):
    return y >= len(screen)


def draw_text_multiline(x, y, text, h_center_align = False, v_center_align = False, character_width = 10, line_height = 17):
    text = str(text)
    lines = text.split('\n')
    new_lines = []
    for i in range(len(lines)):
        line = lines[i]
        right_edge = x
        words = line.split(" ")
        current_line_words = []
        for j in range(len(words)):
            word = words[j]
            word_width = len(word) * character_width
            new_right_edge = right_edge + word_width
            if (((new_right_edge - x) / 2 + x) if h_center_align else new_right_edge) >= SCREEN_WIDTH:
                new_lines.append(" ".join(current_line_words))
                current_line_words = [word]
                right_edge = x + word_width
            else:
                current_line_words.append(word)
                right_edge = new_right_edge + character_width # + character_width for the space
        new_lines.append(" ".join(current_line_words))

    # render
    num_of_lines = len(new_lines)
    for i in range(num_of_lines):
        line = new_lines[i]
        ti_draw.draw_text(
            (x - len(line) * character_width / 2) if h_center_align else x,
            ((y - (num_of_lines - 1) * (line_height / 2)) if v_center_align else y) + line_height * i,
            line
        )



def wait_until_key_released():
    k = key
    while k != 0:
        time.sleep(0.1)
        k = ti_system.get_key(0)


DEFAULT_TEXT_COLOR = (255, 255, 230)
def show_dialog(dialog):
    wait_until_key_released()
    for txt in dialog:
        ti_draw.set_color(0, 0, 0)
        exact_fill_rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT)
        # draw text
        ti_draw.set_color(*DEFAULT_TEXT_COLOR)
        draw_text_multiline(160, 115, txt, True, True)
        ti_system.wait_key()
    draw_screen()


BOTTOM_BAR_HEIGHT = 60
BOTTOM_TEXT_HEIGHT = SCREEN_HEIGHT - BOTTOM_BAR_HEIGHT + 22
BOTTOM_TEXT_X = 6
TOP_BAR_HEIGHT = 20
TOP_TEXT_HEIGHT = 21
PLAYER_HP_TEXT_X = 1
ENEMY_TEXT_X = SCREEN_WIDTH - 71
def draw_battle_top_bar(player_hp, enemy_hp):
    ti_draw.set_color(0, 0, 0)
    exact_fill_rect(0, 0, SCREEN_WIDTH, TOP_BAR_HEIGHT)
    ti_draw.set_color(*DEFAULT_TEXT_COLOR)
    draw_text_multiline(PLAYER_HP_TEXT_X, TOP_TEXT_HEIGHT, "HP: " + str(player_hp))
    draw_text_multiline(ENEMY_TEXT_X, TOP_TEXT_HEIGHT, "HP: " + str(enemy_hp))
def draw_battle_bottom_bar(text):
    ti_draw.set_color(0, 0, 0)
    exact_fill_rect(0, SCREEN_HEIGHT - BOTTOM_BAR_HEIGHT, SCREEN_WIDTH, BOTTOM_BAR_HEIGHT)
    ti_draw.set_color(*DEFAULT_TEXT_COLOR)
    draw_text_multiline(BOTTOM_TEXT_X, BOTTOM_TEXT_HEIGHT, text)
def draw_battle_move_selection(moves):
    text = ""
    for i in range(len(moves)):
        text += str(i + 1) + ": " + moves[i].name + " "
    draw_battle_bottom_bar(text)

PLAYER_X = 70
ENEMY_X = SCREEN_WIDTH - PLAYER_X
ENEMY_Y = 85
PLAYER_Y = ENEMY_Y
UN_DISTRACT_CHANCE = 0.4
def battle(entity):
    enemy_battle_entity = entity.battle_entity
    enemy_hp = enemy_battle_entity.hp
    player_distracted = False
    enemy_distracted = False
    
    bkg_color = (0, 170, 0)
    ti_draw.set_color(*bkg_color)
    exact_fill_rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT)
    
    # start
    player.battle_entity.draw_func(PLAYER_X, PLAYER_Y)
    enemy_battle_entity.draw_func(ENEMY_X, ENEMY_Y)
    draw_battle_top_bar(player.hp, enemy_hp)
    draw_battle_bottom_bar("A " + enemy_battle_entity.name + " approaches, press any key to continue. ") # TODO: Make parse multiline string function
    wait_until_key_released()
    ti_system.wait_key()
    # loop
    # player goes
    # then enemy goes
    while player.hp > 0 and enemy_hp > 0:
        player_vulnerable = False
        if random.random() < UN_DISTRACT_CHANCE:
            player_distracted = False
        if not player_distracted:
            # draw move chooser
            draw_battle_move_selection(player.battle_entity.moves)
            # choose
            wait_until_key_released()
            num_moves = len(player.battle_entity.moves)
            choice = -1
            while choice == -1:
                choice_key = ti_system.wait_key()
                if choice_key in KEY_TO_NUM.keys():
                    new_choice = KEY_TO_NUM.get(choice_key)
                    if new_choice <= num_moves:
                        choice = new_choice
                        
            # map choice to move index and get move
            player_move = player.battle_entity.moves[choice - 1]
            # update vulnerability
            player_vulnerable = player_move.make_vulnerable
            # update text
            draw_battle_bottom_bar(player.battle_entity.name + " use " + player_move.name)
            # draw move
            player_move.effect_func(player.battle_entity, True, bkg_color, PLAYER_X, PLAYER_Y)
            # do move damage and update hp text
            enemy_hp -= player_move.damage
            draw_battle_top_bar(player.hp, enemy_hp)
            if player_move.distract:
                enemy_distracted = True 
                draw_battle_bottom_bar("It was very distracting. Press any key to continue. ")
                ti_system.wait_key()
        else:
            wait_until_key_released()
            draw_battle_bottom_bar(player.battle_entity.name + " are still distracted. Press any key to continue. ")
            ti_system.wait_key()
        
        # choose enemy move
        if enemy_hp > 0:
            if random.random() < UN_DISTRACT_CHANCE:
                enemy_distracted = False
            if not enemy_distracted:
                enemy_move = enemy_battle_entity.choose_move()
                # update text
                draw_battle_bottom_bar(enemy_battle_entity.name + " uses " + enemy_move.name)
                # draw move
                enemy_move.effect_func(enemy_battle_entity, False, bkg_color, ENEMY_X, ENEMY_Y)
                # do move damage and update hp text
                player.hp -= math.ceil(enemy_move.damage * (1.5 if player_vulnerable else 1))
                draw_battle_top_bar(player.hp, enemy_hp)
                if enemy_move.distract:
                    player_distracted = True
                    draw_battle_bottom_bar("It was very distracting. Press any key to continue. ")
                    ti_system.wait_key()
            else:
                wait_until_key_released()
                draw_battle_bottom_bar(enemy_battle_entity.name + " is still distracted. Press any key to continue. ")
                ti_system.wait_key()
        
        ti_draw.set_color(*bkg_color)
        exact_fill_rect(0, TOP_BAR_HEIGHT, SCREEN_WIDTH, SCREEN_HEIGHT - TOP_BAR_HEIGHT - BOTTOM_BAR_HEIGHT)
        player.battle_entity.draw_func(PLAYER_X, PLAYER_Y)
        enemy_battle_entity.draw_func(ENEMY_X, ENEMY_Y)


    # end
    # manage win/loss
    if enemy_hp <= 0:
        draw_battle_bottom_bar("You won! Press any key to continue. ")
        entity.kill()
        ti_system.wait_key()
    else:
        draw_battle_bottom_bar("You lost! Press any key to continue. ")
        ti_system.wait_key()
    
    draw_screen()
    


key = 0
# get latest input from current frame
def update_input():
    global key
    new_key = ti_system.get_key(0)
    if new_key != 0:
        key = new_key

def update():
    global key
    for e in screen_entities:
        e.update()
    draw_all_queued()
    # reset input
    key = 0


reload_screen(current_screen_x, current_screen_y)
draw_screen()

UPDATE_TIME = 0.2
prev_time = time.monotonic()

# main loop
while True:
    # poll input constantly
    update_input()
    if key == 45:
        break
    # check delta time and update when it gets big enough
    curr_time = time.monotonic()
    dt = curr_time - prev_time
    if dt >= UPDATE_TIME:
        prev_time = curr_time
        update()
        if player.hp <= 0:
            print("you died")
            break
        
