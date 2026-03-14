# Python Genetic Algorithm for Job Sequencing with Deadlines & Profits
# This code is meant to be run and inspected so you can follow the "train of thought".
# It implements a GA where each chromosome is a permutation of job ids.
# Fitness = total profit obtained when scheduling jobs into time slots according to their deadlines.

import random
from copy import deepcopy
import pandas as pd

# ophalen van kolommen uit het excel bestand en deze omzetten naar een dataframe
# dataframe is uitendelijk in de vorm van een dictionary

excel_file = "example_problems.xlsx"

df = pd.read_excel(excel_file, sheet_name='p4')

columns_to_drop = [col for col in df.columns if 'Unnamed:' in str(col)]
df = df.drop(columns=columns_to_drop)

jobs = df.to_dict(orient="records")

data = {job["id"]: {"deadline": job["deadline"], "profit": job["profit"]} for job in jobs}

# ------------------ Parameters ------------------
POPULATION_SIZE = 40       # population size
GENERATIONS = 120          # number of generations
MUTATION_RATE = 0.12       # mutation probability per child
ELITE_SIZE = 2             # how many best chromosomes survive each generation
TOURNAMENT_K = 3           # k for tournament selection
RANDOM_SEED = 42

random.seed(RANDOM_SEED)


# ------------------ Utility structures ------------------
jobs = [row["id"] for row in data]
jobs_dict = {row["id"]: {"deadline": row["deadline"], "profit": row["profit"]} for row in data}


# ------------------ Evaluation / Fitness ------------------
def schedule_profit(sequence, jobs_dict):
    """
    Given a permutation of job ids (sequence), simulate scheduling into slots and compute total profit.
    Algorithm (for a given sequence):
      - Let slot_count = min(max_deadline, number_of_jobs).
      - Create `slot_count` time slots (1..slot_count). Each slot holds at most one job.
      - Iterate jobs in `sequence` order. For each job:
          * Consider the latest slot <= job.deadline that is free (search from min(deadline,slot_count) down to 1).
          * If a free slot is found, assign the job to that slot and add its profit.
          * Otherwise, the job cannot be scheduled (profit 0).
    Why "latest slot"? Placing a job as late as possible preserves earlier slots for jobs with tighter deadlines.
    Returns (total_profit, slots_list) where slots_list is 0-based indexed list of job ids or None.
    """
    n = len(sequence)
    max_deadline = max(j["deadline"] for j in data)
    slot_count = min(max_deadline, n)  # can't have more distinct unit-time slots than n jobs
    slots = [None] * slot_count  # slots[0] is time slot 1
    total_profit = 0
    scheduled = {}
    for job_id in sequence:
        d = min(jobs_dict[job_id]["deadline"], slot_count)
        # try to find a free slot from d down to 1 (index d-1 down to 0)
        for s in range(d - 1, -1, -1):
            if slots[s] is None:
                slots[s] = job_id
                total_profit += jobs_dict[job_id]["profit"]
                scheduled[job_id] = s + 1  # human-friendly 1-based slot index
                break
    return total_profit, slots


def fitness(sequence):
    """Fitness is the total profit (higher is better)."""
    total_profit, _ = schedule_profit(sequence, jobs_dict)
    return total_profit


# ------------------ GA Operators ------------------
def init_population(pop_size):
    pop = []
    for _ in range(pop_size):
        chrom = jobs[:]
        random.shuffle(chrom)
        pop.append(chrom)
    return pop


def tournament_selection(population, k=TOURNAMENT_K):
    """Return one chromosome chosen by tournament selection (higher fitness wins)."""
    candidates = random.sample(population, k)
    candidates.sort(key=lambda c: fitness(c), reverse=True)
    return deepcopy(candidates[0])


def order_crossover(p1, p2):
    """
    Order Crossover (OX) for permutations.
    Produces one child from parents p1, p2.
    """
    size = len(p1)
    a, b = sorted(random.sample(range(size), 2))
    child = [None] * size
    # copy slice from p1
    child[a:b] = p1[a:b]
    # fill the rest from p2 in order
    fill = [x for x in p2 if x not in child]
    idx = 0
    for i in range(size):
        if child[i] is None:
            child[i] = fill[idx]
            idx += 1
    return child


def swap_mutation(chrom, mut_rate=MUTATION_RATE):
    """Swap mutation: with probability mut_rate perform one swap of two positions."""
    if random.random() < mut_rate:
        a, b = random.sample(range(len(chrom)), 2)
        chrom[a], chrom[b] = chrom[b], chrom[a]
    return chrom


# ------------------ Main GA Loop ------------------
def genetic_algorithm(pop_size=POPULATION_SIZE, gens=GENERATIONS):
    population = init_population(pop_size)
    best_seq = None
    best_profit = -1
    best_slots = None

    for gen in range(gens):
        # Evaluate and keep elites
        population.sort(key=lambda c: fitness(c), reverse=True)
        elites = deepcopy(population[:ELITE_SIZE])
        new_pop = elites[:]

        # Create new offspring until population full
        while len(new_pop) < pop_size:
            p1 = tournament_selection(population)
            p2 = tournament_selection(population)
            child = order_crossover(p1, p2)
            child = swap_mutation(child)
            new_pop.append(child)

        population = new_pop

        # Track best
        current_best = max(population, key=lambda c: fitness(c))
        current_profit = fitness(current_best)
        if current_profit > best_profit:
            best_profit = current_profit
            best_seq = current_best[:]
            _, best_slots = schedule_profit(best_seq, jobs_dict)

        # optional verbose progress
        if gen % 20 == 0 or gen == gens - 1:
            print(f"Gen {gen:3d} | Best profit so far: {best_profit} | Best seq: {best_seq}")

    return best_seq, best_profit, best_slots


# ------------------ Run GA and show result ------------------
best_sequence, best_profit, best_slots = genetic_algorithm()
print("\nFinal result:")
print("Best sequence (order tried by GA):", best_sequence)
print("Total profit achieved:", best_profit)
print("Slot assignments (1-based slots). None means slot unused:")
print(best_slots)

# Build a human-readable schedule table for the best solution
slot_count = len(best_slots)
schedule_table = []
for slot_idx in range(slot_count):
    job = best_slots[slot_idx]
    if job is None:
        schedule_table.append({"slot": slot_idx + 1, "job_id": None, "deadline": None, "profit": 0})
    else:
        jd = jobs_dict[job]["deadline"]
        jp = jobs_dict[job]["profit"]
        schedule_table.append({"slot": slot_idx + 1, "job_id": job, "deadline": jd, "profit": jp})

df_schedule = pd.DataFrame(schedule_table)

print("\nIf you want to run with a different dataset, replace `data` above or load a CSV into `df_jobs` and rebuild `jobs`/`jobs_dict`.")
print("Tips: increase POP_SIZE and GENS for larger problem sizes; tune MUT_RATE between 0.05 and 0.3; increase ELITE_SIZE to preserve good solutions.")
