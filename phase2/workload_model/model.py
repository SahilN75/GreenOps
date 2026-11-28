"""Validated workload input model for the Phase 2 simulator."""
from dataclasses import dataclass


@dataclass(frozen=True)
class WorkloadSpec:
    workload_id: str
    release_slot: int
    duration_slots: int
    deadline_slot: int
    average_power_w: float
    flexible: bool = True
    priority: int = 1

    def validate(self) -> None:
        if not self.workload_id.strip():
            raise ValueError("workload_id cannot be empty")
        if self.release_slot < 0 or self.duration_slots < 1:
            raise ValueError("release_slot must be >= 0 and duration_slots >= 1")
        if self.deadline_slot < self.release_slot + self.duration_slots:
            raise ValueError("deadline_slot cannot fit the requested duration")
        if self.average_power_w <= 0 or self.priority < 1:
            raise ValueError("average_power_w and priority must be positive")
