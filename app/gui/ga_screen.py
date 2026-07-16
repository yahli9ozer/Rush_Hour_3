import tkinter as tk
from pathlib import Path
from tkinter import messagebox
import threading
import random

from GA.config import build_config
from GA.engine import run_ga
from GA.generator import SetCoverInstance
from GA.improver import build_element_frequencies
from GA.parser import parse_instance_file
from app.gui.ga_graphs_window import GAGraphsWindow
from GA.greedy import run_greedy
from GA.initializer import create_initial_population, clone_population

DEFAULT_POPULATION_SIZE = 300
DEFAULT_MAX_GENERATIONS = 100
DEFAULT_TOURNAMENT_SIZE = 4
DEFAULT_CROSSOVER_RATE = 0.6
DEFAULT_MUTATION_RATE = 0.05



class GAScreen(tk.Frame):
    def __init__(self, master, on_back):
        super().__init__(master)

        self.on_back = on_back
        self.selected_file = tk.StringVar()
        self.last_result_greedy = None
        self.last_result_crossover = None
        self.last_result_mutation = None
        self.last_result_both = None
        self.population_size_var = tk.StringVar(value=str(DEFAULT_POPULATION_SIZE))
        self.max_generations_var = tk.StringVar(value=str(DEFAULT_MAX_GENERATIONS))
        self.tournament_size_var = tk.StringVar(value=str(DEFAULT_TOURNAMENT_SIZE))
        self.crossover_rate_var = tk.StringVar(value=str(DEFAULT_CROSSOVER_RATE))
        self.mutation_rate_var = tk.StringVar(value=str(DEFAULT_MUTATION_RATE))
        self.seperate_run_var = tk.BooleanVar(value=False)
        self.seed_7_var = tk.BooleanVar(value=True)
        self.seed_2026_var = tk.BooleanVar(value=False)
        self.seed_999_var = tk.BooleanVar(value=False)
        self.seed_123_var = tk.BooleanVar(value=False)
        self.seed_42_var = tk.BooleanVar(value=False)


        title = tk.Label(self, text="GA Generator", font=("Arial", 18, "bold"))
        title.pack(pady=(12, 8))
        params_frame = tk.LabelFrame(self, text="GA Parameters", padx=10, pady=10)
        params_frame.pack(fill="x", padx=10, pady=10)

        tk.Label(params_frame, text="Population Size:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        tk.Entry(params_frame, textvariable=self.population_size_var, width=12).grid(row=0, column=1, padx=5, pady=5)

        tk.Label(params_frame, text="Max Generations:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        tk.Entry(params_frame, textvariable=self.max_generations_var, width=12).grid(row=1, column=1, padx=5, pady=5)

        tk.Label(params_frame, text="Tournament Size:").grid(row=2, column=0, sticky="w", padx=5, pady=5)
        tk.Entry(params_frame, textvariable=self.tournament_size_var, width=12).grid(row=2, column=1, padx=5, pady=5)

        tk.Label(params_frame, text="Crossover Rate:").grid(row=3, column=0, sticky="w", padx=5, pady=5)
        tk.Entry(params_frame, textvariable=self.crossover_rate_var, width=12).grid(row=3, column=1, padx=5, pady=5)

        tk.Label(params_frame, text="Mutation Rate:").grid(row=4, column=0, sticky="w", padx=5, pady=5)
        tk.Entry(params_frame, textvariable=self.mutation_rate_var, width=12).grid(row=4, column=1, padx=5, pady=5)

        top_bar = tk.Frame(self)
        top_bar.pack(pady=(0, 10))

        tk.Button(
            top_bar,
            text="Back",
            width=12,
            command=self.on_back
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            top_bar,
            text="Run Selected SCP",
            width=18,
            command=self.run_selected_instance
        ).pack(side=tk.LEFT, padx=5)
        tk.Checkbutton(
                params_frame,
                text="Mutation / Crossover separation",
                variable=self.seperate_run_var,
                onvalue=True,
                offvalue=False,
            ).grid(row=5, column=0, columnspan=2, sticky="w", padx=5, pady=5)
        tk.Checkbutton(
                params_frame,
                text="seed 7",
                variable=self.seed_7_var,
                onvalue=True,
                offvalue=False,
            ).grid(row=5, column=2, columnspan=2, sticky="w", padx=5, pady=5)
        tk.Checkbutton(
                params_frame,
                text="seed 2026",
                variable=self.seed_2026_var,
                onvalue=True,
                offvalue=False,
            ).grid(row=5, column=4, columnspan=2, sticky="w", padx=5, pady=5)
        tk.Checkbutton(
                params_frame,
                text="seed 999",
                variable=self.seed_999_var,
                onvalue=True,
                offvalue=False,
            ).grid(row=5, column=6, columnspan=2, sticky="w", padx=5, pady=5)
        tk.Checkbutton(
                params_frame,
                text="seed 123",
                variable=self.seed_123_var,
                onvalue=True,
                offvalue=False,
            ).grid(row=5, column=8, columnspan=2, sticky="w", padx=5, pady=5)
        tk.Checkbutton(
                params_frame,
                text="seed 42",
                variable=self.seed_42_var,
                onvalue=True,
                offvalue=False,
            ).grid(row=5, column=10, columnspan=2, sticky="w", padx=5, pady=5)

        tk.Button(
            top_bar,
            text="Present Graph Summary",
            width=20,
            command=self.present_graph_summary
        ).pack(side=tk.LEFT, padx=5)

        list_frame = tk.Frame(self)
        list_frame.pack(padx=12, pady=8, fill="both", expand=False)

        tk.Label(
            list_frame,
            text="Available SCP files",
            font=("Arial", 12, "bold")
        ).pack(anchor="w")

        self.listbox = tk.Listbox(list_frame, width=40, height=14)
        self.listbox.pack(pady=(6, 8), fill="x")
        self.listbox.bind("<<ListboxSelect>>", self._on_select)

        self.output_text = tk.Text(self, width=100, height=24, state="disabled")
        self.output_text.pack(padx=12, pady=(0, 12))

        self._load_files()
        

        

    def _append_output(self, text: str) -> None:
        self.output_text.config(state="normal")
        self.output_text.insert(tk.END, text + "\n")
        self.output_text.see(tk.END)
        self.output_text.config(state="disabled")
        self.update_idletasks()

    def _clear_output(self) -> None:
        self.output_text.config(state="normal")
        self.output_text.delete("1.0", tk.END)
        self.output_text.config(state="disabled")

    def _files_dir(self) -> Path:
        return Path(__file__).resolve().parents[2] / "GA" / "files"

    def _load_files(self) -> None:
        files_dir = self._files_dir()
        self.listbox.delete(0, tk.END)

        if not files_dir.exists():
            self._append_output(f"Missing folder: {files_dir}")
            return

        txt_files = sorted([p.name for p in files_dir.glob("*.txt")])

        for file_name in txt_files:
            self.listbox.insert(tk.END, file_name)

        if txt_files:
            self.listbox.selection_set(0)
            self.selected_file.set(txt_files[0])

    def _on_select(self, _event=None) -> None:
        selection = self.listbox.curselection()
        if selection:
            self.selected_file.set(self.listbox.get(selection[0]))

    def _append_result_summary(self, label: str, result) -> None:
        selected_count = sum(result.best_chromosome.genes)
        selected_sets_1_based = [
            i + 1 for i, gene in enumerate(result.best_chromosome.genes) if gene == 1
        ]

        last_stats = result.generation_stats[-1]

        self._append_output("")
        self._append_output(f"{label} summary:")
        self._append_output(f"Generations run: {result.generations_run}")
        self._append_output(f"Best fitness: {result.best_chromosome.fitness}")
        self._append_output(f"Best cost: {result.best_chromosome.total_cost}")
        self._append_output(f"Missing elements: {result.best_chromosome.missing_count}")
        self._append_output(f"Selected sets count: {selected_count}")
        self._append_output(f"Selected covering sets (1-based): {selected_sets_1_based}")
        self._append_output(f"Average fitness in final generation: {last_stats.average_fitness}")
        self._append_output(f"Worst fitness in final generation: {last_stats.worst_fitness}")
        self._append_output(f"Diversity in final generation: {last_stats.diversity}")
        self._append_output(
            f"Crossover effectiveness in final generation: {last_stats.crossover_effectiveness}"
        )
        
        
    def run_selected_instance(self) -> None:
        file_name = self.selected_file.get().strip()
        population_size = self._get_int_param(self.population_size_var, DEFAULT_POPULATION_SIZE)
        max_generations = self._get_int_param(self.max_generations_var, DEFAULT_MAX_GENERATIONS)
        tournament_size = self._get_int_param(self.tournament_size_var, DEFAULT_TOURNAMENT_SIZE)          
        crossover_rate = self._get_float_param(self.crossover_rate_var, DEFAULT_CROSSOVER_RATE)               
        mutation_rate = self._get_float_param(self.mutation_rate_var, DEFAULT_MUTATION_RATE)
        seperate_run = self.seperate_run_var.get()
        seed_7 = self.seed_7_var.get()
        seed_2026 = self.seed_2026_var.get()
        seed_999 = self.seed_999_var.get()
        seed_123 = self.seed_123_var.get()
        seed_42 = self.seed_42_var.get()
        seeds: list[int]=[]
        if seed_7:seeds.append(7)
        if seed_2026:seeds.append(2026)
        if seed_999:seeds.append(999)
        if seed_123:seeds.append(123)
        if seed_42:seeds.append(42)
        greedy_result_box = {"result": None, "error": None}

        if not file_name:
            messagebox.showwarning("No file selected", "Please choose an SCP file.")
            return

        try:
            parsed = parse_instance_file(file_name)

            instance = SetCoverInstance(
                name=parsed["name"],
                m=parsed["m"],
                n=parsed["n"],
                costs=parsed["costs"],
                sets_to_elements=parsed["sets_to_elements"],
                set_masks=parsed["set_masks"],
                universe_mask=parsed["universe_mask"],
                element_frequencies=build_element_frequencies(
                    parsed["m"],
                    parsed["sets_to_elements"],
                ),
            )
            
            greedy_result_box = {"result": None, "error": None}

            def greedy_worker():
                try:
                    greedy_config = build_config(instance.n, instance.costs,population_size,max_generations,tournament_size,crossover_rate,mutation_rate)
                    greedy_result_box["result"] = run_greedy(
                        instance,
                        greedy_config,
                        use_squared_score=True
                    )
                except Exception as e:
                    greedy_result_box["error"] = e

            greedy_thread = threading.Thread(target=greedy_worker)
            greedy_thread.start()

            self._append_output("")
            self._append_output("=" * 70)
            self._append_output(f"Running {file_name}")
            self._append_output(f"Seeds: {seeds}")

            best_result_crossover = None
            best_result_mutation = None
            best_result_both = None

            for seed in seeds:
                self._append_output("")
                self._append_output("-" * 70)
                self._append_output(f"SEED {seed}")

                
                
                random.seed(seed)
                base_population = create_initial_population(
                    instance,
                    build_config(instance.n, instance.costs,population_size,max_generations,tournament_size,crossover_rate,mutation_rate)
               
                )
                config1 = build_config(instance.n, instance.costs,population_size,max_generations,tournament_size,crossover_rate,mutation_rate)
                config1.mode = "crossover_only"

                config2 = build_config(instance.n, instance.costs,population_size,max_generations,tournament_size,crossover_rate,mutation_rate)
                config2.mode = "mutation_only"
                
                config3 = build_config(instance.n, instance.costs,population_size,max_generations,tournament_size,crossover_rate,mutation_rate)
                config3.mode = "both"
                if(seperate_run):
                    self._append_output("")
                    self._append_output(">>> RUN 1: CROSSOVER ONLY")
                    random.seed(seed)
                    result_crossover = run_ga(
                        instance,
                        config1,
                        initial_population=clone_population(base_population)
                    )
                    self._append_result_summary(f"Crossover only (seed {seed})", result_crossover)

                    if (
                        best_result_crossover is None
                        or result_crossover.best_chromosome.fitness > best_result_crossover.best_chromosome.fitness
                    ):
                        best_result_crossover = result_crossover

                    self._append_output("")
                    self._append_output(">>> RUN 2: MUTATION ONLY")
                    random.seed(seed)
                    result_mutation = run_ga(
                        instance,
                        config2,
                        initial_population=clone_population(base_population)
                    )
                    self._append_result_summary(f"Mutation only (seed {seed})", result_mutation)

                    if (
                        best_result_mutation is None
                        or result_mutation.best_chromosome.fitness > best_result_mutation.best_chromosome.fitness
                    ):
                        best_result_mutation = result_mutation

                self._append_output("")
                self._append_output(">>> RUN 3: CROSSOVER + MUTATION")
                random.seed(seed)
                result_both = run_ga(
                    instance,
                    config3,
                    initial_population=clone_population(base_population)
                )
                self._append_result_summary(f"Both (seed {seed})", result_both)

                if (
                    best_result_both is None
                    or result_both.best_chromosome.fitness > best_result_both.best_chromosome.fitness
                ):
                    best_result_both = result_both

            self.last_result_crossover = best_result_crossover
            self.last_result_mutation = best_result_mutation
            self.last_result_both = best_result_both

            self._append_output("")
            self._append_output("=" * 70)
            self._append_output("BEST RESULTS ACROSS ALL SEEDS")
            if(seperate_run):

                self._append_output("")
                self._append_result_summary("Best crossover only", self.last_result_crossover)

                self._append_output("")
                self._append_result_summary("Best mutation only", self.last_result_mutation)

            self._append_output("")
            self._append_result_summary("Best both", self.last_result_both)

            greedy_thread.join()

            if greedy_result_box["error"] is not None:
                raise greedy_result_box["error"]

            greedy_result = greedy_result_box["result"]
            self.last_result_greedy = greedy_result

            self._append_output("")
            self._append_output(">>> GREEDY BASELINE")
            self._append_output(f"Greedy total runtime: {greedy_result.total_runtime}")
            self._append_output(f"Greedy best fitness: {greedy_result.best_chromosome.fitness}")
            self._append_output(f"Greedy best cost: {greedy_result.best_chromosome.total_cost}")
            self._append_output(f"Greedy missing elements: {greedy_result.best_chromosome.missing_count}")
            self._append_output(
                f"Greedy selected covering sets (1-based): "
                f"{[i + 1 for i, g in enumerate(greedy_result.best_chromosome.genes) if g == 1]}"
            )

        except Exception as e:
            messagebox.showerror("GA Error", str(e))
            self._append_output(f"GA Error: {e}")

    def present_graph_summary(self) -> None:
        seperate_run = self.seperate_run_var.get()

        if not seperate_run:
            if self.last_result_greedy is None or self.last_result_both is None:
                messagebox.showwarning(
                    "No results yet",
                    "Run an SCP instance first before presenting graph summary."
                )
                return

            GAGraphsWindow(
                self,
                self.last_result_greedy,
                None,
                None,
                self.last_result_both,
            )
            return

        if (
            self.last_result_greedy is None
            or self.last_result_both is None
            or self.last_result_crossover is None
            or self.last_result_mutation is None
        ):
            messagebox.showwarning(
                "No results yet",
                "Run an SCP instance first before presenting graph summary."
            )
            return

        GAGraphsWindow(
            self,
            self.last_result_greedy,
            self.last_result_crossover,
            self.last_result_mutation,
            self.last_result_both,
        )
    def _get_int_param(self, var: tk.StringVar, default: int) -> int:
            try:
                value = int(var.get().strip())
                return value if value > 0 else default
            except (ValueError, TypeError):
                return default


    def _get_float_param(self, var: tk.StringVar, default: float) -> float:
            try:
                value = float(var.get().strip())
                return value if value >= 0 else default
            except (ValueError, TypeError):
                return default
