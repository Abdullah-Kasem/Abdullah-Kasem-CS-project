import pygame
import sys
import time
import random

pygame.init()

# Screen setup
WIDTH, HEIGHT = 1280, 720
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
pygame.display.set_caption("Car Tycoon")

# colours
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

# Font
font = pygame.font.SysFont("Arial", 36)

#Handles all game screens (StartScreen, Game UI, etc.).



        
class GameLoaded:
    def __init__(self, ui: UserInterface):
        self.ui = ui
        self.done = False
        self.start_time = None

    def start(self):
        self.start_time = time.time()

    def update(self):
        if not self.done:
            self.ui.show_loader()
            if time.time() - self.start_time > 2:  # 2 seconds splash
                self.done = True
'''
class Property:
    def __init__(self, name, price, rent):
        self.name = name
        self.price = price
        self.rent = rent
        self.owner = None  # Bank at start

    def is_owned(self):
        return self.owner is not None

    def charge_rent(self, player):
        if self.owner and self.owner != player:
            player.balance -= self.rent
            self.owner.balance += self.rent
            return True
        return False
    '''

class Bank:
    def __init__(self, starting_money=1000000):
        self.balance = starting_money
        self.properties = []  # list of Property objects
        self.name = "Bank"

    def add_property(self, prop):
        self.properties.append(prop)
        prop.owner = self  # Bank owns it initially

    def sell_property(self, prop, player): #bank selling property to player
        if prop in self.properties and player.balance >= prop.price:
            player.balance -= prop.price
            self.balance += prop.price
            player.properties.append(prop)
            self.properties.remove(prop)
            prop.owner = player
            return True
        return False

    def collect_tax(self, player, amount): #tax collection
        if player.balance >= amount:
            player.balance -= amount
            self.balance += amount
        else:
            # Bankruptcy handling (basic)
            self.balance += player.balance
            player.balance = 0
    
    def buy_back_property(self, prop, player):
        if prop in player.properties:
            refund = prop.price   #  full refund
            player.balance += refund
            self.balance -= refund
            player.properties.remove(prop)
            self.properties.append(prop)
            prop.owner = self
            prop.garages = 0
            prop.dealership = False
            print(f"{player.name} sold {prop.name} back to the bank for £{refund}")
            return True
        return False

    
class Player:
    def __init__(self, name, colour, balance=1500):
        self.name = name
        self.colour = colour
        self.balance = balance
        self.properties = []
        self.position = 0



class Dice:
    @staticmethod
    def roll():
        return random.randint(1, 6), random.randint(1, 6)
    
class TurnManager:
    def __init__(self, players, board):
        self.players = players
        self.board = board
        self.current_index = 0
        self.doubles_count = 0
        self.in_jail = {p: 0 for p in players}
        self.last_roll = None
        self.last_card = None
        self.available_property = None
        self.prompt = None
        self.last_event = None
        self.extra_turn = False   # clean system
        self.rolled_this_turn = False
        self.selling_mode = False
        self.sellable_props = []
        self.sell_index = 0

        self.trading_mode = False
        self.selecting_partner = False
        self.partner_index = 0
        self.trade_partner = None   # the other player
        self.trade_offer = {
    "partner": None,
    "give_props": [],
    "receive_props": [],
    "cash_offer": 0,
    "cash_request": 0
}

       
        self.trade_side = "give"   # toggle: "give" or "take"
        self.trade_index = 0



    def current_player(self):
        return self.players[self.current_index]

    def next_player(self):
        if self.extra_turn:
            self.extra_turn = False
            self.rolled_this_turn = False
            print(f"{self.current_player().name} gets another roll!")
            return

        self.current_index = (self.current_index + 1) % len(self.players)
        self.doubles_count = 0

        #  Clear last turn’s state
        self.prompt = None
        self.last_event = None
        self.available_property = None   # < IMPORTANT
        self.last_card = None

        self.rolled_this_turn = False
        print(f"\n--- {self.current_player().name}'s turn ---")
        
        


    def take_turn(self):
        
        player = self.current_player()

        d1, d2 = Dice.roll()
        self.last_roll = (d1, d2)
        total = d1 + d2
        print(f"{player.name} rolled {d1}+{d2} = {total}")

        if d1 == d2:
            self.doubles_count += 1
            if self.doubles_count == 3:
                print(f"{player.name} rolled three doubles → Jail!")
                player.position = 10
                self.in_jail[player] = 3
                self.extra_turn = False
                self.rolled_this_turn = True   # jail → no roll allowed
                return
            else:
                print(f"{player.name} rolled doubles! They get another roll.")
                self.extra_turn = True
                self.rolled_this_turn = False   #  don’t lock – allow another roll
        else:
            self.doubles_count = 0
            self.extra_turn = False
            self.rolled_this_turn = True       #  only lock if no doubles

        self.move_player(player, total)


        

    def move_player(self, player, steps):
        old_pos = player.position
        player.position = (player.position + steps) % len(self.board.spaces)

        # Passing GO
        if player.position < old_pos:
            print(f"{player.name} passed GO! +£200")
            player.balance += 200

        # Land on space
        spot = self.board.spaces[player.position]
        print(f"{player.name} landed on {spot.name}")

        # Reset prompts
        self.available_property = None
        self.prompt = None
        self.last_event = None

        # Handle landing
        if spot.spot_type == "property":
            if spot.owner is None or spot.owner == self.board.bank:
                self.available_property = spot
                self.prompt = f"Press B to buy {spot.name} (£{spot.price})"
            else:
                spot.landed_on(player, self.board, self)

        else:
            spot.landed_on(player, self.board, self)
            if self.last_card:
                self.prompt = f"Chance: {self.last_card}"



class ChanceCard:
    def __init__(self, description, effect):
        self.description = description
        self.effect = effect  # function(player, board, turn_manager)

class ChanceDeck:
    def __init__(self):
        self.cards = []
        self.build_deck()
        random.shuffle(self.cards)

    def build_deck(self):
        self.cards = [  # make sure self.cards is assigned here
            ChanceCard("Bank pays you dividend of £50",
                       lambda p, b, t: setattr(p, "balance", p.balance + 50)),
            ChanceCard("Pay £100 Repair Costs",
                       lambda p, b, t: setattr(p, "balance", max(0, p.balance - 100))),
            ChanceCard("Advance to GO",
                       lambda p, b, t: setattr(p, "position", 0)),
            ChanceCard("Go directly to Jail",
                       lambda p, b, t: (setattr(p, "position", 10),
                                        t and t.in_jail.__setitem__(p, 3))),
            ChanceCard("Collect £200",
                       lambda p, b, t: setattr(p, "balance", p.balance + 200)),
            ChanceCard("Pay Road Tax £50",
                       lambda p, b, t: b.bank.collect_tax(p, 50)),
        ]

    def draw(self):
        if not self.cards:  # reshuffle if empty
            self.build_deck()
            random.shuffle(self.cards)
        return self.cards.pop()


class Board:
    def __init__(self):
        self.spaces = []
        self.bank = Bank()
        self.chance_deck = ChanceDeck()
        self.build_board()

    def build_board(self):
        self.spaces = [
            BoardSpot("GO", "go"),
            BoardSpot("Kia", "property", price=60, rent=2, colour_set="Brown"),
            BoardSpot("Chance", "chance"),
            BoardSpot("Hyundai", "property", price=60, rent=4, colour_set="Brown"),
            BoardSpot("ULEZ Tax", "tax", tax_amount=200),
            BoardSpot("Repair Shop", "property", price=200, rent=25),  
            BoardSpot("Toyota", "property", price=100, rent=6, colour_set="Light Blue"),
            BoardSpot("Chance", "chance"),
            BoardSpot("Volkswagen", "property", price=100, rent=6, colour_set="Light Blue"),
            BoardSpot("Nissan", "property", price=120, rent=8, colour_set="Light Blue"),
            BoardSpot("Jail (Just Visiting)", "jail", visiting=True),
            BoardSpot("Mazda", "property", price=140, rent=10, colour_set="Pink"),
            BoardSpot("Special", "property", price=150, rent=11),  # keep as non-colour
            BoardSpot("Subaru", "property", price=140, rent=10, colour_set="Pink"),
            BoardSpot("Honda", "property", price=160, rent=12, colour_set="Pink"),
            BoardSpot("Repair Shop", "property", price=200, rent=25),
            BoardSpot("Ford", "property", price=180, rent=14, colour_set="Orange"),
            BoardSpot("Chance", "chance"),
            BoardSpot("Jeep", "property", price=180, rent=14, colour_set="Orange"),
            BoardSpot("Chevrolet", "property", price=200, rent=16, colour_set="Orange"),
            BoardSpot("Free Parking", "free_parking"),
            BoardSpot("Dodge", "property", price=220, rent=18, colour_set="Red"),
            BoardSpot("Chance", "chance"),
            BoardSpot("Ram", "property", price=220, rent=18, colour_set="Red"),
            BoardSpot("Buick", "property", price=240, rent=20, colour_set="Red"),
            BoardSpot("Repair Shop", "property", price=200, rent=25),
            BoardSpot("GMC", "property", price=260, rent=22, colour_set="Yellow"),
            BoardSpot("Mini", "property", price=260, rent=22, colour_set="Yellow"),
            BoardSpot("Special", "property", price=150, rent=11),
            BoardSpot("Fiat", "property", price=280, rent=24, colour_set="Yellow"),
            BoardSpot("Go To Jail", "go_to_jail"),
            BoardSpot("Land Rover", "property", price=300, rent=26, colour_set="Green"),
            BoardSpot("Lexus", "property", price=300, rent=26, colour_set="Green"),
            BoardSpot("Chance", "chance"),
            BoardSpot("Acura", "property", price=360, rent=28, colour_set="Green"),
            BoardSpot("Repair Shop", "property", price=200, rent=25),
            BoardSpot("Chance", "chance"),
            BoardSpot("Alfa Romeo", "property", price=350, rent=35, colour_set="Dark Blue"),
            BoardSpot("Road Tax", "tax", tax_amount=100),
            BoardSpot("Jaguar", "property", price=400, rent=50, colour_set="Dark Blue"),

        ]
        for i, spot in enumerate(self.spaces):
            if spot.spot_type == "property":
                if 0 <= i <= 10:  # top row
                    spot.house_cost = 50
                elif 11 <= i <= 20:  # right column
                    spot.house_cost = 100
                elif 21 <= i <= 30:  # bottom row
                    spot.house_cost = 150
                elif 31 <= i <= 39:  # left column
                    spot.house_cost = 200
            

       
        # Give properties to bank
        for space in self.spaces:
            if space.spot_type == "property":
                self.bank.add_property(space)
class BoardSpot:
    def __init__(self, name, spot_type="property", price=0, rent=0, tax_amount=0, visiting=False, colour_set=None, house_cost=0):
        self.name = name
        self.spot_type = spot_type  # "property", "chance", "jail", etc.
        self.price = price
        self.rent = rent
        self.tax_amount = tax_amount
        self.visiting = visiting
        self.owner = None
        self.colour_set = colour_set # whihch set it belongs to, if any
        self.house_cost = house_cost  # cost for garages
        self.garages = 0  # 0–4
        self.dealership = False

    def is_owned(self):
        return self.owner is not None and self.spot_type == "property"

    def landed_on(self, player, board=None, turn_manager=None):
            if self.spot_type == "property":
                if self.owner is None or self.owner == board.bank:
                    print(f"{player.name} can buy {self.name} for £{self.price}")
                    if turn_manager:
                        turn_manager.available_property = self
                elif self.owner != player:
                    rent = self.rent
                    if self.garages > 0:
                        rent *= (self.garages + 1)  # 1 garage = 2× rent, 2 garages = 3×, etc.
                    if self.dealership:
                        rent *= 5  # dealership = 5× base rent
                    print(f"{player.name} pays £{rent} rent to {self.owner.name}")
                    player.balance -= rent
                    self.owner.balance += rent
                    if turn_manager:
                        turn_manager.available_property = None
                        turn_manager.last_event = f"{player.name} paid £{rent} rent to {self.owner.name}"
                else:
                    print(f"{player.name} landed on their own property {self.name}.")
                    if turn_manager:
                        turn_manager.available_property = None
                        if self.can_build_garage(player, board):
                            turn_manager.prompt = f"Press H to build Garage on {self.name} (£{self.house_cost})"
                        elif self.garages == 4 and not self.dealership:
                            turn_manager.prompt = f"Press J to build Dealership on {self.name} (£{self.house_cost * 2})"

            elif self.spot_type == "tax":
                print(f"{player.name} pays {self.name} of £{self.tax_amount}")
                board.bank.collect_tax(player, self.tax_amount)
                if turn_manager:
                    turn_manager.available_property = None
                    turn_manager.last_event = f"{player.name} paid £{self.tax_amount} in {self.name}"

            elif self.spot_type == "chance":
                card = board.chance_deck.draw()
                print(f"{player.name} drew Chance: {card.description}")
                if turn_manager:
                    turn_manager.last_card = card.description
                    turn_manager.available_property = None
                old_pos = player.position
                card.effect(player, board, turn_manager)
                if player.position != old_pos:
                    new_spot = board.spaces[player.position]
                    new_spot.landed_on(player, board, turn_manager)

            elif self.spot_type == "jail":
                if self.visiting:
                    print(f"{player.name} is just visiting Jail.")
                else:
                    print(f"{player.name} is stuck in Jail!")
                if turn_manager:
                    turn_manager.available_property = None

            elif self.spot_type == "go_to_jail":
                print(f"{player.name} goes directly to Jail!")
                player.position = 10
                if turn_manager:
                    turn_manager.in_jail[player] = 3
                    turn_manager.available_property = None

            elif self.spot_type == "free_parking":
                print(f"{player.name} relaxes at Free Parking.")
                if turn_manager:
                    turn_manager.available_property = None

            elif self.spot_type == "go":
                print(f"{player.name} collects £200 for passing GO")
                player.balance += 200
                if turn_manager:
                    turn_manager.available_property = None

    def can_build_garage(self, player, board):
        if self.spot_type != "property" or self.owner != player:
            return False
        if self.dealership:
            return False
        if self.garages >= 4:
            return False
        # Must be part of a colour set (exclude Repair Shops / Special)
        if not self.colour_set:
            return False
        # Must own all properties in the colour set
        group = [s for s in board.spaces if s.colour_set == self.colour_set]
        if not all(s.owner == player for s in group):
            return False
        return True


    def build_garage(self, player, board):
        if self.can_build_garage(player, board):
            if player.balance >= self.house_cost:
                player.balance -= self.house_cost
                self.garages += 1
                return True
        return False
    
    def build_dealership(self, player, board):
        if not self.colour_set:  # no garages on Repair/Special
            return False
        if self.owner == player and self.garages == 4 and not self.dealership:
            if player.balance >= self.house_cost * 2:
                player.balance -= self.house_cost * 2
                self.garages = 0
                self.dealership = True
                return True
        return False

    def calculate_rent(self):
        rent = self.rent
        if self.dealership:
            rent *= 5  # dealership rent multiplier
        elif self.garages > 0:
            rent *= (1 + self.garages)  # each garage increases rent
        return rent

def main():
    clock = pygame.time.Clock()
    ui = UserInterface(screen)
    loader = GameLoaded(ui)
    board, players, turn_manager = None, None, None

    state = "loader"
    loader.start()
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            #  State Handling 
            if state == "start":
                ui.handle_start_events(event)

            elif state == "menu":
                new_state = ui.handle_menu_events(event)
                if new_state:
                    state = new_state 

            elif state == "player_setup":
                new_state = ui.handle_player_setup_events(event)
                if new_state:
                    state = new_state 

            elif state == "character_select":   
                new_state = ui.handle_character_select_events(event)
                if new_state:
                    state = new_state

            elif state == "board_setup":
                board = Board()
                players = [Player(f"Player {pid}", colour) for pid, colour in ui.player_colours.items()]
                turn_manager = TurnManager(players, board)
                board.turn_manager = turn_manager

                # Selling state
                turn_manager.selling_mode = False
                turn_manager.sellable_props = []
                turn_manager.sell_index = 0
                turn_manager.build_selected = None
                turn_manager.build_index = 0
                turn_manager.buildable_props = []

                state = "play"

            #  Gameplay Controls 
            elif state == "play":
                if turn_manager:
                    if event.type == pygame.KEYDOWN:

                       
                        # NORMAL GAME CONTROLS
                        
                        if not turn_manager.trading_mode and not turn_manager.selecting_partner:

                            #  Roll dice
                            if event.key == pygame.K_SPACE:
                                if not turn_manager.rolled_this_turn:
                                    turn_manager.take_turn()
                                else:
                                    print("You already rolled. Press ENTER to end your turn.")

                            #  Buy property
                            elif event.key == pygame.K_b:
                                if turn_manager.available_property:
                                    prop = turn_manager.available_property
                                    player = turn_manager.current_player()
                                    if board.bank.sell_property(prop, player):
                                        print(f"{player.name} bought {prop.name} for £{prop.price}")
                                        turn_manager.available_property = None
                                        turn_manager.prompt = None
                                    else:
                                        print(f"{player.name} cannot afford {prop.name}")

                            #  Toggle Selling Mode
                            elif event.key == pygame.K_s:
                                player = turn_manager.current_player()
                                if turn_manager.selling_mode:
                                    turn_manager.selling_mode = False
                                    turn_manager.prompt = None
                                    print(f"{player.name} exited selling mode.")
                                else:
                                    owned = [p for p in player.properties]
                                    if owned:
                                        turn_manager.selling_mode = True
                                        turn_manager.sellable_props = owned
                                        turn_manager.sell_index = 0
                                        first = owned[0]
                                        turn_manager.prompt = f"Selling: {first.name} (£{first.price}) - H/J to cycle, K to confirm, S to cancel"
                                    else:
                                        print(f"{player.name} has no properties to sell.")

                            #  Cycle H/J
                            elif event.key in (pygame.K_h, pygame.K_j):
                                step = -1 if event.key == pygame.K_h else 1
                                if turn_manager.selling_mode and turn_manager.sellable_props:
                                    # Selling cycle
                                    turn_manager.sell_index = (turn_manager.sell_index + step) % len(turn_manager.sellable_props)
                                    prop = turn_manager.sellable_props[turn_manager.sell_index]
                                    turn_manager.prompt = f"Selling: {prop.name} (£{prop.price}) - H/J to cycle, K to confirm, S to cancel"
                                elif turn_manager.buildable_props:
                                    # Building cycle
                                    turn_manager.build_index = (turn_manager.build_index + step) % len(turn_manager.buildable_props)
                                    prop = turn_manager.buildable_props[turn_manager.build_index]
                                    if prop.garages < 4:
                                        turn_manager.prompt = f"{prop.name}: Press H/J to cycle, G to build Garage (£{prop.house_cost})"
                                    elif prop.garages == 4 and not prop.dealership:
                                        turn_manager.prompt = f"{prop.name}: Press H/J to cycle, G to build Dealership (£{prop.house_cost*2})"

                            #  Confirm Sale
                            elif event.key == pygame.K_k and turn_manager.selling_mode:
                                if turn_manager.sellable_props:
                                    prop = turn_manager.sellable_props[turn_manager.sell_index]
                                    player = turn_manager.current_player()
                                    refund = prop.price + (prop.garages * prop.house_cost)
                                    if prop.dealership:
                                        refund += prop.house_cost * 2
                                    player.balance += refund
                                    prop.owner = board.bank
                                    prop.garages = 0
                                    prop.dealership = False
                                    board.bank.properties.append(prop)
                                    player.properties.remove(prop)
                                    print(f"{player.name} sold {prop.name} for £{refund}")
                                    turn_manager.last_event = f"{player.name} sold {prop.name}"

                                    if player.properties:
                                        turn_manager.sellable_props = player.properties
                                        turn_manager.sell_index = 0
                                        nxt = turn_manager.sellable_props[0]
                                        turn_manager.prompt = f"Selling: {nxt.name} (£{nxt.price}) - H/J to cycle, K to confirm, S to cancel"
                                    else:
                                        turn_manager.selling_mode = False
                                        turn_manager.prompt = None

                            #  Build garages/dealerships
                            elif event.key == pygame.K_g and turn_manager.buildable_props:
                                prop = turn_manager.buildable_props[turn_manager.build_index]
                                player = turn_manager.current_player()
                                if prop.garages < 4:
                                    if prop.build_garage(player, turn_manager.board):
                                        print(f"{player.name} built a garage on {prop.name}")
                                elif prop.garages == 4 and not prop.dealership:
                                    if prop.build_dealership(player, turn_manager.board):
                                        print(f"{player.name} upgraded {prop.name} to a dealership!")

                                # Update prompt
                                if prop.garages < 4:
                                    turn_manager.prompt = f"{prop.name}: Press H/J to cycle, G to build Garage (£{prop.house_cost})"
                                elif prop.garages == 4 and not prop.dealership:
                                    turn_manager.prompt = f"{prop.name}: Press H/J to cycle, G to build Dealership (£{prop.house_cost*2})"
                                else:
                                    turn_manager.prompt = None

                            #  Start trade → enter partner selection
                            elif event.key == pygame.K_t:
                                turn_manager.selecting_partner = True
                                turn_manager.partner_index = 0
                                turn_manager.trade_partner = None
                                print("Use ←/→ to choose a trade partner, Enter to confirm, Esc to cancel.")

                            #  End turn
                            elif event.key == pygame.K_RETURN:
                                turn_manager.next_player()

                        # PARTNER SELECTION MODE (←/→)
                     
                        elif turn_manager.selecting_partner:
                            other_players = [p for i, p in enumerate(turn_manager.players) if i != turn_manager.current_index]

                            if event.key == pygame.K_LEFT:
                                turn_manager.partner_index = (turn_manager.partner_index - 1) % len(other_players)
                                candidate = other_players[turn_manager.partner_index]
                                print(f"Selected {candidate.name} as potential partner")

                            elif event.key == pygame.K_RIGHT:
                                turn_manager.partner_index = (turn_manager.partner_index + 1) % len(other_players)
                                candidate = other_players[turn_manager.partner_index]
                                print(f"Selected {candidate.name} as potential partner")

                            elif event.key == pygame.K_RETURN:
                                partner = other_players[turn_manager.partner_index]
                                turn_manager.trade_partner = partner
                                turn_manager.trading_mode = True
                                turn_manager.selecting_partner = False
                                turn_manager.trade_offer = {
                                    "partner": partner,
                                    "give_props": [],
                                    "receive_props": [],
                                    "cash_offer": 0,
                                    "cash_request": 0
                                }
                                turn_manager.trade_side = "give"
                                turn_manager.trade_index = 0
                                print(f"Trade started with {partner.name}")

                            elif event.key == pygame.K_ESCAPE:
                                turn_manager.selecting_partner = False
                                print("Partner selection cancelled.")

                       
                        # TRADE MODE CONTROLS
                        
                        elif turn_manager.trading_mode:
                            if event.key == pygame.K_ESCAPE:
                                turn_manager.trading_mode = False
                                print("Trade cancelled.")

                            elif event.key == pygame.K_TAB:
                                turn_manager.trade_side = "receive" if turn_manager.trade_side == "give" else "give"
                                turn_manager.trade_index = 0

                            elif event.key in (pygame.K_h, pygame.K_j):
                                pool = (
                                    turn_manager.current_player().properties
                                    if turn_manager.trade_side == "give"
                                    else turn_manager.trade_partner.properties
                                )
                                if pool:
                                    step = -1 if event.key == pygame.K_h else 1
                                    turn_manager.trade_index = (turn_manager.trade_index + step) % len(pool)
                                    sel = pool[turn_manager.trade_index]
                                    print(f"Selected {sel.name} on {turn_manager.trade_side} side")

                            elif event.key == pygame.K_k:
                                pool = (
                                    turn_manager.current_player().properties
                                    if turn_manager.trade_side == "give"
                                    else turn_manager.trade_partner.properties
                                )
                                if pool:
                                    sel = pool[turn_manager.trade_index]
                                    key = "give_props" if turn_manager.trade_side == "give" else "receive_props"
                                    if sel in turn_manager.trade_offer[key]:
                                        turn_manager.trade_offer[key].remove(sel)
                                        print(f"Removed {sel.name} from {turn_manager.trade_side}")
                                    else:
                                        turn_manager.trade_offer[key].append(sel)
                                        print(f"Added {sel.name} to {turn_manager.trade_side}")

                            elif event.key == pygame.K_l:
                                if turn_manager.trade_side == "give":
                                    turn_manager.trade_offer["cash_offer"] += 25
                                    print(f"Cash offer now £{turn_manager.trade_offer['cash_offer']}")
                                else:
                                    turn_manager.trade_offer["cash_request"] += 25
                                    print(f"Cash request now £{turn_manager.trade_offer['cash_request']}")

                            elif event.key == pygame.K_RETURN:
                                giver = turn_manager.current_player()
                                partner = turn_manager.trade_partner
                                for p in turn_manager.trade_offer["give_props"]:
                                    giver.properties.remove(p)
                                    partner.properties.append(p)
                                    p.owner = partner
                                for p in turn_manager.trade_offer["receive_props"]:
                                    partner.properties.remove(p)
                                    giver.properties.append(p)
                                    p.owner = giver
                                if giver.balance >= turn_manager.trade_offer["cash_offer"]:
                                    giver.balance -= turn_manager.trade_offer["cash_offer"]
                                    partner.balance += turn_manager.trade_offer["cash_offer"]
                                if partner.balance >= turn_manager.trade_offer["cash_request"]:
                                    partner.balance -= turn_manager.trade_offer["cash_request"]
                                    giver.balance += turn_manager.trade_offer["cash_request"]
                                print(" Trade completed!")
                                turn_manager.trading_mode = False


        #  State Drawing 
        if state == "loader":
            loader.update()
            if loader.done:
                state = "start"

        elif state == "start":
            if ui.start_screen_active:
                ui.show_start_screen()
            else:
                state = "menu"

        elif state == "menu":
            ui.show_menu()

        elif state == "player_setup":
            ui.show_player_setup()

        elif state == "character_select":
            ui.show_character_select()

        elif state == "play":
            screen.fill(WHITE)
            ui.draw_board(board, players, turn_manager)

            if turn_manager:
                # refresh buildable list if not selling
                if not turn_manager.selling_mode:
                    player = turn_manager.current_player()
                    turn_manager.buildable_props = [
                        s for s in board.spaces
                        if (hasattr(s, "can_build_garage") and
                            (s.can_build_garage(player, board) or (s.garages == 4 and not s.dealership)))
                    ]
                    if turn_manager.buildable_props:
                        turn_manager.build_index %= len(turn_manager.buildable_props)
                        turn_manager.build_selected = turn_manager.buildable_props[turn_manager.build_index]
                    else:
                        turn_manager.build_selected = None

                prompt = turn_manager.prompt
                ui.show_hud(
                    players,
                    turn_manager.current_player(),
                    turn_manager.last_roll,
                    prompt,
                    turn_manager.last_event, turn_manager
                )

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()




if __name__ == "__main__":
    main()

        