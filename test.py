import pandas as pd
import random
import time
import matplotlib.pyplot as plt

# ophalen van kolommen uit het excel bestand en deze omzetten naar een dataframe
# dataframe is uitendelijk in de vorm van een dictionary

excel_file = "example_problems.xlsx"

df = pd.read_excel(excel_file, sheet_name='p4')

columns_to_drop = [col for col in df.columns if 'Unnamed:' in str(col)]
df = df.drop(columns=columns_to_drop)

jobs = df.to_dict(orient="records")

jobs_dict = {job["id"]: {"deadline": job["deadline"], "profit": job["profit"]} for job in jobs}

# print(jobs)

################ HELPER FUNCIONS ####################

# in deze sectie wordt de fitness functie gemaakt
# deze sectie bevat de 'fitness' functie, die fungeert als de evaluatiefunctie voor het GA.
# elke job heeft twee beperkingen: deadline en profit. het doel is om de totale profit te maximaliseren.
def profit_scheduler(sequence, jobs_dict):
    max_deadline = max(job["deadline"] for job in jobs_dict.values())
    slot_count = min(max_deadline, len(sequence))
    slots = [None] * slot_count
    total_profit = 0

    for job_id in sequence:
        deadline = jobs_dict[job_id]["deadline"]
        profit = jobs_dict[job_id]["profit"]
        # zoek van achter naar voren
        for t in range(min(deadline, slot_count) - 1, -1, -1):
            if slots[t] is None:
                slots[t] = job_id
                total_profit += profit
                # leeg tijdslot gevonden en de job is ingepland -> door met volgende job
                break  

    return total_profit

# dit is basically een wrapper functie voor profit_scheduler
def fitness(sequence, jobs_dict):
    return profit_scheduler(sequence, jobs_dict)

# crossover is het proces waarbij genetische informatie van twee ouders wordt gecombineerd.
# dit implementeert de 'Ordered Crossover (OX1)' methode.
def crossover(parent1, parent2):
    size = len(parent1)
    
    # a en b zijn hier de snijpunten die gelden voor parent1
    a, b = sorted(random.sample(range(size), 2))
    child = [None] * size

    # het kind krijgt dezelfde random snijpunten als parent1 in dit geval door te slicen
    child[a:b] = parent1[a:b]

    # een nieuwe list genaamd fill wordt hier gemaakt dmv list comprehension
    # alle elementen worden verzameld uit parent2 die nog niet in de child staan
    fill = [x for x in parent2 if x not in child]

    # de overige punten 
    idx = 0
    # de for loop vult de 'None' waarde in uit de 'fill' lijst
    for i in range(size):
        if child[i] is None:
            child[i] = fill[idx]
            idx += 1

    return child


# mutatie introduceert willekeurige veranderingen om genetische diversiteit te behouden
# en te ontsnappen aan lokale optima. dit is 'swap mutatie'
def mutation(sequence, mutation_rate):
    seq = sequence[:]

    if random.random() < mutation_rate:
        a, b = random.sample(range(len(seq)), 2)
        seq[a], seq[b] = seq[b], seq[a]

    return seq

        
########## PYPLOT FUNCTIE #############    
def plot_results(all_runs_data):
    plt.style.use('seaborn-v0_8-whitegrid')
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
    
    for i, run_data in enumerate(all_runs_data):
        ax1.plot(run_data['best_fitness_per_gen'], label=f'Run {i+1} - Beste Fitness')
        ax2.plot(run_data['mean_fitness_per_gen'], label=f'Run {i+1} - Gemiddelde Fitness')

    ax1.set_xlabel("Generatie")
    ax1.set_ylabel("Fitness")
    ax1.set_title("Evolutie van Beste Fitness")
    ax1.legend()
    
    ax2.set_xlabel("Generatie")
    ax2.set_ylabel("Fitness")
    ax2.set_title("Evolutie van Gemiddelde Fitness")
    ax2.legend()
    
    plt.tight_layout()
    plt.show()


########### MAIN LOOP ###########
# hier is de hoofdloop die het genetisch algoritme uitvoert
def genetic_algorithm(
    jobs_dict, 
    population_size, 
    generations, 
    crossover_rate, 
    mutation_rate
):
    # initialisatie
    job_ids = list(jobs_dict.keys())
    population = [random.sample(job_ids, len(job_ids)) for _ in range(population_size)]

    # we willen een dictionary initaliseren voor duidelijkere logging
    history = {
        'best_fitness_per_gen': [],
        'mean_fitness_per_gen': [],
        'runtime_history': []
    }
    start_time = time.time() 

    for gen in range(generations):
        print(f"\n--- Generation {gen+1} ---")

        # evaluatie

        fitness_cache = {tuple(ind): fitness(ind, jobs_dict) for ind in population}

        # houd de beste bij
        best_individual = max(population, key=lambda ind: fitness_cache[tuple(ind)])
        best_fitness = fitness_cache[tuple(best_individual)]

        # bereken de gemiddelde tijd
        mean_fitness = sum(fitness_cache.values()) / len (fitness_cache)

        # append de gegevens naar de history dictionary die eerder is gemaakt
        history['best_fitness_per_gen'].append(best_fitness)
        history['mean_fitness_per_gen'].append(best_fitness)

        # bereken de huidige run tijd 
        current_runtime = time.time() - start_time
        history['runtime_history'].append(current_runtime)


        print(f"Best fitness: {best_fitness}")

        elite_count = 2
        sorted_pop = sorted(population, key=lambda ind: fitness_cache[tuple(ind)], reverse=True)
        new_population = sorted_pop[:elite_count]  # behoud elites

        # selectie
        fitness_cache = {tuple(ind): fitness(ind, jobs_dict) for ind in population}
        # toernooi selectie
        def tournament_selection():
            contenders = random.sample(population, 3)
            contender_scores = [fitness(ind, jobs_dict) for ind in contenders]
            return contenders[contender_scores.index(max(contender_scores))]

        new_population = []

        # kinderen genereren
        while len(new_population) < population_size:
            parent1 = tournament_selection()
            parent2 = tournament_selection()

            if random.random() < crossover_rate:
                child = crossover(parent1, parent2)
            else:
                child = parent1[:]  # kopie zonder crossover

            # mutatie
            child = mutation(child, mutation_rate)

            new_population.append(child)

        # nieuwe generatie
        population = new_population

    return best_individual, best_fitness, history



if __name__ == '__main__':
    all_runs_history = []
    num_runs = 3
    
    for i in range(num_runs):
        print(f"\n==== Starting Run {i+1}/{num_runs} ====")
        best_individual, best_fitness, history = genetic_algorithm(
        jobs_dict,
        population_size=500,   # wat groter = meer diversiteit
        generations=100,       # genoeg om convergentie te zien
        crossover_rate=0.9,   # recombineren
        mutation_rate=0.2     # iets hoger zodat je uit lokale optima kunt ontsnappen
    )
        all_runs_history.append(history)
        print(f"\nRun {i+1} finished with best profit: {best_fitness}")

    # Plot de resultaten
    plot_results(all_runs_history)
