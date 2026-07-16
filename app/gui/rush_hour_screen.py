import tkinter as tk
from tkinter import messagebox

from app.core.move import Move
from app.core.state import PlaybackStep
from app.gui.board_canvas import BoardCanvas
from app.parser.puzzle_parser import PuzzleParser
from app.parser.puzzle_repository import PuzzleRepository
from app.solvers.solver_dispatcher import SolverDispatcher
from app.solvers.solver_result import SolverResult
from app.solvers.problem_generator import ProblemGenerator


class RushHourScreen(tk.Frame):
    ANIMATION_DELAY_MS = 500

    def __init__(self, parent, on_back):
        """
        Finalized UI with Fixed Packing, Robust Geometry, and High Contrast Labels.
        """
        super().__init__(parent)
        self.on_back = on_back
        
        # 1. Update title
        if hasattr(parent, "title"):
            parent.title("AI Solver Lab - Rush Hour")

        # --- 2. Data Initialization ---
        self.puzzles = PuzzleRepository.load_all()
        self.current_index = 0
        self.playback_steps = []
        self.current_step_index = 0
        self.selected_vehicle_id = None
        self.selected_cell = None
        self.animation_job = None

        # --- 3. Top Navigation ---
        self.back_button = tk.Button(self, text="⬅ Back", command=self.on_back)
        self.back_button.pack(anchor="nw", padx=10, pady=5)
        
        self.title_label = tk.Label(self, text="Rush Hour Solver", font=("Arial", 16, "bold"))
        self.title_label.pack(pady=2)

        self.encoding_label = tk.Label(self, text="", font=("Consolas", 10), wraplength=700)
        self.encoding_label.pack(pady=5)

        # Puzzle Nav
        p_nav = tk.Frame(self)
        p_nav.pack(pady=5)
        tk.Button(p_nav, text="Previous", width=12, command=self.show_previous_puzzle).pack(side=tk.LEFT, padx=5)
        tk.Button(p_nav, text="Next", width=12, command=self.show_next_puzzle).pack(side=tk.LEFT, padx=5)

        # Main Layout Container
        main_content = tk.Frame(self)
        main_content.pack(padx=10, pady=5, fill=tk.BOTH, expand=True)

        # Left Side: Game Board
        self.board_canvas = BoardCanvas(main_content, cell_click_callback=self.handle_board_click)
        self.board_canvas.pack(side=tk.LEFT, padx=(0, 15))

        # Right Side: Control Panel
        side_panel = tk.Frame(main_content)
        side_panel.pack(side=tk.LEFT, fill=tk.Y)

        # --- Group A: Manual Play ---
        m_frame = tk.LabelFrame(side_panel, text=" Manual Play ", font=("Arial", 10, "bold"), padx=5, pady=5)
        m_frame.pack(fill="x", pady=(0, 10))
        
        self.selection_label = tk.Label(m_frame, text="Selected: none", fg="blue")
        self.selection_label.pack()
        
        self.legal_moves_label = tk.Label(m_frame, text="Moves: -", font=("Consolas", 9))
        self.legal_moves_label.pack()
        
        tk.Button(m_frame, text="Clear Selection", command=self.clear_selection).pack(pady=2)

        # --- Group B: Solver ---
        s_frame = tk.LabelFrame(side_panel, text=" Solver ", font=("Arial", 10, "bold"), padx=5, pady=5)
        s_frame.pack(fill="x", pady=(0, 10))
        
        solver_names = SolverDispatcher.available_solver_names()
        self.selected_solver_name = tk.StringVar(value=solver_names[0] if solver_names else "")
        tk.OptionMenu(s_frame, self.selected_solver_name, *solver_names).pack(fill="x")
        
        tk.Button(s_frame, text="Run Solver", command=self.run_selected_solver).pack(fill="x", pady=2)
        tk.Button(s_frame, text="Animate", command=self.animate_solution).pack(fill="x", pady=2)

        # FIX: Explicitly set fg="black" so it's readable on the light background
        self.solver_stats_label = tk.Label(
            s_frame, 
            text="Ready.", 
            font=("Consolas", 9), 
            bg="#eeeeee",    # Light Gray
            fg="#000000",    # Solid Black Text
            relief=tk.SUNKEN, 
            justify="left", 
            pady=8,
            padx=5
        )
        self.solver_stats_label.pack(fill="x", pady=5)

        # --- Group C: Benchmark ---
        b_frame = tk.LabelFrame(side_panel, text=" Benchmark ", font=("Arial", 10, "bold"), padx=5, pady=5)
        b_frame.pack(fill="x", pady=(0, 10))
        
        t_f = tk.Frame(b_frame)
        t_f.pack()
        tk.Label(t_f, text="Timeout (ms):").pack(side=tk.LEFT)
        self.timeout_var = tk.StringVar(value="15000")
        tk.Entry(t_f, textvariable=self.timeout_var, width=8).pack(side=tk.LEFT, padx=5)
        
        tk.Button(b_frame, text="Run 40 Puzzles", command=self.run_batch_benchmark).pack(fill="x", pady=5)

        # --- Group D: Generator ---
        g_frame = tk.LabelFrame(side_panel, text=" Generator ", font=("Arial", 10, "bold"), padx=5, pady=5)
        g_frame.pack(fill="x")
        
        d_f = tk.Frame(g_frame)
        d_f.pack()
        tk.Label(d_f, text="Depth:").pack(side=tk.LEFT)
        self.depth_entry = tk.Entry(d_f, width=5)
        self.depth_entry.insert(0, "10")
        self.depth_entry.pack(side=tk.LEFT, padx=5)
        tk.Button(g_frame, text="Generate", bg="#fff3cd", command=self.on_generate_click).pack(fill="x", pady=5)

        # --- 4. Bottom Playback Controls ---
        pb_f = tk.Frame(self)
        pb_f.pack(pady=10)
        tk.Button(pb_f, text="Step Back", command=self.show_previous_step).pack(side=tk.LEFT, padx=5)
        tk.Button(pb_f, text="Step Forward", command=self.show_next_step).pack(side=tk.LEFT, padx=5)

        self.step_label = tk.Label(self, text="", font=("Arial", 11, "bold"))
        self.step_label.pack()
        
        self.status_label = tk.Label(self, text="", font=("Arial", 11))
        self.status_label.pack(pady=5)

        # --- 5. Robust Sizing and Initialization ---
        self._load_current_puzzle()
        self.update_idletasks()

        if hasattr(parent, "geometry"):
            parent.minsize(1100, 920)
            parent.geometry("1100x920")
            parent.resizable(True, True)

    def _set_status_message(self, message: str) -> None:
        self.status_label.config(
            text=f"Puzzle {self.current_index + 1} / {len(self.puzzles)}   |   {message}"
        )

    def _original_board_for_current_puzzle(self):
        encoding = self.puzzles[self.current_index]
        return PuzzleParser.parse(encoding)

    def _load_current_puzzle(self) -> None:
        self.stop_animation()

        encoding = self.puzzles[self.current_index]
        board = PuzzleParser.parse(encoding)

        self.encoding_label.config(text=encoding)

        self.playback_steps = [PlaybackStep(step_index=0, board=board, move=None)]
        self.current_step_index = 0
        self.selected_vehicle_id = None
        self.selected_cell = None
        self.success = False
        self.last_solver_result = None
        self.solver_stats_label.config(text="No solver result yet.")
        self._render_current_step()
        self._set_status_message("Ready")

    def _get_current_board(self):
        return self.playback_steps[self.current_step_index].board

    def _render_current_step(self) -> None:
        step = self.playback_steps[self.current_step_index]
        self.board_canvas.draw_board(
            step.board,
            selected_vehicle_id=self.selected_vehicle_id
        )

        if step.move is None:
            move_text = "Initial board"
        else:
            move_text = f"Move: {step.move}"

        self.step_label.config(
            text=f"Step {step.step_index} / {len(self.playback_steps) - 1}   |   {move_text}"
        )

        self._refresh_selection_info()

    def _refresh_selection_info(self) -> None:
        if self.selected_vehicle_id is None or self.selected_cell is None:
            self.selection_label.config(text="Selected: none")
            self.legal_moves_label.config(text="Legal moves: -")
            return

        board = self._get_current_board()
        vehicle = board.vehicles[self.selected_vehicle_id]
        moves = [
            str(m)
            for m in sorted(
                board.get_legal_moves(),
                key=lambda m: (m.vehicle_id, m.direction, abs(m.delta))
            )
            if m.vehicle_id == self.selected_vehicle_id
        ]

        self.selection_label.config(
            text=(
                f"Selected: {vehicle.vehicle_id}\n"
                f"Clicked cell: {self.selected_cell}\n"
                f"Orientation: {vehicle.orientation}"
            )
        )
        self.legal_moves_label.config(
            text="Legal moves: " + (", ".join(moves) if moves else "none")
        )

    def _update_solver_stats(self, result: SolverResult) -> None:
        self.solver_stats_label.config(
            text=(
                f"Solver: {result.solver_name}\n"
                f"Success: {result.success}\n"
                f"Runtime: {result.runtime_sec:.4f}s\n"
                f"Moves: {result.solution_length}\n"
                f"Expanded: {result.expanded_nodes}\n"
                f"Generated: {result.generated_nodes}\n"
                f"Memory est.: {result.memory_estimate}\n"
                f"Message: {result.message}"
            )
        )

    def run_selected_solver(self) -> None:
        self.stop_animation()

        solver_name = self.selected_solver_name.get()
        if not solver_name:
            self._set_status_message("No solver selected.")
            return

        try:
            initial_board = self._original_board_for_current_puzzle()
            result = SolverDispatcher.solve(solver_name, initial_board)
            self.last_solver_result = result
            self._update_solver_stats(result)

            if result.success and result.playback_steps:
                self.playback_steps = result.playback_steps
                self.current_step_index = 0
                self.selected_vehicle_id = None
                self.selected_cell = None
                self.success = result.playback_steps[-1].board.is_goal()
                self._render_current_step()
                self._set_status_message(f"{solver_name} solved the puzzle.")
            else:
                self._set_status_message(f"{solver_name} did not find a solution.")

        except Exception as e:
            self._set_status_message(f"Solver error: {e}")
            messagebox.showerror("Solver Error", str(e))

    def animate_solution(self) -> None:
        if not self.last_solver_result or not self.last_solver_result.success:
            self._set_status_message("No successful solver result to animate.")
            return

        if len(self.playback_steps) <= 1:
            self._set_status_message("No solution steps available.")
            return

        self.stop_animation()
        self.current_step_index = 0
        self._render_current_step()
        self._set_status_message("Animating solution...")
        self._animate_next_step()

    def _animate_next_step(self) -> None:
        if self.current_step_index >= len(self.playback_steps) - 1:
            self.animation_job = None
            self._set_status_message("Animation complete.")
            return

        self.current_step_index += 1
        self._render_current_step()

        final_board = self.playback_steps[self.current_step_index].board
        if final_board.is_goal():
            self.success = True

        self.animation_job = self.after(self.ANIMATION_DELAY_MS, self._animate_next_step)

    def stop_animation(self) -> None:
        if self.animation_job is not None:
            self.after_cancel(self.animation_job)
            self.animation_job = None
            self._set_status_message("Animation stopped.")

    def show_previous_puzzle(self) -> None:
        self.current_index = (self.current_index - 1) % len(self.puzzles)
        self._load_current_puzzle()

    def show_next_puzzle(self) -> None:
        self.current_index = (self.current_index + 1) % len(self.puzzles)
        self._load_current_puzzle()

    def show_previous_step(self) -> None:
        self.stop_animation()
        if self.current_step_index > 0:
            self.current_step_index -= 1
            self.selected_vehicle_id = None
            self.selected_cell = None
            self._render_current_step()
            self._set_status_message("Moved to previous step")

    def show_next_step(self) -> None:
        self.stop_animation()
        if self.current_step_index < len(self.playback_steps) - 1:
            self.current_step_index += 1
            self.selected_vehicle_id = None
            self.selected_cell = None
            self._render_current_step()
            self._set_status_message("Moved to next step")

    def reset_to_initial_state(self) -> None:
        self.stop_animation()
        initial_board = self._original_board_for_current_puzzle()
        self.playback_steps = [PlaybackStep(
            step_index=0,
            board=initial_board,
            move=None
        )]
        self.current_step_index = 0
        self.selected_vehicle_id = None
        self.selected_cell = None
        self.success = False
        self._render_current_step()
        self._set_status_message("Path reset")

    def clear_selection(self) -> None:
        self.selected_vehicle_id = None
        self.selected_cell = None
        self._render_current_step()
        self._set_status_message("Selection cleared")

    def handle_board_click(self, row: int, col: int) -> None:
        if self.success:
            self._set_status_message("Puzzle already solved. Reset or change puzzle.")
            return

        self.stop_animation()

        board = self._get_current_board()
        grid = board.occupancy_grid()
        clicked_vehicle_id = grid[row][col]

        if self.selected_vehicle_id is None:
            if clicked_vehicle_id is None:
                self._set_status_message("First click must be on a vehicle.")
                return

            self.selected_vehicle_id = clicked_vehicle_id
            self.selected_cell = (row, col)
            self._render_current_step()
            self._set_status_message(
                f"Selected {clicked_vehicle_id} at {(row, col)}"
            )
            return

        if clicked_vehicle_id is not None and clicked_vehicle_id != self.selected_vehicle_id:
            self.selected_vehicle_id = clicked_vehicle_id
            self.selected_cell = (row, col)
            self._render_current_step()
            self._set_status_message(
                f"Selected {clicked_vehicle_id} at {(row, col)}"
            )
            return

        if clicked_vehicle_id == self.selected_vehicle_id:
            self.selected_cell = (row, col)
            self._render_current_step()
            self._set_status_message(
                f"Updated selected square for {clicked_vehicle_id} to {(row, col)}"
            )
            return

        self._try_move_from_selected_cell_to(row, col)

    def _try_move_from_selected_cell_to(self, row: int, col: int) -> None:
        if self.selected_vehicle_id is None or self.selected_cell is None:
            return

        board = self._get_current_board()
        vehicle = board.vehicles[self.selected_vehicle_id]

        clicked_row, clicked_col = self.selected_cell

        if vehicle.orientation == "H":
            if row != vehicle.row:
                self._set_status_message("Horizontal vehicle move must stay on same row.")
                return

            raw_delta = col - clicked_col
            if raw_delta == 0:
                self._set_status_message("Second click must be on a different square.")
                return

            if raw_delta < 0:
                anchor_col = vehicle.col
                delta = col - anchor_col
                direction = "L"
            else:
                anchor_col = vehicle.col + vehicle.length - 1
                delta = col - anchor_col
                direction = "R"

        else:
            if col != vehicle.col:
                self._set_status_message("Vertical vehicle move must stay in same column.")
                return

            raw_delta = row - clicked_row
            if raw_delta == 0:
                self._set_status_message("Second click must be on a different square.")
                return

            if raw_delta < 0:
                anchor_row = vehicle.row
                delta = row - anchor_row
                direction = "U"
            else:
                anchor_row = vehicle.row + vehicle.length - 1
                delta = row - anchor_row
                direction = "D"

        if delta == 0:
            self._set_status_message("Target does not change the vehicle position.")
            return

        move = Move(vehicle.vehicle_id, delta, direction)

        legal_moves = set(board.get_legal_moves())
        if move not in legal_moves:
            self._set_status_message(f"Illegal move: {move}")
            return

        next_board = board.apply_move(move)

        self.playback_steps = self.playback_steps[:self.current_step_index + 1]

        next_step = PlaybackStep(
            step_index=len(self.playback_steps),
            board=next_board,
            move=move
        )

        self.playback_steps.append(next_step)
        self.current_step_index += 1
        self.selected_vehicle_id = None
        self.selected_cell = None
        self._render_current_step()

        if next_board.is_goal():
            self.success = True
            self._set_status_message(f"Applied move {move} | SOLVED")
            messagebox.showinfo("Success", "Puzzle solved!")
        else:
            self.success = False
            self._set_status_message(f"Applied move {move}")

    def run_batch_benchmark(self) -> None:
        """
        Executes a benchmark for 40 puzzles with real-time logging and a pre-run warning.
        Calculates averages manually to avoid external library dependencies.
        """
        from app.parser.puzzle_parser import PuzzleParser
        from tkinter import messagebox

        # 1. Retrieve and validate timeout
        try:
            timeout_ms_str = self.timeout_var.get()
            timeout_ms = float(timeout_ms_str)
            if timeout_ms <= 0:
                raise ValueError
            timeout_sec = timeout_ms / 1000.0
        except (ValueError, AttributeError):
            messagebox.showerror("Invalid Input", "Please enter a valid positive number for the timeout in ms.")
            return

        # 2. Pre-run Warning
        warning_msg = (
            f"This will solve 40 puzzles using 3 different solvers.\n"
            f"Global Timeout: {timeout_ms}ms per puzzle.\n\n"
            "The GUI may become unresponsive during execution.\n"
            "Do you want to proceed?"
        )
        if not messagebox.askyesno("Batch Benchmark", warning_msg):
            return

        self._set_status_message("Benchmark in progress... Check terminal for updates.")
        self.update()

        try:
            # 3. Solver Initialization
            solver_names = ["BFS", "A* (Blocking)", "A* (Advanced Blocking)"]
            solvers = []
            for name in solver_names:
                s = SolverDispatcher.create_solver(name)
                s.name = name
                solvers.append(s)

            # 4. Statistics Setup
            stats = {}
            categories = ["BEGINNER", "INTERMEDIATE", "ADVANCED"]
            metrics = ["N", "d/N", "Time", "EBF", "avgH", "Min", "Avg", "Max"]

            for cat in categories:
                stats[cat] = {s_name: {m: 0.0 for m in metrics} for s_name in solver_names}
                for s_name in solver_names:
                    stats[cat][s_name]["count"] = 0

            print("\n" + "="*50)
            print("🚀 STARTING BATCH BENCHMARK")
            print("="*50)

            # 5. Execution Loop with Progress Logging
            for i, puzzle_str in enumerate(self.puzzles[:40]):
                puzzle_id = i + 1
                current_board = PuzzleParser.parse(puzzle_str)
                
                # Assign category by index
                if puzzle_id <= 10: current_cat = "BEGINNER"
                elif puzzle_id <= 25: current_cat = "INTERMEDIATE"
                else: current_cat = "ADVANCED"

                for solver in solvers:
                    # Logging progress to terminal
                    print(f"[{current_cat}] Solving Puzzle {puzzle_id}/40 with {solver.name}...", end="\r")
                    
                    result = solver.solve(current_board, timeout=timeout_sec)
                    
                    # Update counts and metrics
                    d = len(result.moves) if result.moves else 0
                    n = result.expanded_nodes
                    
                    target_stats = stats[current_cat][solver.name]
                    target_stats["count"] += 1
                    target_stats["N"] += n
                    target_stats["d/N"] += (d / n) if n > 0 else 0
                    target_stats["Time"] += result.runtime_sec * 1000
                    target_stats["EBF"] += getattr(result, 'ebf', 0)
                    target_stats["avgH"] += getattr(result, 'avg_h', 0)
                    target_stats["Min"] += getattr(result, 'min_depth', 0)
                    target_stats["Avg"] += getattr(result, 'avg_depth', 0)
                    target_stats["Max"] += getattr(result, 'max_depth', 0)

            # 6. Final Table Output (formatted for the report)
            print("\n\n" + "="*110)
            header = f"{'Category':<12} | {'Solver':<20} | {'N':<8} | {'d/N':<6} | {'Time(ms)':<8} | {'EBF':<5} | {'avgH':<6} | {'Min':<4} | {'Avg':<4} | {'Max':<4}"
            print(header)
            print("-" * 110)

            for cat in categories:
                for s_name in solver_names:
                    data = stats[cat][s_name]
                    cnt = data["count"]
                    if cnt == 0: continue

                    row = (
                        f"{cat:<12} | "
                        f"{s_name:<20} | "
                        f"{data['N']/cnt:<8.1f} | "
                        f"{data['d/N']/cnt:<6.3f} | "
                        f"{data['Time']/cnt:<8.1f} | "
                        f"{data['EBF']/cnt:<5.2f} | "
                        f"{data['avgH']/cnt:<6.2f} | "
                        f"{data['Min']/cnt:<4.1f} | "
                        f"{data['Avg']/cnt:<4.1f} | "
                        f"{data['Max']/cnt:<4.1f}"
                    )
                    print(row)
                print("-" * 110)

            self._set_status_message("Benchmark complete.")
            # Matching the success dialog in Screenshot 2026-05-04 at 16.54.48.jpg
            messagebox.showinfo("Success", "Batch Benchmark Complete!\nCheck your terminal for the final table.")

        except Exception as e:
            self._set_status_message(f"Benchmark Error: {e}")
            print(f"\nCritical Error during benchmarking: {e}")


    def on_generate_click(self) -> None:
        """
        Handles the puzzle generation process and updates the GUI.
        """
        try:
            # 1. Validate user input
            depth_str = self.depth_entry.get()
            if not depth_str.isdigit():
                messagebox.showerror("Input Error", "Please enter a valid number for depth.")
                return
            
            desired_depth = int(depth_str)
            self._set_status_message(f"Generating puzzle (Target: {desired_depth} moves)...")
            self.update() # Refresh GUI to show status

            # 2. Run the generator (Now unpacking the tuple!)
            generator = ProblemGenerator()
            new_puzzle_str, actual_depth = generator.generate(desired_depth)
            
            if new_puzzle_str == "Failed":
                messagebox.showwarning("Generator", "Failed to generate a puzzle. Check console logs.")
                self._set_status_message("Generation failed.")
                return

            # 3. Inject the new puzzle into the current session
            self.puzzles.append(new_puzzle_str)
            self.current_index = len(self.puzzles) - 1
            
            # 4. Load and render
            self._load_current_puzzle()
            
            # 5. Tell the truth in the UI
            if actual_depth == desired_depth:
                messagebox.showinfo("Success", f"Perfect match! Puzzle of exactly {actual_depth} moves created and loaded.")
            else:
                messagebox.showinfo(
                    "Partial Success", 
                    f"Target depth was {desired_depth}, but the engine maxed out at a {actual_depth}-move puzzle.\n\nLoaded the {actual_depth}-move puzzle instead!"
                )

        except Exception as e:
            messagebox.showerror("Critical Error", f"Generator failed: {e}")