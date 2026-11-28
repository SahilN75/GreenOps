import argparse
from wma_demo import weighted_moving_average


def decide(values, flexible, deadline_slots):
    if not values:
        raise ValueError("At least one intensity value is required")

    if not flexible:
        return "RUN NOW", 0

    if deadline_slots < 1:
        raise ValueError("deadline_slots must be positive")

    candidates = values[:deadline_slots]
    smoothed = weighted_moving_average(candidates)
    best_slot = min(range(len(smoothed)), key=smoothed.__getitem__)

    if smoothed[best_slot] < values[0]:
        return "DELAY", best_slot
    return "RUN NOW", 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--intensities", default="700,650,500,300,200,250")
    parser.add_argument("--flexible", action="store_true")
    parser.add_argument("--deadline-slots", type=int, default=6)
    args = parser.parse_args()

    values = [float(x) for x in args.intensities.split(",")]
    decision, slot = decide(values, args.flexible, args.deadline_slots)

    print("Decision:", decision)
    print("Selected slot:", slot)
    print("Reason: flexible workload can use a lower-WMA slot"
          if decision == "DELAY" else "Run immediately")
