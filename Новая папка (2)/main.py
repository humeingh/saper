import pygame
import sys
from database import Database
from minesweeper import MinesweeperTab
from tools import CalculatorTab, PlannerTab

pygame.init()

WIDTH = 540
HEIGHT = 660
TOP_NAV_HEIGHT = 50

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Сапёр | Калькулятор | Ежедневник")

fonts = (
    pygame.font.SysFont("Arial", 18),
    pygame.font.SysFont("Arial", 22, bold=True),
    pygame.font.SysFont("Arial", 30, bold=True),
)

colors = {
    "bg": (240, 242, 245),
    "nav_bg": (45, 52, 64),
    "nav_active": (76, 132, 255),
    "nav_text": (255, 255, 255),
    "panel": (255, 255, 255),
    "border": (200, 205, 215),
    "dark": (30, 35, 45),
    "muted": (130, 135, 145),
    "blue": (65, 120, 240),
    "green": (46, 170, 90),
    "red": (225, 70, 70),
    "orange": (245, 155, 40),
}


def main():
    db = Database("app_data.db")
    tabs = {
        "Сапёр": MinesweeperTab(WIDTH, TOP_NAV_HEIGHT, fonts, colors),
        "Калькулятор": CalculatorTab(WIDTH, TOP_NAV_HEIGHT, fonts, colors),
        "Ежедневник": PlannerTab(WIDTH, TOP_NAV_HEIGHT, fonts, colors, db),
    }
    active_tab = "Сапёр"
    nav_rects = {}
    clock = pygame.time.Clock()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                db.conn.close()
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for tab_name, rect in nav_rects.items():
                    if rect.collidepoint(event.pos):
                        active_tab = tab_name
                        break

            tabs[active_tab].handle_event(event)

        screen.fill(colors["bg"])

        pygame.draw.rect(screen, colors["nav_bg"], (0, 0, WIDTH, TOP_NAV_HEIGHT))
        tab_width = WIDTH // len(tabs)
        for idx, tab_name in enumerate(tabs):
            rect = pygame.Rect(idx * tab_width, 0, tab_width, TOP_NAV_HEIGHT)
            nav_rects[tab_name] = rect
            if tab_name == active_tab:
                pygame.draw.rect(screen, colors["nav_active"], rect)
            lbl = fonts[1].render(tab_name, True, colors["nav_text"])
            screen.blit(lbl, lbl.get_rect(center=rect.center))

        tabs[active_tab].draw(screen)

        pygame.display.flip()
        clock.tick(30)


if __name__ == "__main__":
    main()
