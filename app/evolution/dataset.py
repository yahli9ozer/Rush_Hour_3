from app.parser.puzzle_repository import PuzzleRepository
from app.parser.puzzle_parser import PuzzleParser

def get_datasets(train_size=10, filepath="data/puzzles.txt"):
    all_boards = [PuzzleParser.parse(s) for s in PuzzleRepository.load_all(filepath)]
    
    # Pick boards evenly distributed across the entire range of 40
    import numpy as np
    
    # If we want 10 boards, we can pick them with equal spacing
    indices = np.linspace(0, len(all_boards) - 1, train_size, dtype=int)
    
    train_set = [all_boards[i] for i in indices]
    
    # Everything else goes to test
    train_indices = set(indices)
    test_set = [all_boards[i] for i in range(len(all_boards)) if i not in train_indices]
    
    return train_set, test_set