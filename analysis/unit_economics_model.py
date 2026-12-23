"""EcoSip AIoT Hardware + Health SaaS Unit Economics & Sensitivity Model.

Reproduces the financial assumptions presented in the EcoSip commercialization BP:
- Hardware gross contribution
- SaaS Pro attach rate & recurring gross margin
- 18-month blended LTV, blended CAC, LTV:CAC ratio, and break-even unit volume
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class EcoSipAssumptions:
    hw_retail_price: float = 39.0
    hw_landed_cogs: float = 16.5
    channel_fee_rate: float = 0.115  # blended D2C + marketplace fee
    saas_monthly_arpu: float = 3.9
    saas_gross_margin: float = 0.82
    saas_attach_rate: float = 0.28
    avg_paid_months_18m: float = 11.0
    accessory_upsell_gp: float = 12.4  # expected 18m gross profit from lid/filter/dock upsells
    blended_cac: float = 11.8
    fixed_launch_opex: float = 115_000.0


def compute_metrics(a: EcoSipAssumptions) -> dict:
    hw_net_gp = a.hw_retail_price * (1.0 - a.channel_fee_rate) - a.hw_landed_cogs
    hw_gross_margin_pct = hw_net_gp / a.hw_retail_price * 100.0
    saas_expected_gp = a.saas_attach_rate * a.saas_monthly_arpu * a.avg_paid_months_18m * a.saas_gross_margin
    ltv_18m = hw_net_gp + saas_expected_gp + a.accessory_upsell_gp
    ltv_cac_ratio = ltv_18m / a.blended_cac
    net_contribution_per_unit = ltv_18m - a.blended_cac
    breakeven_units = int(round(a.fixed_launch_opex / net_contribution_per_unit))

    return {
        "hw_net_gp": round(hw_net_gp, 2),
        "hw_blended_gm_pct": round(hw_gross_margin_pct, 1),
        "saas_expected_gp": round(saas_expected_gp, 2),
        "ltv_18m": round(ltv_18m, 2),
        "blended_cac": a.blended_cac,
        "ltv_cac_ratio": round(ltv_cac_ratio, 2),
        "breakeven_units": breakeven_units,
    }


def main() -> None:
    base = EcoSipAssumptions()
    m = compute_metrics(base)
    print("=" * 68)
    print("EcoSip AIoT Dual-Flywheel Unit Economics (Baseline 18-Month Model)")
    print("=" * 68)
    print(f"Hardware Net Gross Profit / Unit : ${m['hw_net_gp']:.2f} ({m['hw_blended_gm_pct']:.1f}% blended GM)")
    print(f"Expected SaaS Pro GP / User      : ${m['saas_expected_gp']:.2f} (attach={base.saas_attach_rate:.0%}, ARPU=${base.saas_monthly_arpu}/mo)")
    print(f"18-Month Blended LTV             : ${m['ltv_18m']:.2f}")
    print(f"Blended CAC (Campus + Paid D2C)  : ${m['blended_cac']:.2f}")
    print(f"LTV : CAC Ratio                  : {m['ltv_cac_ratio']:.2f}x")
    print(f"Break-Even Volume ($115K Opex)   : ~{m['breakeven_units']:,} units")

    print("\n--- Sensitivity Analysis: SaaS Attach Rate vs. LTV:CAC & Break-Even ---")
    for attach in (0.15, 0.22, 0.28, 0.35):
        res = compute_metrics(EcoSipAssumptions(saas_attach_rate=attach))
        print(
            f"  Attach={attach:>4.0%} -> 18M LTV=${res['ltv_18m']:>5.2f} | "
            f"LTV:CAC={res['ltv_cac_ratio']:.2f}x | Break-Even={res['breakeven_units']:,} units"
        )


if __name__ == "__main__":
    main()
