import random
import pytest
from src.algorithms.genetic_algo import GeneticAlgorithm

def test_random_chromosome():
    ga = GeneticAlgorithm(population_size=10, chromosome_length=5, generations=1)
    chrom = ga.random_chromosome()
    assert len(chrom) == 5, "Chromosome length mismatch."
    for gene in chrom:
        assert 0 <= gene <= 1, "Gene value out of expected range [0, 1]."

def test_fitness():
    ga = GeneticAlgorithm(population_size=10, chromosome_length=5, generations=1)
    chrom = [0.1, 0.2, 0.3, 0.4, 0.5]
    expected = sum(chrom)
    result = ga.fitness(chrom)
    assert result == expected, f"Expected fitness {expected} but got {result}"

def test_crossover_no_crossover(monkeypatch):
    # Ustaw crossover_rate na 0, aby wymusić brak krzyżowania.
    ga = GeneticAlgorithm(population_size=10, chromosome_length=5, generations=1, crossover_rate=0.0)
    parent1 = [0.1] * 5
    parent2 = [0.9] * 5
    monkeypatch.setattr("random.random", lambda: 0.9)
    child1, child2 = ga.crossover(parent1, parent2)
    assert child1 == parent1 and child2 == parent2, "Crossover occurred despite crossover_rate=0"

def test_mutate(monkeypatch):
    ga = GeneticAlgorithm(population_size=10, chromosome_length=5, generations=1, mutation_rate=1.0)
    chromosome = [0.5] * 5
    monkeypatch.setattr("random.random", lambda: 0.0)
    mutated = ga.mutate(chromosome.copy())
    for gene in mutated:
        assert gene != 0.5, "Gene did not mutate as expected."

def test_run_generations():
    ga = GeneticAlgorithm(population_size=10, chromosome_length=5, generations=5, mutation_rate=0.1, crossover_rate=0.7)
    best_solution, best_fit = ga.run()
    assert isinstance(best_fit, (int, float)), "Best fitness is not a numeric value."
    assert isinstance(best_solution, list) and len(best_solution) == 5, "Best solution is not a list of expected length."
