import pygame

import Building_interiors
import Notebook
import Player
import Settings
import objects
from Game_loop import Overworld


def main():
    pygame.init()
    try:
        pygame.display.set_caption("Kotowaza")
        pygame.display.set_icon(objects.icon)
        pygame.display.set_mode(
            (Settings.SCREEN_WIDTH, Settings.SCREEN_HEIGHT), pygame.RESIZABLE
        )

        if Settings.RUN_INTRO:
            import kotowaza_intro

            kotowaza_intro.run()

        overworld = Overworld()
        clock = pygame.time.Clock()
        notebook_background = None

        while True:
            events = pygame.event.get()
            screen = pygame.display.get_surface()
            for event in events:
                if event.type == pygame.QUIT:
                    return
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return
                    if event.key == pygame.K_TAB:
                        if notebook_background is None:
                            notebook_background = screen.copy()
                        else:
                            notebook_background = None
                        Notebook.frame_pointer = 0

            if notebook_background is not None:
                Notebook.run_notebook_screen(screen, True, notebook_background)
            else:
                if Player.building:
                    Building_interiors.update(events)
                else:
                    overworld.update(events)

                if Player.building:
                    Building_interiors.render(screen, Player.building)
                else:
                    overworld.render(screen)

            pygame.display.flip()
            clock.tick(Settings.FPS_CAP)
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
