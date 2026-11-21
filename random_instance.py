import random

def get_random_instance_name(path):
    names = []

    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            parts = line.strip().split()

            if len(parts) == 2 and parts[0].lower() == "instance":
                names.append(parts[1])

    if not names:
        raise ValueError("No instances found in dataset.")

    return random.choice(names)
