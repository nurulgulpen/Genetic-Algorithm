# jobs = [4,5,6,7,2,34,4,53,534,53,534,3,534,42,36,654,774,765,765,77]

# # [job["53"] for job in sorted(jobs, key=lambda j: j["5"], reverse=True) ]

# #print(sorted(jobs, reverse=False))

# students = [
#     {'name': 'Alice', 'age': 20},
#     {'name': 'Bob', 'age': 18},
#     {'name': 'Charlie', 'age': 22}
# ]

# sorted_students = sorted(students, key=lambda student: student["age"], reverse=True)

# print(sorted_students)

import random

def order_crossover(parent1, parent2, verbose=True):
    """
    Two-point Order Crossover (OX).
    parent1, parent2: beide zijn lijsten met job IDs (permutaties van dezelfde lengte).
    Retourneert één child (list).
    """
    size = len(parent1)
    if size < 2:
        return parent1[:]  # niets te kruisen

    # kies twee snijpunten
    a, b = sorted(random.sample(range(size), 2))
    child = [None] * size

    # 1) kopieer slice van parent1
    child[a:b] = parent1[a:b]

    if verbose:
        print(f"parent1: {parent1}")
        print(f"parent2: {parent2}")
        print(f"cut points: a={a}, b={b}")
        print(f"child after copy slice [{a}:{b}]: {child}")

    # 2) vul de rest met parent2 in volgorde, sla duplicaten over
    fill = [x for x in parent2 if x not in child]
    if verbose:
        print(f"items from parent2 to fill (in order): {fill}")

    idx = 0
    for i in range(size):
        if child[i] is None:
            child[i] = fill[idx]
            idx += 1

    if verbose:
        print(f"final child: {child}\n")

    return child

random.seed(42)

# eenvoudige toy-ouders (vervang door echte job-ID-lijsten)
p1 = [1, 2, 3, 4, 5, 6]
p2 = [4, 5, 6, 1, 2, 3]

child = order_crossover(p1, p2, verbose=False)
print("Child returned:", child)
