import random
import numpy as np
from typing import List, Tuple

class GeneticAlgorithm:
    def __init__(
        self,
        population_size: int,
        chromosome_length: int,
        mutation_rate: float = 0.01,
        crossover_rate: float = 0.7,
        generations: int = 50,
        elitism_rate: float = 0.1
    ) -> None:
        """
        Inicjalizuje parametry algorytmu genetycznego.
        
        Args:
            population_size (int): Liczba chromosomów w populacji.
            chromosome_length (int): Długość pojedynczego chromosomu.
            mutation_rate (float): Prawdopodobieństwo mutacji pojedynczego genu.
            crossover_rate (float): Prawdopodobieństwo krzyżowania między rodzicami.
            generations (int): Liczba generacji do ewolucji.
            elitism_rate (float): Procent najlepszych osobników zachowywanych bez zmian.
        """
        self.population_size: int = population_size
        self.chromosome_length: int = chromosome_length
        self.mutation_rate: float = mutation_rate
        self.crossover_rate: float = crossover_rate
        self.generations: int = generations
        self.elitism_rate: float = elitism_rate
        self.population: List[List[float]] = [self.random_chromosome() for _ in range(population_size)]

    def random_chromosome(self) -> List[float]:
        """
        Generuje losowy chromosom – listę liczb zmiennoprzecinkowych w zakresie [0, 1].
        """
        return [random.random() for _ in range(self.chromosome_length)]

    def fitness(self, chromosome: List[float]) -> float:
        """
        Oblicza funkcję fitness jako sumę wartości chromosomu.
        
        Args:
            chromosome (List[float]): Chromosom do oceny.
        
        Returns:
            float: Wartość funkcji fitness (im wyższa, tym lepsze rozwiązanie).
        """
        return sum(chromosome)
    
    def selection(self, fitness_values: List[float]) -> List[List[float]]:
        """
        Wykonuje selekcję turniejową i zwraca nową listę wybranych chromosomów.
        
        Args:
            fitness_values (List[float]): Lista wartości fitness dla populacji.
        
        Returns:
            List[List[float]]: Wybrana populacja.
        """
        selected: List[List[float]] = []
        tournament_size: int = 3
        for _ in range(self.population_size):
            competitors: List[List[float]] = random.sample(self.population, tournament_size)
            competitor_fitness: List[float] = [self.fitness(chrom) for chrom in competitors]
            winner: List[float] = competitors[np.argmax(competitor_fitness)]
            selected.append(winner)
        return selected

    def crossover(self, parent1: List[float], parent2: List[float]) -> Tuple[List[float], List[float]]:
        """
        Wykonuje krzyżowanie jednopunktowe między dwoma rodzicami.
        
        Args:
            parent1 (List[float]): Pierwszy rodzic.
            parent2 (List[float]): Drugi rodzic.
        
        Returns:
            Tuple[List[float], List[float]]: Dwa potomki.
        """
        if random.random() < self.crossover_rate:
            point: int = random.randint(1, self.chromosome_length - 1)
            child1: List[float] = parent1[:point] + parent2[point:]
            child2: List[float] = parent2[:point] + parent1[point:]
            return child1, child2
        return parent1.copy(), parent2.copy()

    def mutate(self, chromosome: List[float]) -> List[float]:
        """
        Wykonuje mutację chromosomu – każdy gen ma szansę na zastąpienie losową wartością.
        
        Args:
            chromosome (List[float]): Chromosom do mutacji.
        
        Returns:
            List[float]: Zmutowany chromosom.
        """
        for i in range(self.chromosome_length):
            if random.random() < self.mutation_rate:
                chromosome[i] = random.random()
        return chromosome

    def run(self) -> Tuple[List[float], float]:
        """
        Przeprowadza ewolucję populacji przez określoną liczbę generacji.
        
        Returns:
            Tuple[List[float], float]: Najlepszy znaleziony chromosom oraz jego wartość funkcji fitness.
        """
        best_solution: List[float] = []
        best_fitness: float = -float('inf')
        for gen in range(self.generations):
            fitness_values: List[float] = [self.fitness(chrom) for chrom in self.population]
            current_best: float = max(fitness_values)
            current_best_index: int = fitness_values.index(current_best)
            if current_best > best_fitness:
                best_fitness = current_best
                best_solution = self.population[current_best_index]
            print(f"Generacja {gen}: Najlepsza fitness = {current_best}")
            
            # Elitism: zachowaj pewien procent najlepszych
            num_elites: int = max(1, int(self.elitism_rate * self.population_size))
            elites_indices = sorted(range(len(fitness_values)), key=lambda i: fitness_values[i], reverse=True)[:num_elites]
            elites: List[List[float]] = [self.population[i] for i in elites_indices]
            
            selected: List[List[float]] = self.selection(fitness_values)
            next_generation: List[List[float]] = []
            for i in range(0, self.population_size - num_elites, 2):
                parent1: List[float] = selected[i]
                parent2: List[float] = selected[i+1] if i+1 < self.population_size else selected[0]
                child1, child2 = self.crossover(parent1, parent2)
                # Dynamic mutation rate: adaptacja w miarę postępu generacji
                adjusted_mutation_rate = self.mutation_rate * (1 - (gen / self.generations))
                child1 = self.mutate(child1)
                child2 = self.mutate(child2)
                next_generation.extend([child1, child2])
            self.population = elites + next_generation
            self.population = self.population[:self.population_size]
        return best_solution, best_fitness

if __name__ == "__main__":
    ga = GeneticAlgorithm(population_size=20, chromosome_length=10, generations=30, mutation_rate=0.05, crossover_rate=0.7, elitism_rate=0.1)
    best_solution, best_fit = ga.run()
    print("Najlepsze rozwiązanie:", best_solution)
    print("Najlepsza fitness:", best_fit)
