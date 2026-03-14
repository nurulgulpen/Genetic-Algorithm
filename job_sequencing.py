from typing import List, Dict, Optional

def job_sequencing(jobs: List[Dict[str, int]]):
    # Step 1: sort jobs by profit
    jobs_sorted = sorted(jobs, key=lambda j: j["profit"], reverse=True)
    print("Jobs sorted by profit:")
    for job in jobs_sorted:
        print(job)

    # Step 2: find maximum deadline
    max_deadline = max(job["deadline"] for job in jobs_sorted)
    slots: List[Optional[int]] = [None] * max_deadline
    total_profit = 0

    # Step 3: place jobs greedily
    for job in jobs_sorted:
        d = job["deadline"]
        print(f"\nTrying to schedule job {job['id']} (profit={job['profit']}, deadline={d})")

        # search backwards for a free slot
        for t in range(d, 0, -1):
            if slots[t-1] is None:
                slots[t-1] = job["id"]
                total_profit += job["profit"]
                print(f"  -> Scheduled at slot {t}")
                break
        else:
            print("  -> Could not schedule (all slots full before deadline)")

    print("\nFinal schedule:", slots)
    print("Total profit:", total_profit)
    return slots, total_profit


# --- Example Run ---
jobs = [
    {"id": 1, "deadline": 2, "profit": 100},
    {"id": 2, "deadline": 1, "profit": 19},
    {"id": 3, "deadline": 2, "profit": 27},
    {"id": 4, "deadline": 1, "profit": 25},
    {"id": 5, "deadline": 3, "profit": 15},
]

job_sequencing(jobs)
