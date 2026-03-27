import pygame
import random
import sys

pygame.init()

# --- Screen setup ---
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Pokémon Adventure")

# --- Colors & Fonts ---
WHITE, BLACK, GREEN = (255,255,255), (0,0,0), (0,200,0)
font = pygame.font.SysFont("Arial", 24)

# --- Creature class with XP/Level ---
class Creature:
    def __init__(self, name, hp, attack, defense, moves, sprite=None):
        self.name = name
        self.max_hp = hp
        self.hp = hp
        self.attack = attack
        self.defense = defense
        self.moves = moves
        self.sprite = sprite
        self.level = 1
        self.exp = 0
        self.exp_to_next = 20  # XP needed for next level

    def is_alive(self):
        return self.hp > 0

    def use_move(self, move, opponent):
        damage = max(1, (self.attack + move['power']) - opponent.defense)
        opponent.hp -= damage
        return f"{self.name} used {move['name']}! {opponent.name} took {damage} damage."

    def heal(self):
        self.hp = self.max_hp

    def gain_exp(self, amount):
        self.exp += amount
        if self.exp >= self.exp_to_next:
            self.level_up()

    def level_up(self):
        self.level += 1
        self.exp = 0
        self.exp_to_next = int(self.exp_to_next * 1.5)  # harder each level
        self.max_hp += 5
        self.attack += 2
        self.defense += 1
        self.heal()
        return f"{self.name} leveled up! Now level {self.level}."

# --- Player & Wild creatures ---
player_team = [
    Creature("Pikachu", 35, 10, 5, [{"name":"Thunder Shock","power":8},{"name":"Quick Attack","power":5}]),
    Creature("Charmander", 39, 9, 4, [{"name":"Ember","power":7},{"name":"Scratch","power":4}]),
]

wild_creatures = [
    Creature("Bulbasaur", 40, 8, 6, [{"name":"Vine Whip","power":7},{"name":"Tackle","power":4}]),
    Creature("Squirtle", 44, 7, 7, [{"name":"Water Gun","power":8},{"name":"Tackle","power":4}]),
]

# --- Player avatar ---
player_pos = [WIDTH//2, HEIGHT//2]
player_speed = 5

# --- Game states ---
STATE_EXPLORE = "explore"
STATE_BATTLE = "battle"
game_state = STATE_EXPLORE

current_player = player_team[0]
current_opponent = None
battle_log = []

# --- Draw functions ---
def draw_explore():
    screen.fill(GREEN)
    pygame.draw.rect(screen, BLACK, (*player_pos, 40, 40))  # player avatar
    text = font.render("Exploring... Walk into grass for encounters!", True, WHITE)
    screen.blit(text, (50, 50))
    pygame.display.flip()

def draw_battle():
    screen.fill(WHITE)
    player_text = font.render(f"{current_player.name} Lv:{current_player.level} HP:{current_player.hp}", True, BLACK)
    opp_text = font.render(f"{current_opponent.name} HP:{current_opponent.hp}", True, BLACK)
    screen.blit(player_text, (50, 50))
    screen.blit(opp_text, (500, 50))
    y = 400
    for line in battle_log[-5:]:
        log_text = font.render(line, True, BLACK)
        screen.blit(log_text, (50, y))
        y += 30
    pygame.display.flip()

# --- Encounter system ---
def random_encounter():
    if random.random() < 0.1:  # 10% chance per step
        return random.choice(wild_creatures)
    return None

# --- Main loop ---
running = True
while running:
    if game_state == STATE_EXPLORE:
        draw_explore()
    elif game_state == STATE_BATTLE:
        draw_battle()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        # Exploration controls
        if game_state == STATE_EXPLORE and event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP: player_pos[1] -= player_speed
            if event.key == pygame.K_DOWN: player_pos[1] += player_speed
            if event.key == pygame.K_LEFT: player_pos[0] -= player_speed
            if event.key == pygame.K_RIGHT: player_pos[0] += player_speed

            # Trigger encounter
            encounter = random_encounter()
            if encounter:
                current_opponent = encounter
                current_opponent.heal()
                current_player.heal()
                battle_log = [f"A wild {current_opponent.name} appeared!"]
                game_state = STATE_BATTLE

        # Battle controls
        if game_state == STATE_BATTLE and event.type == pygame.KEYDOWN:
            if event.key == pygame.K_1:
                move = current_player.moves[0]
                battle_log.append(current_player.use_move(move, current_opponent))
            elif event.key == pygame.K_2:
                move = current_player.moves[1]
                battle_log.append(current_player.use_move(move, current_opponent))

            # Opponent turn
            if current_opponent.is_alive():
                opp_move = random.choice(current_opponent.moves)
                battle_log.append(current_opponent.use_move(opp_move, current_player))

            # Check win/lose
            if not current_player.is_alive():
                battle_log.append(f"{current_player.name} fainted! You lose!")
                game_state = STATE_EXPLORE
            elif not current_opponent.is_alive():
                battle_log.append(f"{current_opponent.name} fainted! You win!")
                # XP reward
                xp_gain = random.randint(10, 20)
                battle_log.append(f"{current_player.name} gained {xp_gain} EXP!")
                level_msg = current_player.gain_exp(xp_gain)
                if level_msg:
                    battle_log.append(level_msg)
                game_state = STATE_EXPLORE

pygame.quit()
sys.exit()

