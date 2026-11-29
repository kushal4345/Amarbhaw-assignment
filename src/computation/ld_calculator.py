class LiquidatedDamagesCalculator:
    @staticmethod
    def calculate_ld(
        contract_value: float,
        days_delayed: int,
        ld_rate_per_day: float = 0.0005, # 0.05% per day
        max_cap_percentage: float = 10.0, # 10%
        grace_period_days: int = 7
    ) -> dict:
        """
        Calculates exact contractual Liquidated Damages (LD) exposure deterministically.
        
        Formula:
          effective_delay = max(0, days_delayed - grace_period_days)
          gross_ld = effective_delay * ld_rate_per_day * contract_value
          max_cap = (max_cap_percentage / 100.0) * contract_value
          net_ld = min(gross_ld, max_cap)
        """
        in_grace_period = days_delayed <= grace_period_days
        effective_delay_days = max(0, days_delayed - grace_period_days)

        daily_rate_amount = contract_value * ld_rate_per_day
        gross_ld = effective_delay_days * daily_rate_amount
        max_cap_amount = (max_cap_percentage / 100.0) * contract_value
        net_ld = min(gross_ld, max_cap_amount)
        is_capped = gross_ld >= max_cap_amount

        # Currency formatting helper
        def format_inr(amount: float) -> str:
            if amount >= 10000000: # 1 Crore
                return f"₹{amount / 10000000:.2f} Cr"
            elif amount >= 100000: # 1 Lakh
                return f"₹{amount / 100000:.2f} Lakhs"
            return f"₹{amount:,.2f}"

        return {
            "total_contract_value": contract_value,
            "total_contract_value_formatted": format_inr(contract_value),
            "days_delayed": days_delayed,
            "grace_period_days": grace_period_days,
            "effective_delay_days": effective_delay_days,
            "in_grace_period": in_grace_period,
            "ld_rate_per_day": ld_rate_per_day,
            "ld_rate_per_day_pct": f"{ld_rate_per_day * 100:.3f}%",
            "daily_penalty_amount": daily_rate_amount,
            "daily_penalty_formatted": format_inr(daily_rate_amount),
            "gross_ld_amount": gross_ld,
            "max_cap_percentage": max_cap_percentage,
            "max_cap_amount": max_cap_amount,
            "max_cap_formatted": format_inr(max_cap_amount),
            "final_ld_exposure": net_ld,
            "final_ld_exposure_formatted": format_inr(net_ld),
            "is_capped": is_capped,
            "formula_explanation": (
                f"Effective Delay = {effective_delay_days} days (after {grace_period_days}-day grace period). "
                f"Rate = {ld_rate_per_day*100:.3f}%/day ({format_inr(daily_rate_amount)}/day). "
                f"Total Exposure = {format_inr(net_ld)} (Cap: {format_inr(max_cap_amount)})."
            )
        }
