import pygame
import random

NUM_COLORS = {
    1: (0, 0, 255),
    2: (0, 128, 0),
    3: (255, 0, 0),
    4: (0, 0, 128),
    5: (128, 0, 0),
    6: (0, 128, 128),
    7: (0, 0, 0),
    8: (100, 100, 100),
}


class MinesweeperTab:
    DIFFICULTIES = {
        "Лёгкий": {"size": 9, "mines": 10},
        "Средний": {"size": 12, "mines": 22},
        "Сложный": {"size": 16, "mines": 40},
    }

    def __init__(self, width, top_nav_height, fonts, colors):
        self.width = width
        self.top_nav = top_nav_height
        self.font_sm, self.font_md, _ = fonts
        self.colors = colors

        self.current_diff = "Лёгкий"
        self.diff_rects = {}
        self.reset_btn_rect = pygame.Rect(width - 135, top_nav_height + 55, 115, 36)
        self.set_difficulty("Лёгкий")

    def set_difficulty(self, diff_name):
        self.current_diff = diff_name
        cfg = self.DIFFICULTIES[diff_name]
        self.grid_size = cfg["size"]
        self.mines_count = cfg["mines"]

        board_area_size = 480
        self.cell_size = board_area_size // self.grid_size
        actual_board_px = self.cell_size * self.grid_size
        self.offset_x = (self.width - actual_board_px) // 2
        self.offset_y = self.top_nav + 105
        self.reset_game()

    def reset_game(self):
        self.board = [[0] * self.grid_size for _ in range(self.grid_size)]
        self.revealed = [[False] * self.grid_size for _ in range(self.grid_size)]
        self.flagged = [[False] * self.grid_size for _ in range(self.grid_size)]
        self.game_over = False
        self.win = False
        self.first_click = True

    def place_mines(self, safe_r, safe_c):
        placed = 0
        while placed < self.mines_count:
            r = random.randint(0, self.grid_size - 1)
            c = random.randint(0, self.grid_size - 1)
            if abs(r - safe_r) <= 1 and abs(c - safe_c) <= 1:
                continue
            if self.board[r][c] != -1:
                self.board[r][c] = -1
                placed += 1

        for r in range(self.grid_size):
            for c in range(self.grid_size):
                if self.board[r][c] == -1:
                    continue
                count = sum(
                    1
                    for dr in (-1, 0, 1)
                    for dc in (-1, 0, 1)
                    if 0 <= r + dr < self.grid_size
                    and 0 <= c + dc < self.grid_size
                    and self.board[r + dr][c + dc] == -1
                )
                self.board[r][c] = count

    def reveal_cell(self, r, c):
        if self.flagged[r][c] or self.revealed[r][c]:
            return
        if self.first_click:
            self.place_mines(r, c)
            self.first_click = False

        self.revealed[r][c] = True
        if self.board[r][c] == -1:
            self.game_over = True
            for rr in range(self.grid_size):
                for cc in range(self.grid_size):
                    if self.board[rr][cc] == -1:
                        self.revealed[rr][cc] = True
            return

        if self.board[r][c] == 0:
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < self.grid_size and 0 <= nc < self.grid_size:
                        self.reveal_cell(nr, nc)

        unrevealed = sum(
            not self.revealed[rr][cc]
            for rr in range(self.grid_size)
            for cc in range(self.grid_size)
        )
        if unrevealed == self.mines_count:
            self.win = True
            self.game_over = True

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
            self.reset_game()

        if event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = event.pos
            for name, rect in self.diff_rects.items():
                if rect.collidepoint(mx, my) and event.button == 1:
                    self.set_difficulty(name)
                    return

            if self.reset_btn_rect.collidepoint(mx, my) and event.button == 1:
                self.reset_game()
                return

            if not self.game_over:
                c = (mx - self.offset_x) // self.cell_size
                r = (my - self.offset_y) // self.cell_size
                if 0 <= r < self.grid_size and 0 <= c < self.grid_size:
                    if event.button == 1:
                        self.reveal_cell(r, c)
                    elif event.button == 3 and not self.revealed[r][c]:
                        self.flagged[r][c] = not self.flagged[r][c]

    def draw(self, surf):
        c_blue = self.colors["blue"]
        c_panel = self.colors["panel"]
        c_border = self.colors["border"]
        c_dark = self.colors["dark"]

        x_cursor = 20
        for name in self.DIFFICULTIES:
            rect = pygame.Rect(x_cursor, self.top_nav + 12, 110, 32)
            self.diff_rects[name] = rect
            color = c_blue if self.current_diff == name else c_panel
            txt_color = (255, 255, 255) if self.current_diff == name else c_dark
            pygame.draw.rect(surf, color, rect, border_radius=6)
            pygame.draw.rect(surf, c_border, rect, 1, border_radius=6)
            lbl = self.font_sm.render(name, True, txt_color)
            surf.blit(lbl, lbl.get_rect(center=rect.center))
            x_cursor += 120

        flags_used = sum(sum(row) for row in self.flagged)
        status = f"Осталось мин: {self.mines_count - flags_used}"
        status_color = c_dark
        if self.game_over:
            status = "ПОБЕДА!" if self.win else "ВЫ ПРОИГРАЛИ!"
            status_color = self.colors["green"] if self.win else self.colors["red"]

        surf.blit(self.font_md.render(status, True, status_color), (20, self.top_nav + 60))

        pygame.draw.rect(surf, c_blue, self.reset_btn_rect, border_radius=6)
        rst_lbl = self.font_sm.render("Заново (R)", True, (255, 255, 255))
        surf.blit(rst_lbl, rst_lbl.get_rect(center=self.reset_btn_rect.center))

        cell_font = pygame.font.SysFont("Arial", max(14, self.cell_size // 2), bold=True)
        for r in range(self.grid_size):
            for c in range(self.grid_size):
                x = self.offset_x + c * self.cell_size
                y = self.offset_y + r * self.cell_size
                rect = pygame.Rect(x, y, self.cell_size, self.cell_size)

                if self.revealed[r][c]:
                    if self.board[r][c] == -1:
                        pygame.draw.rect(surf, self.colors["red"], rect)
                        pygame.draw.circle(surf, (20, 20, 20), rect.center, self.cell_size // 4)
                    else:
                        pygame.draw.rect(surf, (235, 238, 242), rect)
                        if self.board[r][c] > 0:
                            num = cell_font.render(str(self.board[r][c]), True, NUM_COLORS[self.board[r][c]])
                            surf.blit(num, num.get_rect(center=rect.center))
                else:
                    pygame.draw.rect(surf, (185, 192, 204), rect)
                    if self.flagged[r][c]:
                        pad = self.cell_size // 4
                        pygame.draw.polygon(
                            surf,
                            self.colors["orange"],
                            [
                                (x + pad, y + pad),
                                (x + self.cell_size - pad, y + self.cell_size // 2),
                                (x + pad, y + self.cell_size - pad),
                            ],
                        )

                pygame.draw.rect(surf, (140, 145, 155), rect, 1)
