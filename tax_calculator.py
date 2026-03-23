"""Tax calculation logic for Indian restaurant owners."""


def calculate_gst(monthly_revenue: float, gst_rate: float) -> dict:
    """Calculate GST collected on monthly and annual basis."""
    monthly_gst = monthly_revenue * gst_rate / 100
    return {
        "monthly_gst": monthly_gst,
        "annual_gst": monthly_gst * 12,
    }


def calculate_new_regime_tax(taxable_income: float) -> float:
    """Calculate income tax under India's new tax regime (FY 2024-25 onwards).

    Slabs:
        0 - 3,00,000:      0%
        3,00,001 - 7,00,000:  5%
        7,00,001 - 10,00,000: 10%
        10,00,001 - 12,00,000: 15%
        12,00,001 - 15,00,000: 20%
        Above 15,00,000:       30%
    """
    slabs = [
        (300000, 0.00),
        (400000, 0.05),
        (300000, 0.10),
        (200000, 0.15),
        (300000, 0.20),
        (float("inf"), 0.30),
    ]
    tax = 0.0
    remaining = taxable_income
    for width, rate in slabs:
        if remaining <= 0:
            break
        taxable_in_slab = min(remaining, width)
        tax += taxable_in_slab * rate
        remaining -= taxable_in_slab

    # Section 87A rebate: no tax if income <= 7,00,000
    if taxable_income <= 700000:
        tax = 0.0

    return tax


def calculate_income_tax(
    annual_revenue: float,
    annual_expenses: float,
    ownership_type: str,
    presumptive: bool,
    digital_revenue_pct: float = 0,
) -> dict:
    """Calculate income tax based on ownership type and taxation method."""
    annual_profit = annual_revenue - annual_expenses

    if presumptive:
        digital_portion = annual_revenue * (digital_revenue_pct / 100)
        cash_portion = annual_revenue - digital_portion
        taxable_income = (cash_portion * 0.08) + (digital_portion * 0.06)
    else:
        taxable_income = max(annual_profit, 0)

    if ownership_type == "Sole Proprietor":
        base_tax = calculate_new_regime_tax(taxable_income)
    elif ownership_type == "Partnership Firm":
        base_tax = taxable_income * 0.30
    else:  # Private Limited Company
        base_tax = taxable_income * 0.25

    cess = base_tax * 0.04
    total_tax = base_tax + cess

    return {
        "taxable_income": taxable_income,
        "base_tax": base_tax,
        "cess": cess,
        "total_tax": total_tax,
        "annual_profit": annual_profit,
    }


def calculate_normal_tax(
    annual_revenue: float,
    annual_expenses: float,
    ownership_type: str,
    digital_revenue_pct: float = 0,
) -> dict:
    """Calculate tax using the normal (non-presumptive) method."""
    return calculate_income_tax(
        annual_revenue, annual_expenses, ownership_type, presumptive=False,
        digital_revenue_pct=digital_revenue_pct,
    )


def calculate_presumptive_tax(
    annual_revenue: float,
    annual_expenses: float,
    ownership_type: str,
    digital_revenue_pct: float = 0,
) -> dict:
    """Calculate tax using the presumptive taxation method (Sec 44AD)."""
    return calculate_income_tax(
        annual_revenue, annual_expenses, ownership_type, presumptive=True,
        digital_revenue_pct=digital_revenue_pct,
    )


def check_eligibility(
    annual_revenue: float,
    ownership_type: str,
    digital_revenue_pct: float = 0,
) -> dict:
    """Check if the user is eligible for presumptive taxation under Sec 44AD.

    Returns a dict with:
        eligible (bool): Whether the user qualifies
        warnings (list[str]): RED-level warning messages
        info (list[str]): YELLOW-level informational notes
    """
    warnings: list[str] = []
    info: list[str] = []
    eligible = True

    # If digital receipts are 95% or more, turnover limit is 3 Cr; otherwise 2 Cr
    if digital_revenue_pct >= 95:
        turnover_limit = 30000000  # 3 crore
        limit_label = "3"
    else:
        turnover_limit = 20000000  # 2 crore
        limit_label = "2"

    if annual_revenue > turnover_limit:
        eligible = False
        warnings.append(
            f"The simplified tax scheme is only for businesses with annual sales under "
            f"Rs.{limit_label} crore. Your sales are higher, so this option is not available."
        )

    if ownership_type == "Private Limited Company":
        eligible = False
        warnings.append(
            "The simplified tax scheme is only for Sole Proprietors and Partnership Firms. "
            "It is not available for Private Limited Companies."
        )

    if eligible:
        info.append(
            "Important: Once you choose the simplified scheme, you must stay on it for "
            "5 years in a row. If you leave early, you cannot come back to it for some time."
        )

    return {"eligible": eligible, "warnings": warnings, "info": info}


def generate_recommendation(
    annual_revenue: float,
    annual_expenses: float,
    ownership_type: str,
    digital_revenue_pct: float = 0,
) -> dict:
    """Compare normal vs presumptive tax and generate a smart recommendation.

    Returns:
        normal_tax, presumptive_tax, savings, recommendation (str),
        effective_tax_rate, tax_pct_of_profit, significant_loss (bool)
    """
    normal = calculate_normal_tax(
        annual_revenue, annual_expenses, ownership_type,
        digital_revenue_pct=digital_revenue_pct,
    )
    presumptive = calculate_presumptive_tax(
        annual_revenue, annual_expenses, ownership_type,
        digital_revenue_pct=digital_revenue_pct,
    )

    normal_total = normal["total_tax"]
    presumptive_total = presumptive["total_tax"]
    savings = normal_total - presumptive_total
    annual_profit = normal["annual_profit"]

    if savings > 0:
        recommendation = (
            f"Good news! You could save Rs.{savings:,.0f} per year by switching to the "
            "Simplified Tax Scheme. The government would assume only a small portion of "
            "your sales is profit, so you pay tax on a much smaller amount."
        )
        recommend_presumptive = True
    else:
        recommendation = (
            "Your current setup is already saving you the most tax. "
            "The simplified scheme would actually increase what you owe."
        )
        recommend_presumptive = False

    # Effective tax rate = tax / revenue
    effective_tax_rate = (
        (normal_total / annual_revenue * 100) if annual_revenue > 0 else 0
    )

    # Tax as % of profit
    tax_pct_of_profit = (
        (normal_total / annual_profit * 100) if annual_profit > 0 else 0
    )

    return {
        "normal_tax": normal_total,
        "presumptive_tax": presumptive_total,
        "savings": abs(savings),
        "can_save": savings > 0,
        "recommendation": recommendation,
        "recommend_presumptive": recommend_presumptive,
        "effective_tax_rate": effective_tax_rate,
        "tax_pct_of_profit": tax_pct_of_profit,
        "significant_loss": savings > 200000,
    }


def calculate_savings(
    annual_revenue: float,
    annual_expenses: float,
    ownership_type: str,
    current_presumptive: bool,
    digital_revenue_pct: float = 0,
) -> dict:
    """Compare current tax vs optimized (presumptive) tax to show savings."""
    current = calculate_income_tax(
        annual_revenue, annual_expenses, ownership_type, current_presumptive,
        digital_revenue_pct=digital_revenue_pct,
    )

    optimized = calculate_income_tax(
        annual_revenue, annual_expenses, ownership_type, presumptive=True,
        digital_revenue_pct=digital_revenue_pct,
    )

    savings = current["total_tax"] - optimized["total_tax"]

    return {
        "current_tax": current["total_tax"],
        "optimized_tax": optimized["total_tax"],
        "savings": max(savings, 0),
        "can_save": savings > 0,
    }
