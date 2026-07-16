import random
import sys
import os
print("Python Path:", sys.path)
print("Current directory:", os.getcwd())

from app.evolution.fitness import calculate_fitness
from app.evolution.primitives import FUNCTIONS, TERMINALS
from app.evolution.trees import build_tree_from_gep

class EvolutionEngine:
    def __init__(self, test_boards, pop_size=50, genome_length=15, 
                 mutation_rate=0.3, generations=20):
        self.test_boards = test_boards
        self.pop_size = pop_size
        self.genome_length = genome_length
        self.mutation_rate = mutation_rate
        self.generations = generations
        
        # Combine all possible genes for easy random selection
        self.all_genes = FUNCTIONS + TERMINALS

    def _generate_random_genome(self) -> list:
        genome = []
        # Ensure we have enough length to support binary functions
        for _ in range(self.genome_length):
            # 70% chance for function, 30% for terminal to ensure deep trees
            if random.random() < 0.7:
                genome.append(random.choice(FUNCTIONS))
            else:
                genome.append(random.choice(TERMINALS))
        return genome

    def _tournament_selection(self, population, fitness_scores, k=3):
        """
        Selects a parent by picking 'k' random individuals and returning the one
        with the lowest (best) fitness score.
        """
        selected_indices = random.sample(range(len(population)), k)
        best_index = selected_indices[0]
        best_score = fitness_scores[best_index]
        
        for idx in selected_indices[1:]:
            if fitness_scores[idx] < best_score:
                best_score = fitness_scores[idx]
                best_index = idx
                
        return population[best_index]

    def _crossover(self, parent1, parent2):
        """Single-point crossover: splits parents at a random point and swaps tails."""
        if len(parent1) < 2:
            return parent1[:], parent2[:]
            
        split_point = random.randint(1, len(parent1) - 1)
        child1 = parent1[:split_point] + parent2[split_point:]
        child2 = parent2[:split_point] + parent1[split_point:]
        
        return child1, child2

    def _mutate(self, genome):
        """Randomly replaces genes with a small probability."""
        mutated_genome = genome[:]
        for i in range(len(mutated_genome)):
            if random.random() < self.mutation_rate:
                # If mutating the root, keep it as a function
                if i == 0:
                    mutated_genome[i] = random.choice(FUNCTIONS)
                else:
                    mutated_genome[i] = random.choice(self.all_genes)
        return mutated_genome

    def run(self):
        """Main evolutionary loop with Fitness Caching for optimization."""
        print(f"Starting evolution for {self.generations} generations...")
        
        # 1. Initialize Population
        population = [self._generate_random_genome() for _ in range(self.pop_size)]
        
        best_genome_overall = None
        best_fitness_overall = float('inf')
        
        # Dictionary to cache fitness scores. 
        # Keys will be string representations of genomes to guarantee O(1) retrieval time.
        fitness_cache = {}

        for gen in range(self.generations):
            fitness_scores = []
            for genome in population:
                # Convert genome to a tuple of function names to use as a valid dictionary key
                genome_key = tuple(g.__name__ if hasattr(g, '__name__') else str(g) for g in genome)
                
                # Retrieve from cache if evaluated previously (Massive time saver)
                if genome_key in fitness_cache:
                    score = fitness_cache[genome_key]
                else:
                    # Build tree and calculate fitness if not in cache
                    tree = build_tree_from_gep(genome, FUNCTIONS, TERMINALS)
                    if tree is None:
                        score = 100000.0  # Heavy penalty for invalid trees
                    else:
                        score = calculate_fitness(tree, self.test_boards)
                    
                    # Store the result in cache for future generations
                    fitness_cache[genome_key] = score
                    
                fitness_scores.append(score)

            # Find the best in current generation
            current_best_score = min(fitness_scores)
            current_best_index = fitness_scores.index(current_best_score)
            current_best_genome = population[current_best_index]

            if current_best_score < best_fitness_overall:
                best_fitness_overall = current_best_score
                best_genome_overall = current_best_genome

            # Print generation status
            print(f"Generation {gen+1}/{self.generations} | Best Fitness: {current_best_score}")
            
            # Print readable genome
            genome_str = " -> ".join([g.__name__ if hasattr(g, '__name__') else str(g) for g in current_best_genome])
            print(f"   Genome: {genome_str}")
            
            # Print readable tree
            current_best_tree = build_tree_from_gep(current_best_genome, FUNCTIONS, TERMINALS)
            print("   Current Best Tree:")
            print(f"   {current_best_tree}")
            print("   " + "-"*40)

            # 3. Create Next Generation
            new_population = [current_best_genome] # Elitism
            
            # Immigrants: Inject new random genomes to maintain genetic diversity
            num_immigrants = int(self.pop_size * 0.1)
            for _ in range(num_immigrants):
                new_population.append(self._generate_random_genome())
            
            # Fill the rest of the new population using Tournament Selection
            while len(new_population) < self.pop_size:
                parent1 = self._tournament_selection(population, fitness_scores)
                parent2 = self._tournament_selection(population, fitness_scores)
                
                child1, child2 = self._crossover(parent1, parent2)
                
                child1 = self._mutate(child1)
                child2 = self._mutate(child2)
                
                new_population.append(child1)
                if len(new_population) < self.pop_size:
                    new_population.append(child2)
                    
            population = new_population

        print(f"\nEvolution complete! Best overall fitness: {best_fitness_overall}")
        return best_genome_overall, build_tree_from_gep(best_genome_overall, FUNCTIONS, TERMINALS)