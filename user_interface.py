class UserInterface:
    def __init__(self, screen):
        self.screen = screen
        self.start_screen_active = True
        self.menu_options = ["New Game", "Load Game", "Quit"]  
        self.selected_option = 0
        self.player_count = 2 
        self.colour_options = ["Red", "Blue", "Green", "Yellow"]  
        self.selected_colour = 0
        self.current_player = 1
        self.player_colours = {}  

        # character colour selection

    def show_character_select(self):
        self.screen.fill(WHITE)
        title = font.render(
            f"Player {self.current_player}: Choose Your Colour", True, BLACK
        )
        self.screen.blit(title, (150, 150))

        for i, colour in enumerate(self.colour_options):
            text_colour = (200, 50, 50) if i == self.selected_colour else BLACK
            label = font.render(colour, True, text_colour)
            self.screen.blit(label, (300, 250 + i * 50))

        pygame.display.update()


    def handle_character_select_events(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.selected_colour = (self.selected_colour - 1) % len(self.colour_options)
            elif event.key == pygame.K_DOWN:
                self.selected_colour = (self.selected_colour + 1) % len(self.colour_options)
            elif event.key == pygame.K_RETURN:
                chosen_colour = self.colour_options[self.selected_colour]

                # prevent duplicate colours
                if chosen_colour in self.player_colours.values():
                    print(f"Colour {chosen_colour} already taken! Choose another.")
                else:
                    self.player_colours[self.current_player] = chosen_colour
                    print(f"Player {self.current_player} chose {chosen_colour}")

                    if self.current_player < self.player_count:
                        self.current_player += 1
                    else:
                        return "board_setup"  # all players selected, go to board setup
        return None
    def show_game_screen(self, board):
        self.screen.fill(WHITE)
        text = font.render(f"Game Playing with {self.player_count} players!", True, BLACK)
        self.screen.blit(text, (160, 150))

        y = 250
        for p, colour in self.player_colours.items():
            player_text = font.render(f"Player {p}: {colour}", True, BLACK)
            self.screen.blit(player_text, (200, y))
            y += 50

        # Show board spaces in console
        board.display_board()
        pygame.display.update()

    #start screens
    def show_loader(self):
        self.screen.fill(WHITE)
        text = font.render("Loading Car Tycoon...", True, BLACK)
        self.screen.blit(text, (200, 250))
        pygame.display.update()

    def show_start_screen(self):
        self.screen.fill(WHITE)
        title = font.render("Welcome to Car Tycoon", True, BLACK)
        start_text = font.render("Press ENTER to Start", True, BLACK)
        self.screen.blit(title, (200, 200))
        self.screen.blit(start_text, (180, 300))
        pygame.display.update()

# checking if the user pressed enter to start the game
    def handle_start_events(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
            self.start_screen_active = False
    #menu screen
    def show_menu(self):
        self.screen.fill(WHITE)
        title = font.render("Main Menu", True, BLACK)
        self.screen.blit(title, (300, 150))

        for i, option in enumerate(self.menu_options):
            colour = (0, 100, 200) if i == self.selected_option else BLACK
            label = font.render(option, True, colour)
            self.screen.blit(label, (320, 250 + i * 50))

        pygame.display.update()
    
        

    def handle_menu_events(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.selected_option = (self.selected_option - 1) % len(self.menu_options)
            elif event.key == pygame.K_DOWN:
                self.selected_option = (self.selected_option + 1) % len(self.menu_options)
            elif event.key == pygame.K_RETURN:
                choice = self.menu_options[self.selected_option]
                if choice == "New Game":
                    return "player_setup"
                elif choice == "Load Game":
                    print("Load Game selected (not implemented yet).")
                elif choice == "Quit":
                    pygame.quit()
                    sys.exit()
        return None
    #choosing how many players you want to play with
    def show_player_setup(self):
        self.screen.fill(WHITE)
        title = font.render("Player Setup", True, BLACK)
        self.screen.blit(title, (300, 150))

        instr = font.render("Use LEFT/RIGHT to choose players, ENTER to confirm", True, BLACK)
        self.screen.blit(instr, (50, 250))

        count_text = font.render(f"Number of Players: {self.player_count}", True, (0, 100, 200))
        self.screen.blit(count_text, (220, 350))

        pygame.display.update()

    def handle_player_setup_events(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_LEFT:
                self.player_count = max(2, self.player_count - 1)
            elif event.key == pygame.K_RIGHT:
                self.player_count = min(4, self.player_count + 1)
            elif event.key == pygame.K_RETURN:
                print(f"Selected {self.player_count} players")
                self.current_player = 1
                self.player_colours = {}
                return "character_select" 

    def show_hud(self, players, current_player, last_roll=None, prompt=None, last_event=None, turn_manager=None):
        sidebar_width = 240
        # Draw sidebar background directly on screen
        pygame.draw.rect(self.screen, (230, 230, 230), (0, 0, sidebar_width, self.screen.get_height()))

        font = pygame.font.SysFont("Arial", 26, bold=True)
        y = 20
        y_offset = 120
        COLOUR_MAP = {
    "Red": (200, 0, 0),
    "Blue": (0, 0, 200),
    "Green": (0, 200, 0),
    "Yellow": (200, 200, 0),
}
       

        # Player balances
        for p in players:
            col = COLOUR_MAP.get(p.colour, (0, 0, 0))
            prefix = "▶ " if p == current_player else "  "
            text = font.render(f"{prefix}{p.name}: £{p.balance}", True, col)
            self.screen.blit(text, (10, y_offset))
            y_offset += 40

        # Dice roll
        if last_roll:
            d1, d2 = last_roll
            roll_text = font.render(f"Last roll: {d1} + {d2} = {d1+d2}", True, (0, 0, 0))
            self.screen.blit(roll_text, (10, y))
            y += 40

        # Event
        if last_event:
            lines = self.wrap_text(last_event, font, sidebar_width - 20)
            for line in lines:
                evt = pygame.font.SysFont("Arial", 20).render(line, True, (150, 0, 0))
                self.screen.blit(evt, (10, y))
                y += 25

        # Prompt
        if prompt:
            if isinstance(prompt, str):   # case 1: single message
                # pick colour depending on type of message
                if prompt.startswith("Press B to buy"):
                    text_colour = (0, 150, 0)
                elif prompt.startswith("Chance:"):
                    text_colour = (255, 140, 0)
                elif "build" in prompt.lower():
                    text_colour = (0, 0, 180)
                else:
                    text_colour = (50, 50, 50)  # default

                lines = self.wrap_text(prompt, font, sidebar_width - 20)
                for line in lines:
                    surf = pygame.font.SysFont("Arial", 18).render(line, True, text_colour)
                    self.screen.blit(surf, (10, y))
                    y += 22

            elif isinstance(prompt, list) and prompt:   # case 2: build options list
                build_width = 300
                pygame.draw.rect(self.screen, (245, 245, 220),
                                (self.screen.get_width() - build_width, 0,
                                build_width, self.screen.get_height()))

                build_font = pygame.font.SysFont("Arial", 20, bold=True)
                self.screen.blit(build_font.render("Build options:", True, (0, 0, 150)),
                                (self.screen.get_width() - build_width + 10, 20))

                y_build = 60
                item_font = pygame.font.SysFont("Arial", 18)
                for idx, s in enumerate(prompt, 1):
                    if s.garages < 4:
                        line = f"{idx}) {s.name} (Garage £{s.house_cost})"
                    else:
                        line = f"{idx}) {s.name} (Dealership £{s.house_cost*2})"
                    text = item_font.render(line, True, (0, 100, 0))
                    self.screen.blit(text, (self.screen.get_width() - build_width + 15, y_build))
                    y_build += 25

        # Bottom instruction
        instr_font = pygame.font.SysFont("Arial", 18)
        instr = instr_font.render("Press SPACE to roll", True, (50, 50, 50))
        self.screen.blit(instr, (10, self.screen.get_height() - 40))

                #  Build panel on the right 
        hud_width = 250
        right_x = self.screen.get_width() - hud_width
        panel_rect = (right_x, 0, hud_width, self.screen.get_height())
        pygame.draw.rect(self.screen, (245, 245, 245), panel_rect)

        ry = 40
        title = font.render("Build Menu", True, (0, 100, 0))
        self.screen.blit(title, (right_x + 20, ry))
        ry += 40

        if turn_manager and turn_manager.buildable_props:
            for i, prop in enumerate(turn_manager.buildable_props):
                col = (255, 165, 0) if i == turn_manager.build_index else BLACK
                label = font.render(f"{prop.name}", True, col)
                self.screen.blit(label, (right_x + 20, ry))
                ry += 30
        
        #  TRADE HUD (right side) 
        if turn_manager and getattr(turn_manager, "trading_mode", False):
            trade_width = 300
            trade_x = self.screen.get_width() - trade_width
            pygame.draw.rect(self.screen, (220, 245, 245), (trade_x, 0, trade_width, self.screen.get_height()))

            title_font = pygame.font.SysFont("Arial", 22, bold=True)
            small_font = pygame.font.SysFont("Arial", 18)

            # Title
            self.screen.blit(title_font.render("TRADE MODE", True, (0, 100, 100)), (trade_x + 10, 20))

            # Partner
            partner = turn_manager.trade_partner.name if turn_manager.trade_partner else "None"
            self.screen.blit(small_font.render(f"With: {partner}", True, (0, 0, 0)), (trade_x + 10, 60))

            #  Your Offer (Give) 
            self.screen.blit(small_font.render("You Give:", True, (120, 0, 0)), (trade_x + 10, 100))
            y = 130
            pool = turn_manager.current_player().properties
            for i, prop in enumerate(pool):
                # highlight if currently selected in trade mode
                is_selected = (turn_manager.trade_side == "give" and i == turn_manager.trade_index)
                color = (0, 200, 0) if is_selected else (0, 0, 0)  # green highlight in trade HUD
                marker = "✔ " if prop in turn_manager.trade_offer["give_props"] else ""
                self.screen.blit(small_font.render(f"{marker}{prop.name} (£{prop.price})", True, color), (trade_x + 20, y))
                y += 20

            if turn_manager.trade_offer["cash_offer"] > 0:
                self.screen.blit(small_font.render(f"- £{turn_manager.trade_offer['cash_offer']} cash", True, (0, 0, 0)), (trade_x + 20, y))
                y += 20

            #  Your Request (Receive) 
            self.screen.blit(small_font.render("You Get:", True, (0, 120, 0)), (trade_x + 10, y + 10))
            y += 40
            pool = turn_manager.trade_partner.properties if turn_manager.trade_partner else []
            for i, prop in enumerate(pool):
                is_selected = (turn_manager.trade_side == "receive" and i == turn_manager.trade_index)
                color = (0, 200, 0) if is_selected else (0, 0, 0)   # green highlight in trade HUD
                marker = "✔ " if prop in turn_manager.trade_offer["receive_props"] else ""
                self.screen.blit(small_font.render(f"{marker}{prop.name} (£{prop.price})", True, color), (trade_x + 20, y))
                y += 20

            if turn_manager.trade_offer["cash_request"] > 0:
                self.screen.blit(small_font.render(f"- £{turn_manager.trade_offer['cash_request']} cash", True, (0, 0, 0)), (trade_x + 20, y))
                y += 20

            # Controls hint 
            y += 30
            instructions = " Left and Right arrows: choose other player| H/J: Cycle | K: Add/Remove | L: Cash | Tab: Swap side | Enter: Confirm | Esc: Cancel"
            lines = self.wrap_text(instructions, small_font, trade_width - 20)
            for line in lines:
                self.screen.blit(small_font.render(line, True, (50, 50, 50)), (trade_x + 10, y))
                y += 20



        
    def show_turn_info(self, current_player):
        text = font.render(f"{current_player.name}'s turn - Press SPACE to roll", True, BLACK)
        self.screen.blit(text, (50, 50)) 
    
        

        return None
    
    def _render_text_fit(self, text, max_w, max_h, base_size):
        for size in range(base_size, 7, -2):
            f = pygame.font.SysFont("Arial", size)
            words = text.split()
            lines, line = [], ""
            for w in words:
                test = (line + " " + w).strip()
                if f.size(test)[0] <= max_w or not line:
                    line = test
                else:
                    lines.append(line)
                    line = w
            if line:
                lines.append(line)

            line_h = f.get_linesize()
            total_h = line_h * len(lines)

            
            if total_h <= max_h and all(f.size(s)[0] <= max_w for s in lines):
                surf = pygame.Surface((max_w, total_h), pygame.SRCALPHA)
                y = 0
                for s in lines:
                    ts = f.render(s, True, (0, 0, 0))
                    surf.blit(ts, ((max_w - ts.get_width()) // 2, y))
                    y += line_h
                return surf

        
        f = pygame.font.SysFont("Arial", 10)
        safe_text = text if len(text) > 2 else text + "..."
        ts = f.render(safe_text, True, (0, 0, 0))

        # scale down if still too big
        scale = min(max_w / max(1, ts.get_width()), max_h / max(1, ts.get_height()))
        if scale < 1:
            ts = pygame.transform.smoothscale(
                ts,
                (max(1, int(ts.get_width() * scale)),
                max(1, int(ts.get_height() * scale)))
            )
        return ts
    
    def wrap_text(self, text, font, max_width):
        if not text:
            return [""]

        words = text.split()
        lines, line = [], ""

        for w in words:
            test = (line + " " + w).strip()
            if font.size(test)[0] <= max_width or not line:
                line = test
            else:
                lines.append(line)
                line = w
        if line:
            lines.append(line)

        return lines


    def draw_board(self, board, players, turn_manager=None):
        width, height = self.screen.get_size()
        pygame.draw.rect(self.screen, (255, 255, 255), (250, 0, width - 250, height))

        # Board geometry
        board_size = min(width, height) - 40
        margin_x = (width - board_size) // 2
        margin_y = (height - board_size) // 2
        corner_size = board_size // 8
        edge_len = (board_size - 2 * corner_size) // 9

        positions = []
        # Top row
        positions.append((margin_x, margin_y, corner_size, corner_size))
        for i in range(9):
            positions.append((margin_x + corner_size + i * edge_len, margin_y, edge_len, corner_size))
        positions.append((margin_x + corner_size + 9 * edge_len, margin_y, corner_size, corner_size))
        # Right column
        for i in range(9):
            positions.append((margin_x + corner_size + 9 * edge_len,
                            margin_y + corner_size + i * edge_len, corner_size, edge_len))
        positions.append((margin_x + corner_size + 9 * edge_len,
                        margin_y + corner_size + 9 * edge_len, corner_size, corner_size))
        # Bottom row
        for i in range(9):
            positions.append((margin_x + corner_size + (8 - i) * edge_len,
                            margin_y + corner_size + 9 * edge_len, edge_len, corner_size))
        positions.append((margin_x, margin_y + corner_size + 9 * edge_len, corner_size, corner_size))
        # Left column
        for i in range(9):
            positions.append((margin_x, margin_y + corner_size + (8 - i) * edge_len, corner_size, edge_len))

        set_colours = {
            "Brown": (150, 75, 0),
            "Light Blue": (173, 216, 230),
            "Pink": (255, 192, 203),
            "Orange": (255, 165, 0),
            "Red": (220, 20, 60),
            "Yellow": (255, 255, 0),
            "Green": (0, 128, 0),
            "Dark Blue": (0, 0, 139),
        }

        PAD = 6  # inner padding for text & colour strips

        for i, (x, y, w, h) in enumerate(positions):
            pygame.draw.rect(self.screen, (0, 0, 0), (x, y, w, h), 3)
            spot = board.spaces[i] if i < len(board.spaces) else None
        
            if spot and hasattr(board, "turn_manager"):
                tm = board.turn_manager
                if hasattr(tm, "build_selected") and tm.build_selected == spot:
                    pygame.draw.rect(self.screen, (255, 215, 0), (x, y, w, h), 5)
                if hasattr(tm, "sell_selected") and tm.sell_selected == spot:
                    pygame.draw.rect(self.screen, (255, 0, 0), (x, y, w, h), 5)  # red outline



            # Colour strip
            if spot and getattr(spot, "colour_set", None):
                colour = set_colours.get(spot.colour_set)
                if colour:
                    strip = max(8, h // 6)
                    if i <= 10:      # top -> strip at bottom
                        pygame.draw.rect(self.screen, colour, (x + 3, y + h - strip - 3, w - 6, strip))
                    elif 11 <= i <= 19:  # right -> strip on left
                        pygame.draw.rect(self.screen, colour, (x + 3, y + 3, strip, h - 6))
                    elif 20 <= i <= 30:  # bottom -> strip at top
                        pygame.draw.rect(self.screen, colour, (x + 3, y + 3, w - 6, strip))
                    else:             # left -> strip on right
                        pygame.draw.rect(self.screen, colour, (x + w - strip - 3, y + 3, strip, h - 6))

            # Text (single render, rotate once, then center)
            if spot:
                name = spot.name
                base = max(10, min(w, h) // 3)

                if i <= 10:         # top (faces inward)
                    angle = 180
                    max_w, max_h = w - PAD, h - PAD
                elif 11 <= i <= 19: # right (faces left)
                    angle = 90
                    # pre-rotation box is swapped
                    max_w, max_h = h - PAD, w - PAD
                elif 20 <= i <= 30: # bottom (upright)
                    angle = 0
                    max_w, max_h = w - PAD, h - PAD
                else:               # left (faces right)
                    angle = -90
                    max_w, max_h = h - PAD, w - PAD

                label = self._render_text_fit(name, max(10, max_w), max(10, max_h), base)
                label = pygame.transform.rotate(label, angle)

                tx = x + (w - label.get_width()) // 2
                ty = y + (h - label.get_height()) // 2
                self.screen.blit(label, (tx, ty))

            if spot and spot.spot_type == "property" and spot.owner and spot.owner != board.bank:
                owner_colour = {"Red": (200, 0, 0), "Blue": (0, 0, 200),
                                "Green": (0, 200, 0), "Yellow": (200, 200, 0)}.get(spot.owner.colour, (0, 0, 0))
                pygame.draw.circle(self.screen, owner_colour, (x + w - 12, y + 12), 6)
            
            if spot and spot.spot_type == "property" and spot.owner and spot.owner != board.bank:
                if spot.dealership:
                    pygame.draw.rect(self.screen, (0, 0, 0), (x + 4, y + 4, w - 8, h - 8), 2)
                elif spot.garages > 0:
                    for g in range(spot.garages):
                        pygame.draw.rect(self.screen, (0, 0, 0),
                                         (x + 4 + g * 8, y + h - 14, 6, 6))




        # Tokens
        colour_map = {
            "Red": (200, 0, 0),
            "Blue": (0, 0, 200),
            "Green": (0, 200, 0),
            "Yellow": (200, 200, 0)
        }

        for idx, p in enumerate(players):
            pos_index = p.position % len(positions)
            px, py, w, h = positions[pos_index]
            offx = (idx % 2) * (w // 4) - (w // 8)
            offy = (idx // 2) * (h // 4) - (h // 8)

            # Token center
            cx, cy = px + w // 2 + offx, py + h // 2 + offy
            radius = max(8, min(w, h) // 5)

            # Draw base token
            pygame.draw.circle(self.screen, colour_map.get(p.colour, (0, 0, 0)), (cx, cy), radius)

            #  Highlight if player is selected as trade partner
            if (turn_manager and turn_manager.selecting_partner):
                other_players = [pl for i, pl in enumerate(turn_manager.players) if i != turn_manager.current_index]
                if other_players and p == other_players[turn_manager.partner_index]:
                    pygame.draw.circle(self.screen, (255, 215, 0), (cx, cy), radius + 4, 3)  # gold highlight ring

        
            
        if hasattr(board, "turn_manager") and board.turn_manager.selling_mode:
            tm = board.turn_manager
            if tm.sellable_props:
                sel = tm.sellable_props[tm.sell_index]
                idx = board.spaces.index(sel)
                x, y, w, h = positions[idx]
                pygame.draw.rect(self.screen, (200, 0, 0), (x+3, y+3, w-6, h-6), 5)