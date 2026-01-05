import time
import mlflow
from torch.utils.tensorboard import SummaryWriter
from src.algorithms.genetic_algo import GeneticAlgorithm

def run_experiment():
    # Konfiguracja MLflow
    mlflow.set_tracking_uri("http://localhost:5000")
    mlflow.set_experiment("Genetic_Algorithm_Experiment")
    
    # Parametry eksperymentu
    population_size = 20
    chromosome_length = 10
    mutation_rate = 0.01
    crossover_rate = 0.7
    generations = 30

    start_time = time.time()
    
    # Inicjalizacja TensorBoard SummaryWriter
    writer = SummaryWriter(log_dir="logs/genetic_experiment")
    
    with mlflow.start_run():
        # Logowanie parametrów eksperymentu do MLflow
        mlflow.log_param("population_size", population_size)
        mlflow.log_param("chromosome_length", chromosome_length)
        mlflow.log_param("mutation_rate", mutation_rate)
        mlflow.log_param("crossover_rate", crossover_rate)
        mlflow.log_param("generations", generations)
        
        # Inicjalizacja algorytmu genetycznego
        ga = GeneticAlgorithm(
            population_size=population_size,
            chromosome_length=chromosome_length,
            mutation_rate=mutation_rate,
            crossover_rate=crossover_rate,
            generations=generations
        )
        
        best_solution = None
        best_fit = -float('inf')
        
        # Ewolucja populacji przez kolejne generacje
        for gen in range(generations):
            # Ocena populacji
            fitness_values = [ga.fitness(chrom) for chrom in ga.population]
            current_best = max(fitness_values)
            current_best_index = fitness_values.index(current_best)
            if current_best > best_fit:
                best_fit = current_best
                best_solution = ga.population[current_best_index]
            
            # Logowanie najlepszej wartości fitness dla bieżącej generacji do TensorBoard
            writer.add_scalar("Generation_Best_Fitness", current_best, gen)
            print(f"Generation {gen}: Best Fitness = {current_best}")
            
            # Selekcja, krzyżowanie i mutacja
            selected = ga.selection()
            next_generation = []
            for i in range(0, ga.population_size, 2):
                parent1 = selected[i]
                parent2 = selected[i+1] if i+1 < ga.population_size else selected[0]
                child1, child2 = ga.crossover(parent1, parent2)
                child1 = ga.mutate(child1)
                child2 = ga.mutate(child2)
                next_generation.extend([child1, child2])
            ga.population = next_generation[:ga.population_size]
        
        elapsed_time = time.time() - start_time
        
        # Logowanie metryk końcowych do MLflow
        mlflow.log_metric("best_fitness", best_fit)
        mlflow.log_metric("elapsed_time", elapsed_time)
        
        # Logowanie metryk końcowych do TensorBoard
        writer.add_scalar("Final_Best_Fitness", best_fit, generations)
        writer.add_scalar("Elapsed_Time", elapsed_time, generations)
        
        # Zapis najlepszego rozwiązania jako artefaktu
        solution_file = "best_solution.txt"
        with open(solution_file, "w") as f:
            f.write(str(best_solution))
        mlflow.log_artifact(solution_file)
        
        writer.close()
        
        print("Eksperyment zakończony. Najlepsza fitness:", best_fit)
        print("Czas trwania eksperymentu:", elapsed_time, "sekund")

if __name__ == "__main__":
    run_experiment()
