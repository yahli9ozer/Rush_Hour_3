# app/evolution/trees.py

class TreeNode:
    """
    Represents a single node in the mathematical expression tree.
    A node can be either a Function (e.g., add, sub) or a Terminal (e.g., distance_to_exit).
    """
    def __init__(self, value, is_function=False):
        self.value = value
        self.is_function = is_function
        self.children = []

    def evaluate(self, board):
        """
        Recursively evaluates the tree from the bottom up to calculate 
        the final heuristic value for a given board state.
        """
        if not self.is_function:
            # Leaf node (Terminal): execute the feature extractor (e.g., distance_to_exit(board))
            return self.value(board)
        
        if(len(self.children) < 2):
            return 0.0  # Safety check: If a function node doesn't have enough children, return 0.0
        
        # Internal node (Function): evaluate children first
        # We assume all functions (add, sub, mul, div) are binary operations
        left_val = self.children[0].evaluate(board)
        right_val = self.children[1].evaluate(board)
        
        # Apply the mathematical operator on the results
        return self.value(left_val, right_val)

    def get_size(self):
        """
        Calculates the total number of nodes in this tree.
        Used to calculate the complexity penalty in the fitness function.
        """
        size = 1
        for child in self.children:
            size += child.get_size()
        return size
    
    def __str__(self):
        """Returns a readable string representation of the GEP tree."""
        
        # 1. Attempt to extract the name using the standard __name__ attribute
        if hasattr(self.value, '__name__'):
            val_name = self.value.__name__
        else:
            val_name = str(self.value)
            
        # 2. Aggressive fallback: Extract function name from <function add at 0x...>
        if "<function" in val_name:
            val_name = val_name.split(" ")[1]
            
        # 3. Build the tree representation
        # If it's a leaf node (no children)
        if not self.children:
            return val_name
            
        # If it's a function node, recursively format its children
        children_strs = ", ".join(str(child) for child in self.children)
        return f"{val_name}({children_strs})"


def build_tree_from_gep(genome, functions, terminals):
    """
    Translates a linear GEP genome (list) into an executable expression tree.
    GEP relies on Breadth-First Search (BFS) mapping to construct the tree safely.
    """
    if not genome:
        return None

    # 1. The first gene in the sequence is always the root of the tree
    root_value = genome[0]
    is_root_func = root_value in functions
    root = TreeNode(root_value, is_function=is_root_func)
    
    # 2. Use a queue to build the tree level-by-level (BFS)
    queue = [root]
    gene_index = 1
    
    while queue and gene_index < len(genome):
        current_node = queue.pop(0)
        
        # Only functions need children (terminals are leaves)
        if current_node.is_function:
            
            # Add exactly two children for binary operators
            for _ in range(2):
                if gene_index < len(genome):
                    child_value = genome[gene_index]
                    is_child_func = child_value in functions
                    
                    child_node = TreeNode(child_value, is_function=is_child_func)
                    current_node.children.append(child_node)
                    
                    queue.append(child_node)
                    gene_index += 1
                    
    return root