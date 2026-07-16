from __future__ import annotations

from GA.generator import Chromosome, SetCoverInstance


def compute_covered_mask_from_genes(
    genes: list[int],
    set_masks: list[int],
) -> int:
    covered_mask = 0

    for gene, set_mask in zip(genes, set_masks):
        if gene == 1:
            covered_mask |= set_mask

    return covered_mask


def improve_chromosome(
    chromosome: Chromosome,
    instance: SetCoverInstance,
) -> None:
    covered_mask = compute_covered_mask_from_genes(chromosome.genes, instance.set_masks)

    if covered_mask != instance.universe_mask:
        repair_chromosome(chromosome, instance)

    prune_chromosome(chromosome, instance)

def build_element_frequencies(instance: SetCoverInstance) -> list[int]:
    """
    frequency[e] = how many sets can cover element e
    Assumes elements are indexed 0..m-1 in sets_to_elements.
    """
    freq = [0] * instance.m

    for elems in instance.sets_to_elements:
        for e in elems:
            freq[e] += 1

    return freq


def repair_chromosome(
    chromosome: Chromosome,
    instance: SetCoverInstance,
) -> None:
    covered_mask = compute_covered_mask_from_genes(chromosome.genes, instance.set_masks)
    freq = instance.element_frequencies

    while covered_mask != instance.universe_mask:
        missing_mask = instance.universe_mask & ~covered_mask

        best_set_idx = -1
        best_score = -1.0

        for set_idx in range(instance.n):
            if chromosome.genes[set_idx] == 1:
                continue

            new_coverage_mask = instance.set_masks[set_idx] & missing_mask
            if new_coverage_mask == 0:
                continue

            rarity_weighted_gain = 0.0
            for e in instance.sets_to_elements[set_idx]:
                if new_coverage_mask & (1 << e):
                    rarity_weighted_gain += 1.0 / max(1, freq[e])

            cost = instance.costs[set_idx]
            score = rarity_weighted_gain / cost

            if score > best_score:
                best_score = score
                best_set_idx = set_idx

        if best_set_idx == -1:
            break

        chromosome.genes[best_set_idx] = 1
        covered_mask |= instance.set_masks[best_set_idx]

def build_element_frequencies(m: int, sets_to_elements: list[list[int]]) -> list[int]:
        freq = [0] * m
        for elems in sets_to_elements:
            for e in elems:
                freq[e] += 1
            return freq      

def prune_chromosome(
    chromosome: Chromosome,
    instance: SetCoverInstance,
) -> None:
    """
    Remove redundant selected sets while keeping full coverage.

    Priority:
    1. sets with smaller unique contribution first
    2. among them, more expensive sets first

    unique contribution of a set =
    number of elements that are covered only by that selected set
    """
    selected_sets = [i for i, gene in enumerate(chromosome.genes) if gene == 1]

    if not selected_sets:
        return

    # coverage_count[e] = how many selected sets currently cover element e
    coverage_count = [0] * instance.m

    for set_idx in selected_sets:
        for elem in instance.sets_to_elements[set_idx]:
            coverage_count[elem] += 1

    def unique_count(set_idx: int) -> int:
        count = 0
        for elem in instance.sets_to_elements[set_idx]:
            if coverage_count[elem] == 1:
                count += 1
        return count

    # Repeatedly remove the "worst" removable set
    while True:
        current_selected = [i for i, gene in enumerate(chromosome.genes) if gene == 1]

        removable_candidates: list[tuple[int, float, int]] = []

        for set_idx in current_selected:
            ucount = unique_count(set_idx)

            # removable only if it contributes nothing unique
            if ucount == 0:
                removable_candidates.append((ucount, -instance.costs[set_idx], set_idx))

        if not removable_candidates:
            break

        # smaller unique_count first, then higher cost first
        removable_candidates.sort()
        _, _, remove_idx = removable_candidates[0]

        chromosome.genes[remove_idx] = 0

        for elem in instance.sets_to_elements[remove_idx]:
            coverage_count[elem] -= 1
    

