import tkinter as tk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg  # pyright: ignore[reportMissingModuleSource]
from matplotlib.figure import Figure  # pyright: ignore[reportMissingModuleSource]


class GAGraphsWindow(tk.Toplevel):
    def __init__(self, master, result_greedy, result_crossover, result_mutation, result_both):
        super().__init__(master)

        self.title("GA Graph Summary")
        self.geometry("1000x700")

        self.result_greedy = result_greedy
        self.result_crossover = result_crossover
        self.result_mutation = result_mutation
        self.result_both = result_both

        top_bar = tk.Frame(self)
        top_bar.pack(pady=8)

        tk.Button(
            top_bar,
            text="1. Fitness Over Generations",
            command=self.show_fitness_graph
        ).pack(side=tk.LEFT, padx=4)

        tk.Button(
            top_bar,
            text="2. Final Population",
            command=self.show_final_population_graph
        ).pack(side=tk.LEFT, padx=4)

        tk.Button(
            top_bar,
            text="3. Diversity Over Generations",
            command=self.show_diversity_graph
        ).pack(side=tk.LEFT, padx=4)

        tk.Button(
            top_bar,
            text="4. Crossover Effectiveness",
            command=self.show_crossover_effectiveness_graph
        ).pack(side=tk.LEFT, padx=4)

        tk.Button(
            top_bar,
            text="5. Generation Statistics",
            command=self.show_generation_statistics_graph
        ).pack(side=tk.LEFT, padx=4)

        self.figure = Figure(figsize=(10, 6), dpi=100)
        self.canvas = FigureCanvasTkAgg(self.figure, master=self)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        self.show_fitness_graph()

    def _clear_figure(self):
        self.figure.clear()

    def _available_results(self):
        results = []

        if self.result_crossover is not None:
            results.append(("Crossover only", self.result_crossover))

        if self.result_mutation is not None:
            results.append(("Mutation only", self.result_mutation))

        if self.result_both is not None:
            results.append(("Both", self.result_both))

        return results

    def _plot_metric(self, ax, metric_name: str, title: str, xlabel: str, ylabel: str):
        plotted_any = False

        for label, result in self._available_results():
            stats = result.generation_stats
            if not stats:
                continue

            x = [s.generation for s in stats]
            y = [getattr(s, metric_name) for s in stats]
            ax.plot(x, y, label=label)
            plotted_any = True

        ax.set_title(title)
        ax.set_xlabel(xlabel)
        ax.set_ylabel(ylabel)
        ax.grid(True)

        if plotted_any:
            ax.legend()
        else:
            ax.text(0.5, 0.5, "No GA data to display", ha="center", va="center", transform=ax.transAxes)

    def show_fitness_graph(self):
        self._clear_figure()

        ax1 = self.figure.add_subplot(311)
        ax2 = self.figure.add_subplot(312)
        ax3 = self.figure.add_subplot(313)

        self._plot_metric(
            ax1,
            "best_fitness",
            "Best Fitness Over Generations",
            "Generation",
            "Best Fitness",
        )

        self._plot_metric(
            ax2,
            "average_fitness",
            "Average Fitness Over Generations",
            "Generation",
            "Average Fitness",
        )

        self._plot_metric(
        ax3,
        "selection_pressure",
        "Selection Pressure Over Generations",
        "Generation",
        "Selection Pressure",
    )


        self.figure.tight_layout()
        self.canvas.draw()

    def show_final_population_graph(self):
        self._clear_figure()
        ax = self.figure.add_subplot(111)

        plotted_any = False

        for label, result in self._available_results():
            stats = result.generation_stats
            if not stats:
                continue

            final_values = sorted(stats[-1].fitness_values, reverse=True)
            ax.plot(range(len(final_values)), final_values, label=label)
            plotted_any = True

        ax.set_title("Final Population Fitness")
        ax.set_xlabel("Chromosome Rank")
        ax.set_ylabel("Fitness")
        ax.grid(True)

        if plotted_any:
            ax.legend()
        else:
            ax.text(0.5, 0.5, "No GA data to display", ha="center", va="center", transform=ax.transAxes)

        self.figure.tight_layout()
        self.canvas.draw()

    def show_diversity_graph(self):
        self._clear_figure()
        ax = self.figure.add_subplot(111)

        plotted_any = False

        for label, result in self._available_results():
            stats = result.generation_stats
            if not stats:
                continue

            x = [s.generation for s in stats]
            ax.plot(x, [s.diversity for s in stats], label=f"{label} - Diversity")
            ax.plot(x, [s.jaccard_diversity for s in stats], linestyle="--", label=f"{label} - Jaccard")
            plotted_any = True

        ax.set_title("Diversity and Jaccard Diversity Over Generations")
        ax.set_xlabel("Generation")
        ax.set_ylabel("Diversity")
        ax.grid(True)

        if plotted_any:
            ax.legend()
        else:
            ax.text(0.5, 0.5, "No GA data to display", ha="center", va="center", transform=ax.transAxes)

        self.figure.tight_layout()
        self.canvas.draw()

    def show_crossover_effectiveness_graph(self):
        self._clear_figure()

        results = self._available_results()
        count = len(results)

        if count == 0:
            ax = self.figure.add_subplot(111)
            ax.text(0.5, 0.5, "No GA data to display", ha="center", va="center", transform=ax.transAxes)
            self.figure.tight_layout()
            self.canvas.draw()
            return

        for idx, (label, result) in enumerate(results, start=1):
            ax = self.figure.add_subplot(count, 1, idx)

            stats = result.generation_stats
            x = [s.generation for s in stats]
            y = [s.crossover_effectiveness for s in stats]

            ax.bar(x, y, label=f"{label} Fitness Change")
            ax.set_title(f"{label} Effectiveness Over Generations")
            ax.set_xlabel("Generation")
            ax.set_ylabel("Average Fitness Change")
            ax.legend()
            ax.grid(True)

        self.figure.tight_layout()
        self.canvas.draw()

    def show_generation_statistics_graph(self):
        self._clear_figure()

        ax = self.figure.add_subplot(111)
        plotted_any = False

        for label, result in self._available_results():
            stats = result.generation_stats
            if not stats:
                continue

            x = [s.generation for s in stats]
            y = [s.cumulative_time for s in stats]

            ax.plot(x, y, marker="o", label=f"GA {label}")
            plotted_any = True

        ax.set_title("Generation vs Cumulative Time")
        ax.set_xlabel("Generation")
        ax.set_ylabel("Cumulative Time (s)")
        ax.grid(True)

        if plotted_any:
            ax.legend()
        else:
            ax.text(0.5, 0.5, "No GA data to display", ha="center", va="center", transform=ax.transAxes)

        self.figure.tight_layout()
        self.canvas.draw()