import math
from datetime import date, datetime

class ScheduleMathEngine:
    @staticmethod
    def calculate_variance(planned_qty: float, actual_qty: float) -> dict:
        """
        Calculates quantity variance and percentage progress against planned target.
        """
        deficit = planned_qty - actual_qty
        variance_pct = ((actual_qty - planned_qty) / planned_qty * 100.0) if planned_qty > 0 else 0.0
        achievement_pct = (actual_qty / planned_qty * 100.0) if planned_qty > 0 else 100.0

        return {
            "planned_quantity": planned_qty,
            "actual_quantity": actual_qty,
            "deficit_quantity": max(0.0, deficit),
            "variance_percentage": round(variance_pct, 2),
            "achievement_percentage": round(min(100.0, achievement_pct), 2),
            "is_delayed": deficit > 0.001
        }

    @staticmethod
    def estimate_delay_days(planned_qty: float, actual_qty: float, daily_run_rate: float) -> int:
        """
        Estimates the number of days behind schedule based on quantity deficit and daily run rate.
        """
        if actual_qty >= planned_qty:
            return 0
        if daily_run_rate <= 0:
            daily_run_rate = 1.0 # Avoid division by zero
        deficit = planned_qty - actual_qty
        return math.ceil(deficit / daily_run_rate)

    @staticmethod
    def evaluate_milestone_status(planned_end_date: date, current_date: date, achievement_pct: float) -> dict:
        """
        Determines whether a milestone is delayed, on-track, or at risk based on dates and achievement.
        """
        days_remaining = (planned_end_date - current_date).days
        is_past_due = days_remaining < 0

        if achievement_pct >= 100.0:
            status = "COMPLETED"
            days_overdue = 0
        elif is_past_due:
            status = "OVERDUE"
            days_overdue = abs(days_remaining)
        elif days_remaining <= 5 and achievement_pct < 80.0:
            status = "CRITICAL_RISK"
            days_overdue = 0
        elif achievement_pct < 70.0:
            status = "BEHIND_SCHEDULE"
            days_overdue = 0
        else:
            status = "ON_TRACK"
            days_overdue = 0

        return {
            "status": status,
            "days_remaining": days_remaining,
            "days_overdue": days_overdue
        }
