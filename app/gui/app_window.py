import tkinter as tk

from app.gui.ga_screen import GAScreen
from app.gui.home_screen import HomeScreen
from app.gui.rush_hour_screen import RushHourScreen


class AppWindow(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("AI Solver Lab")
        self.resizable(False, False)

        self.current_screen = None
        self.show_home_screen()

    def _switch_screen(self, screen: tk.Frame) -> None:
        if self.current_screen is not None:
            self.current_screen.destroy()

        self.current_screen = screen
        self.current_screen.pack(fill="both", expand=True)

    def show_home_screen(self) -> None:
        self._switch_screen(
            HomeScreen(
                self,
                on_open_rush_hour=self.show_rush_hour_screen,
                on_open_ga=self.show_ga_screen,
            )
        )

    def show_rush_hour_screen(self) -> None:
        self._switch_screen(
            RushHourScreen(
                self,
                on_back=self.show_home_screen,
            )
        )

    def show_ga_screen(self) -> None:
        self._switch_screen(
            GAScreen(
                self,
                on_back=self.show_home_screen,
            )
        )