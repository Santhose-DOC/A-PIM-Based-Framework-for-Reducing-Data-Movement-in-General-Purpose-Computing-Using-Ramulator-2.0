from dataclasses import dataclass


@dataclass
class Workload:
    name: str
    operation: str
    dimensions: tuple
    element_size_bytes: int = 4


@dataclass
class WorkloadAnalysis:
    name: str
    operation: str
    total_elements: int
    read_elements: int
    write_elements: int
    arithmetic_operations: int
    read_bytes: int
    write_bytes: int
    total_data_movement_bytes: int
