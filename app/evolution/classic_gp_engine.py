import random
import copy
import sys
import os
from app.evolution.fitness import calculate_fitness
from app.evolution.primitives import FUNCTIONS, TERMINALS

# ==========================================
# 1. Tree Structure for Classic GP
# ==========================================
class GPNode:
    def __init__(self, value, left=None, right=None):
        self.value = value
        self.left = left
        self.right = right

    def evaluate(self, board):
        """Recursively evaluates the tree."""
        if self.value in TERMINALS:
            return self.value(board)
        # It's a function (binary operator)
        left_val = self.left.evaluate(board) if self.left else 0
        right_val = self.right.evaluate(board) if self.right else 0
        return self.value(left_val, right_val)

    def size(self):
        """Returns the total number of nodes in this tree (for Bloat calculation)."""
        count = 1
        if self.left: count += self.left.size()
        if self.right: count += self.right.size()
        return count

    def get_size(self):
        """Alias for calculate_fitness compatibility."""
        return self.size()
    
    def __str__(self):
        """Returns a readable string representation of the tree."""
        
        # 1. Attempt to extract the name using the standard __name__ attribute
        if hasattr(self.value, '__name__'):
            val_name = self.value.__name__
        else:
            val_name = str(self.value)
            
        # 2. Aggressive fallback: If it still looks like <function add at 0x...>
        # we split the string and extract just the function name (the second word)
        if "<function" in val_name:
            val_name = val_name.split(" ")[1]
            
        # 3. Build the tree representation
        # If it's a leaf node (no children - like a variable or constant)
        if self.left is None and self.right is None:
            return val_name
            
        # If it's a function (internal node with children)
        left_str = str(self.left) if self.left else ""
        right_str = str(self.right) if self.right else ""
        
        return f"{val_name}({left_str}, {right_str})"
    
    def get_all_nodes(self):
        """Returns a list of all nodes in the tree (used for crossover/mutation)."""
        nodes = [self]
        if self.left: nodes.extend(self.left.get_all_nodes())
        if self.right: nodes.extend(self.right.get_all_nodes())
        return nodes

# ==========================================
# 2. GP Genetic Operators
# ==========================================
def generate_random_tree(max_depth, current_depth=0):
    """Generates a random valid expression tree."""
    # If we reached max depth, force a terminal
    if current_depth >= max_depth or random.random() < 0.3:
        return GPNode(random.choice(TERMINALS))
    
    # Otherwise, pick a function and grow children
    func = random.choice(FUNCTIONS)
    left_child = generate_random_tree(max_depth, current_depth + 1)
    right_child = generate_random_tree(max_depth, current_depth + 1)
    return GPNode(func, left_child, right_child)

def gp_crossover(parent1, parent2):
    """Classic Subtree Crossover: Swaps random subtrees between two parents."""
    child1 = copy.deepcopy(parent1)
    child2 = copy.deepcopy(parent2)
    
    nodes1 = child1.get_all_nodes()
    nodes2 = child2.get_all_nodes()
    
    if not nodes1 or not nodes2:
        return child1, child2

    # Pick a random node in each tree
    crossover_point1 = random.choice(nodes1)
    crossover_point2 = random.choice(nodes2)
    
    # Swap their values and children
    crossover_point1.value, crossover_point2.value = crossover_point2.value, crossover_point1.value
    crossover_point1.left, crossover_point2.left = crossover_point2.left, crossover_point1.left
    crossover_point1.right, crossover_point2.right = crossover_point2.right, crossover_point1.right
    
    return child1, child2

def gp_mutate(tree, max_depth=3):
    """Subtree Mutation: Replaces a random node with a newly generated subtree."""
    mutated_tree = copy.deepcopy(tree)
    nodes = mutated_tree.get_all_nodes()
    
    if nodes:
        mutation_point = random.choice(nodes)
        new_subtree = generate_random_tree(max_depth=max_depth)
        
        mutation_point.value = new_subtree.value
        mutation_point.left = new_subtree.left
        mutation_point.right = new_subtree.right
        
    return mutated_tree

# ==========================================
# 3. Classic GP Engine
# ==========================================
class ClassicGPEngine:
    def __init__(self, test_boards, pop_size=50, max_initial_depth=4, 
                 mutation_rate=0.3, generations=15):
        self.test_boards = test_boards
        self.pop_size = pop_size
        self.max_initial_depth = max_initial_depth
        self.mutation_rate = mutation_rate
        self.generations = generations

    def run(self):
        print(f"Starting CLASSIC GP Evolution for {self.generations} generations...")
        
        # 1. Initialize Population
        population = [generate_random_tree(self.max_initial_depth) for _ in range(self.pop_size)]
        
        best_tree_overall = None
        best_fitness_overall = float('inf')

        for gen in range(self.generations):
            fitness_scores = []
            
            # 2. Evaluate Fitness
            for tree in population:
                # Penalize trees that got too big (Bloat control)
                if tree.size() > 50:
                    score = 100000.0
                else:
                    score = calculate_fitness(tree, self.test_boards)
                fitness_scores.append(score)

            # Find the best in current generation
            current_best_score = min(fitness_scores)
            current_best_index = fitness_scores.index(current_best_score)
            current_best_tree = population[current_best_index]

            if current_best_score < best_fitness_overall:
                best_fitness_overall = current_best_score
                best_tree_overall = copy.deepcopy(current_best_tree)

            print(f"Generation {gen+1}/{self.generations} | Best Fitness: {current_best_score} | Best Tree Size: {current_best_tree.size()}")
            print("   Current Best Tree:")
            print(f"   {current_best_tree}")
            print("   " + "-"*40)

            # 3. Create Next Generation
            new_population = [copy.deepcopy(current_best_tree)] # Elitism
            
            # Tournament Selection
            while len(new_population) < self.pop_size:
                # Select parents
                p1_idx = min(random.sample(range(self.pop_size), 3), key=lambda i: fitness_scores[i])
                p2_idx = min(random.sample(range(self.pop_size), 3), key=lambda i: fitness_scores[i])
                parent1 = population[p1_idx]
                parent2 = population[p2_idx]
                
                # Crossover
                child1, child2 = gp_crossover(parent1, parent2)
                
                # Mutate
                if random.random() < self.mutation_rate:
                    child1 = gp_mutate(child1)
                if random.random() < self.mutation_rate:
                    child2 = gp_mutate(child2)
                    
                new_population.append(child1)
                if len(new_population) < self.pop_size:
                    new_population.append(child2)
                    
            population = new_population

        print(f"\nClassic GP Evolution complete! Best overall fitness: {best_fitness_overall}")
        return None, best_tree_overall # Return None for genome (as GP doesn't use linear genomes)