from typing import List, Dict
from dataclasses import dataclass

@dataclass
class PrintJob:
    id: str
    volume: float
    priority: int
    print_time: int

@dataclass
class PrinterConstraints:
    max_volume: float
    max_items: int

def optimize_printing(print_jobs: List[Dict], constraints: Dict) -> Dict:
    """
    Оптимізує чергу 3D-друку згідно з пріоритетами та обмеженнями принтера

    Args:
        print_jobs: Список завдань на друк
        constraints: Обмеження принтера

    Returns:
        Dict з порядком друку та загальним часом
    """
    max_volume = constraints["max_volume"]
    max_items = constraints["max_items"]

    total_time = 0
    print_order: List[str] = []

    def process_priority(jobs: List[Dict]):
        nonlocal total_time, print_order
        jobs = sorted(jobs, key=lambda j: j["print_time"], reverse=True)

        batch, batch_vol, batch_cnt, batch_max = [], 0.0, 0, 0

        def flush_batch():
            nonlocal batch, batch_vol, batch_cnt, batch_max, total_time, print_order
            if batch:
                print_order.extend([j["id"] for j in batch])
                total_time += batch_max
            batch, batch_vol, batch_cnt, batch_max = [], 0.0, 0, 0
            return batch, batch_vol, batch_cnt, batch_max

        for job in jobs:
            if job["volume"] > max_volume or max_items < 1:
                continue

            can_fit = (batch_cnt + 1 <= max_items) and (batch_vol + job["volume"] <= max_volume)

            if not can_fit:
                batch, batch_vol, batch_cnt, batch_max = flush_batch()

            batch.append(job)
            batch_vol += job["volume"]
            batch_cnt += 1
            batch_max = max(batch_max, job["print_time"])

        batch, batch_vol, batch_cnt, batch_max = flush_batch()

    for pr in (1, 2, 3):
        pr_jobs = [j for j in print_jobs if j["priority"] == pr]
        if pr_jobs:
            process_priority(pr_jobs)

    return {
        "print_order": print_order, 
        "total_time": total_time
    }


# Тестування
def test_printing_optimization():
    # Тест 1: Моделі однакового пріоритету
    test1_jobs = [
        {"id": "M1", "volume": 100, "priority": 1, "print_time": 120},
        {"id": "M2", "volume": 150, "priority": 1, "print_time": 90},
        {"id": "M3", "volume": 120, "priority": 1, "print_time": 150}
    ]

    # Тест 2: Моделі різних пріоритетів
    test2_jobs = [
        {"id": "M1", "volume": 100, "priority": 2, "print_time": 120},  # лабораторна
        {"id": "M2", "volume": 150, "priority": 1, "print_time": 90},  # дипломна
        {"id": "M3", "volume": 120, "priority": 3, "print_time": 150}  # особистий проєкт
    ]

    # Тест 3: Перевищення обмежень об'єму
    test3_jobs = [
        {"id": "M1", "volume": 250, "priority": 1, "print_time": 180},
        {"id": "M2", "volume": 200, "priority": 1, "print_time": 150},
        {"id": "M3", "volume": 180, "priority": 2, "print_time": 120}
    ]

    constraints = {
        "max_volume": 300,
        "max_items": 2
    }

    print("Тест 1 (однаковий пріоритет):")
    result1 = optimize_printing(test1_jobs, constraints)
    print(f"Порядок друку: {result1['print_order']}")
    print(f"Загальний час: {result1['total_time']} хвилин")

    print("\\nТест 2 (різні пріоритети):")
    result2 = optimize_printing(test2_jobs, constraints)
    print(f"Порядок друку: {result2['print_order']}")
    print(f"Загальний час: {result2['total_time']} хвилин")

    print("\\nТест 3 (перевищення обмежень):")
    result3 = optimize_printing(test3_jobs, constraints)
    print(f"Порядок друку: {result3['print_order']}")
    print(f"Загальний час: {result3['total_time']} хвилин")

if __name__ == "__main__":
    test_printing_optimization()

