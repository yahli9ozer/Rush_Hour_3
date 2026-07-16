import tkinter as tk

from app.core.board import Board
from app.core.constants import BOARD_SIZE, TARGET_VEHICLE_ID
from pathlib import Path


class BoardCanvas(tk.Canvas):
    CELL_SIZE = 90
    PADDING = 20
    EXIT_ROW = 2  # zero-based, third row

    def __init__(self, master, cell_click_callback=None, **kwargs):
        width = self.PADDING * 2 + self.CELL_SIZE * BOARD_SIZE + 40
        height = self.PADDING * 2 + self.CELL_SIZE * BOARD_SIZE

        super().__init__(
            master,
            width=width,
            height=height,
            bg="white",
            highlightthickness=0,
            **kwargs
        )

        self._color_map: dict[str, str] = {}
        self._board: Board | None = None
        self._selected_vehicle_id: str | None = None
        self._cell_click_callback = cell_click_callback
        self.sprites = {}
        self.asset_dir = Path("app/assets/vehicles")
        self._load_sprites()

        self.bind("<Button-1>", self._on_click)

    def draw_board(self, board: Board, selected_vehicle_id: str | None = None) -> None:
        self._board = board
        self._selected_vehicle_id = selected_vehicle_id

        self.delete("all")
        self._draw_grid()
        self._draw_exit()
        self._draw_vehicles(board)

        if board.is_goal():
            self.create_text(
                self.PADDING + (self.CELL_SIZE * BOARD_SIZE) / 2,
                self.PADDING + (self.CELL_SIZE * BOARD_SIZE) / 2,
                text="SOLVED",
                font=("Arial", 28, "bold"),
                fill="darkgreen"
            )

    def _draw_grid(self) -> None:
        x0 = self.PADDING
        y0 = self.PADDING
        board_px = self.CELL_SIZE * BOARD_SIZE

        self.create_rectangle(
            x0,
            y0,
            x0 + board_px,
            y0 + board_px,
           fill="#251e1a",
           width=3,
           outline="black"
        )

        for i in range(1, BOARD_SIZE):
            x = x0 + i * self.CELL_SIZE
            y = y0 + i * self.CELL_SIZE

            self.create_line(x, y0, x, y0 + board_px, fill="gray70", width=1)
            self.create_line(x0, y, x0 + board_px, y, fill="gray70", width=1)

    def _draw_exit(self) -> None:
        x0 = self.PADDING + BOARD_SIZE * self.CELL_SIZE
        y0 = self.PADDING + self.EXIT_ROW * self.CELL_SIZE
        y1 = y0 + self.CELL_SIZE

        self.create_rectangle(
            x0 - 2, y0 + 8, x0 + 22, y1 - 8,
            fill="white",
            outline="white"
        )

        self.create_text(
            x0 + 24,
            (y0 + y1) / 2,
            text="EXIT →",
            font=("Arial", 12, "bold"),
            fill="darkgreen",
            anchor="w"
        )

    def _draw_vehicles(self, board: Board) -> None:
        for vehicle_id in sorted(board.vehicles.keys()):
            vehicle = board.vehicles[vehicle_id]

            x1 = self.PADDING + vehicle.col * self.CELL_SIZE
            y1 = self.PADDING + vehicle.row * self.CELL_SIZE

            if vehicle.orientation == "H":
                board_w = vehicle.length * self.CELL_SIZE
                board_h = self.CELL_SIZE
                sprite_key = f"{vehicle_id}_H"
            else:
                board_w = self.CELL_SIZE
                board_h = vehicle.length * self.CELL_SIZE
                sprite_key = vehicle_id

            sprite = self.sprites.get(sprite_key)

            if sprite is not None:
                sprite_w = sprite.width()
                sprite_h = sprite.height()

                offset_x = (board_w - sprite_w) // 2
                offset_y = (board_h - sprite_h) // 2

                draw_x = x1 + offset_x
                draw_y = y1 + offset_y

                self.create_image(draw_x, draw_y, image=sprite, anchor="nw")

            is_selected = (vehicle_id == self._selected_vehicle_id)

            if is_selected:
                sel_x1 = x1 + 2
                sel_y1 = y1 + 2
                sel_x2 = x1 + board_w - 2
                sel_y2 = y1 + board_h - 2

                self.create_rectangle(
                    sel_x1, sel_y1, sel_x2, sel_y2,
                    outline="gold",
                    width=4
                )

    def _get_vehicle_color(self, vehicle_id: str) -> str:
        if vehicle_id == TARGET_VEHICLE_ID:
            return "#d62828"

        if vehicle_id not in self._color_map:
            palette = [
                "#8ecae6",
                "#219ebc",
                "#ffb703",
                "#fb8500",
                "#90be6d",
                "#43aa8b",
                "#577590",
                "#f28482",
                "#84a59d",
                "#cdb4db",
                "#ffd6a5",
                "#bde0fe",
                "#a8dadc",
                "#e9c46a",
                "#2a9d8f",
                "#bc6c25",
            ]
            self._color_map[vehicle_id] = palette[len(self._color_map) % len(palette)]

        return self._color_map[vehicle_id]

    def _on_click(self, event) -> None:
        if self._cell_click_callback is None:
            return

        row, col = self._event_to_cell(event.x, event.y)
        if row is None or col is None:
            return

        self._cell_click_callback(row, col)

    def _event_to_cell(self, x: int, y: int) -> tuple[int | None, int | None]:
        board_x = x - self.PADDING
        board_y = y - self.PADDING

        if board_x < 0 or board_y < 0:
            return None, None

        col = board_x // self.CELL_SIZE
        row = board_y // self.CELL_SIZE

        if not (0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE):
            return None, None

        return int(row), int(col)
    def _load_sprites(self):
        self.sprites = {}
        for path in self.asset_dir.glob("*.png"):
            self.sprites[path.stem] = tk.PhotoImage(file=str(path))

    def _sprite_key_for_vehicle(self, vehicle):
            if vehicle.orientation == "H":
                return f"{vehicle.name}_H"
            return vehicle.name   
    def _draw_vehicle_sprite(self, vehicle):
        key = self._sprite_key_for_vehicle(vehicle)
        sprite = self.sprites[key]

        if vehicle.orientation == "H":
            board_w = vehicle.length * self.cell_size
            board_h = self.cell_size
        else:
            board_w = self.cell_size
            board_h = vehicle.length * self.cell_size

        sprite_w = sprite.width()
        sprite_h = sprite.height()

        offset_x = (board_w - sprite_w) // 2
        offset_y = (board_h - sprite_h) // 2

        x = vehicle.col * self.cell_size + offset_x
        y = vehicle.row * self.cell_size + offset_y

        self.create_image(x, y, image=sprite, anchor="nw")    