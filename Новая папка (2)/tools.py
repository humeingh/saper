import pygame


class CalculatorTab:
    BUTTONS = [
        ["C", "⌫", "%", "/"],
        ["7", "8", "9", "*"],
        ["4", "5", "6", "-"],
        ["1", "2", "3", "+"],
        ["00", "0", ".", "="],
    ]

    def __init__(self, width, top_nav_height, fonts, colors):
        self.width = width
        self.top_nav = top_nav_height
        self.font_sm, self.font_md, self.font_lg = fonts
        self.colors = colors
        self.expression = ""
        self.btn_rects = []

    def process_input(self, key):
        if key == "C":
            self.expression = ""
        elif key == "⌫":
            self.expression = self.expression[:-1]
        elif key == "=":
            if not self.expression:
                return
            try:
                safe_expr = self.expression.replace("%", "/100")
                val = eval(safe_expr, {"__builtins__": None}, {})
                if isinstance(val, float) and val.is_integer():
                    val = int(val)
                else:
                    val = round(val, 8)
                self.expression = str(val)
            except Exception:
                self.expression = "Ошибка"
        else:
            if self.expression == "Ошибка":
                self.expression = ""
            if len(self.expression) < 22:
                self.expression += key

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for label, rect in self.btn_rects:
                if rect.collidepoint(event.pos):
                    self.process_input(label)
                    return

        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self.process_input("=")
            elif event.key == pygame.K_BACKSPACE:
                self.process_input("⌫")
            elif event.key == pygame.K_ESCAPE:
                self.process_input("C")
            elif event.unicode in "0123456789+-*/.%":
                self.process_input(event.unicode)

    def draw(self, surf):
        disp_rect = pygame.Rect(30, self.top_nav + 25, self.width - 60, 110)
        pygame.draw.rect(surf, self.colors["panel"], disp_rect, border_radius=10)
        pygame.draw.rect(surf, self.colors["border"], disp_rect, 2, border_radius=10)

        expr_text = self.expression if self.expression else "0"
        expr_surf = self.font_lg.render(expr_text, True, self.colors["dark"])
        surf.blit(expr_surf, (disp_rect.right - expr_surf.get_width() - 20, disp_rect.y + 45))

        hint_surf = self.font_sm.render("Поддерживается ввод с клавиатуры", True, self.colors["muted"])
        surf.blit(hint_surf, (disp_rect.x + 15, disp_rect.y + 12))

        self.btn_rects.clear()
        start_y = self.top_nav + 160
        btn_w = (self.width - 60 - 3 * 12) // 4
        btn_h = 78

        for r_idx, row in enumerate(self.BUTTONS):
            for c_idx, label in enumerate(row):
                bx = 30 + c_idx * (btn_w + 12)
                by = start_y + r_idx * (btn_h + 12)
                rect = pygame.Rect(bx, by, btn_w, btn_h)
                self.btn_rects.append((label, rect))

                if label == "=":
                    bg, fg = self.colors["green"], (255, 255, 255)
                elif label in ("C", "⌫"):
                    bg, fg = self.colors["red"], (255, 255, 255)
                elif label in ("/", "*", "-", "+", "%"):
                    bg, fg = (220, 228, 245), self.colors["blue"]
                else:
                    bg, fg = self.colors["panel"], self.colors["dark"]

                pygame.draw.rect(surf, bg, rect, border_radius=8)
                pygame.draw.rect(surf, self.colors["border"], rect, 1, border_radius=8)
                lbl_surf = self.font_md.render(label, True, fg)
                surf.blit(lbl_surf, lbl_surf.get_rect(center=rect.center))


class PlannerTab:
    def __init__(self, width, top_nav_height, fonts, colors, db):
        self.width = width
        self.top_nav = top_nav_height
        self.font_sm, self.font_md, _ = fonts
        self.colors = colors
        self.db = db

        self.input_text = ""
        self.input_rect = pygame.Rect(25, top_nav_height + 55, width - 155, 42)
        self.add_btn_rect = pygame.Rect(width - 120, top_nav_height + 55, 95, 42)
        self.task_hitboxes = []

    def add_current_task(self):
        if self.input_text.strip():
            self.db.add_task(self.input_text)
            self.input_text = ""

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self.add_current_task()
            elif event.key == pygame.K_BACKSPACE:
                self.input_text = self.input_text[:-1]
            else:
                if event.unicode and event.unicode.isprintable() and len(self.input_text) < 38:
                    self.input_text += event.unicode

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            if self.add_btn_rect.collidepoint(mx, my):
                self.add_current_task()
                return

            for task_id, done, row_rect, del_rect in self.task_hitboxes:
                if del_rect.collidepoint(mx, my):
                    self.db.delete_task(task_id)
                    return
                if row_rect.collidepoint(mx, my):
                    self.db.toggle_task(task_id, done)
                    return

    def draw(self, surf):
        title = self.font_md.render("Мои задачи (сохраняются в SQLite БД)", True, self.colors["dark"])
        surf.blit(title, (25, self.top_nav + 18))

        pygame.draw.rect(surf, self.colors["panel"], self.input_rect, border_radius=6)
        pygame.draw.rect(surf, self.colors["blue"], self.input_rect, 2, border_radius=6)

        if self.input_text:
            txt_surf = self.font_sm.render(self.input_text + "|", True, self.colors["dark"])
        else:
            txt_surf = self.font_sm.render("Введите текст задачи с клавиатуры...", True, self.colors["muted"])
        surf.blit(txt_surf, (self.input_rect.x + 12, self.input_rect.y + 10))

        pygame.draw.rect(surf, self.colors["green"], self.add_btn_rect, border_radius=6)
        add_lbl = self.font_sm.render("Добавить", True, (255, 255, 255))
        surf.blit(add_lbl, add_lbl.get_rect(center=self.add_btn_rect.center))

        tasks = self.db.get_tasks()
        self.task_hitboxes.clear()
        y_cursor = self.top_nav + 115

        if not tasks:
            empty_lbl = self.font_sm.render("Список задач пуст. Добавьте первую запись выше!", True, self.colors["muted"])
            surf.blit(empty_lbl, (25, y_cursor + 10))
            return

        for task_id, content, done in tasks[:9]:
            row_rect = pygame.Rect(25, y_cursor, self.width - 50, 46)
            del_rect = pygame.Rect(row_rect.right - 42, y_cursor + 7, 32, 32)
            self.task_hitboxes.append((task_id, done, row_rect, del_rect))

            pygame.draw.rect(surf, self.colors["panel"], row_rect, border_radius=6)
            pygame.draw.rect(surf, self.colors["border"], row_rect, 1, border_radius=6)

            cb_rect = pygame.Rect(row_rect.x + 12, y_cursor + 13, 20, 20)
            pygame.draw.rect(
                surf,
                self.colors["green"] if done else self.colors["border"],
                cb_rect,
                0 if done else 2,
                border_radius=4,
            )

            t_color = self.colors["muted"] if done else self.colors["dark"]
            t_surf = self.font_sm.render(content, True, t_color)
            surf.blit(t_surf, (cb_rect.right + 12, y_cursor + 12))
            if done:
                line_y = y_cursor + 23
                pygame.draw.line(
                    surf,
                    self.colors["muted"],
                    (cb_rect.right + 12, line_y),
                    (cb_rect.right + 12 + t_surf.get_width(), line_y),
                    2,
                )

            pygame.draw.rect(surf, self.colors["red"], del_rect, border_radius=5)
            x_lbl = self.font_sm.render("X", True, (255, 255, 255))
            surf.blit(x_lbl, x_lbl.get_rect(center=del_rect.center))

            y_cursor += 54
