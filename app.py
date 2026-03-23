"""Restaurant Tax Calculator - Streamlit App for Indian Restaurant Owners."""

import streamlit as st
from tax_calculator import (
    calculate_gst,
    calculate_income_tax,
    calculate_savings,
    check_eligibility,
    generate_recommendation,
)

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Restaurant Tax Calculator",
    page_icon="🧾",
    layout="centered",
)

# ---------------------------------------------------------------------------
# Custom CSS
# ---------------------------------------------------------------------------
st.markdown(
    """
    <style>
    .info-text {
        color: #888;
        font-size: 0.82rem;
        margin-top: -10px;
        margin-bottom: 16px;
        line-height: 1.4;
    }
    .metric-card {
        background: #f8f9fa;
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        border: 1px solid #e9ecef;
    }
    .metric-card h3 {
        margin: 0;
        font-size: 0.9rem;
        color: #666;
        font-weight: 500;
    }
    .metric-card p {
        margin: 6px 0 0;
        font-size: 1.6rem;
        font-weight: 700;
        color: #1a1a1a;
    }
    .savings-card {
        background: linear-gradient(135deg, #d4edda 0%, #c3e6cb 100%);
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        border: 1px solid #b1dfbb;
        margin-top: 10px;
    }
    .savings-card h3 { margin: 0; font-size: 0.9rem; color: #155724; font-weight: 500; }
    .savings-card p { margin: 6px 0 0; font-size: 1.6rem; font-weight: 700; color: #155724; }
    .overpay-card {
        background: linear-gradient(135deg, #f8d7da 0%, #f5c6cb 100%);
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        border: 1px solid #f1b0b7;
        margin-top: 10px;
    }
    .overpay-card h3 { margin: 0; font-size: 0.9rem; color: #721c24; font-weight: 500; }
    .overpay-card p { margin: 6px 0 0; font-size: 1.6rem; font-weight: 700; color: #721c24; }
    .cta-section {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 16px;
        padding: 30px;
        color: white;
        text-align: center;
        margin-top: 30px;
    }
    .cta-section h2 { color: white; margin-bottom: 8px; }
    .cta-section p { color: rgba(255,255,255,0.9); }
    .disclaimer {
        color: #999;
        font-size: 0.75rem;
        text-align: center;
        margin-top: 30px;
        padding: 10px;
        border-top: 1px solid #eee;
    }
    .recommendation-card {
        background: linear-gradient(135deg, #e8f5e9 0%, #c8e6c9 100%);
        border-radius: 14px;
        padding: 24px;
        border-left: 6px solid #2e7d32;
        margin: 16px 0;
    }
    .recommendation-card.negative {
        background: linear-gradient(135deg, #fff3e0 0%, #ffe0b2 100%);
        border-left-color: #e65100;
    }
    .recommendation-card h3 {
        margin: 0 0 8px;
        font-size: 1.05rem;
        color: #1b5e20;
        font-weight: 600;
    }
    .recommendation-card.negative h3 { color: #e65100; }
    .recommendation-card p {
        margin: 0;
        font-size: 0.95rem;
        color: #333;
        line-height: 1.5;
    }
    .insight-row {
        display: flex;
        gap: 12px;
        margin-top: 12px;
    }
    .insight-item {
        flex: 1;
        background: #fff;
        border-radius: 10px;
        padding: 16px;
        text-align: center;
        border: 1px solid #e0e0e0;
    }
    .insight-item h4 {
        margin: 0;
        font-size: 0.8rem;
        color: #888;
        font-weight: 500;
    }
    .insight-item p {
        margin: 6px 0 0;
        font-size: 1.35rem;
        font-weight: 700;
        color: #1a1a1a;
    }
    .tax-loss-banner {
        background: linear-gradient(135deg, #ffebee 0%, #ffcdd2 100%);
        border-radius: 12px;
        padding: 20px;
        border-left: 6px solid #c62828;
        margin: 16px 0;
    }
    .tax-loss-banner h3 {
        margin: 0 0 6px;
        font-size: 1rem;
        color: #b71c1c;
        font-weight: 600;
    }
    .tax-loss-banner p {
        margin: 0;
        font-size: 0.9rem;
        color: #333;
    }
    @media (max-width: 768px) {
        .metric-card p, .savings-card p, .overpay-card p {
            font-size: 1.2rem;
        }
        .metric-card, .savings-card, .overpay-card {
            padding: 14px;
        }
        .metric-card h3, .savings-card h3, .overpay-card h3 {
            font-size: 0.8rem;
        }
        .insight-item p {
            font-size: 1.1rem;
        }
        .insight-item h4 {
            font-size: 0.75rem;
        }
        .recommendation-card {
            padding: 16px;
        }
        .cta-section {
            padding: 20px;
        }
        .info-text {
            font-size: 0.78rem;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def fmt(amount: float) -> str:
    """Format amount in Indian style with rupee symbol."""
    if amount >= 10000000:
        return f"₹{amount / 10000000:,.2f} Cr"
    if amount >= 100000:
        return f"₹{amount / 100000:,.2f} L"
    return f"₹{amount:,.0f}"


# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.title("🧾 Restaurant Tax Calculator")
st.markdown("Estimate your tax liability in **under 60 seconds**. Built for Indian restaurant owners.")
st.divider()

# ---------------------------------------------------------------------------
# Input Section
# ---------------------------------------------------------------------------
st.subheader("Your Business Details")

# 1. Ownership Type
ownership_type = st.selectbox(
    "How is your restaurant registered?",
    ["Sole Proprietor", "Partnership Firm", "Private Limited Company"],
    help="How your business is legally registered.",
)
st.markdown(
    '<p class="info-text">ℹ️ Not sure? Most small restaurant owners are <strong>Sole Proprietors</strong> (single owner, no company registration). If you have partners, choose Partnership. If you registered a company, choose Private Limited.</p>',
    unsafe_allow_html=True,
)

# 2. GST Type (moved before revenue so we can back-calculate if needed)
gst_options = {"5% — Most Restaurants": 5, "18% — Hotels & Premium Dining": 18}
gst_label = st.selectbox(
    "GST Type",
    list(gst_options.keys()),
    help="GST rate applicable to your restaurant.",
)
gst_rate = gst_options[gst_label]
st.markdown(
    '<p class="info-text">ℹ️ Most standalone restaurants charge 5% GST. If your restaurant is inside a hotel (4-star or above), select 18%.</p>',
    unsafe_allow_html=True,
)

# 3. Revenue includes GST toggle
gst_inclusive = st.toggle(
    "My sales amount includes GST",
    value=True,
    help="Turn ON if you're entering the total amount collected from customers (including GST).",
)
st.markdown(
    '<p class="info-text">ℹ️ <strong>ON</strong> = You are entering what customers pay you (includes GST). '
    "We'll automatically remove the GST portion to get your actual sales. "
    "<strong>OFF</strong> = You are entering sales excluding GST (as shown in your tax returns).</p>",
    unsafe_allow_html=True,
)

# 4 & 5. Revenue and Expenses side by side
col1, col2 = st.columns(2)

with col1:
    sales_label = "Monthly Collections (₹)" if gst_inclusive else "Monthly Sales (₹)"
    monthly_input = st.number_input(
        sales_label,
        min_value=0,
        value=500000,
        step=10000,
        help="Total monthly sales.",
    )
    if gst_inclusive:
        monthly_revenue = monthly_input / (1 + gst_rate / 100)
        st.markdown(
            f'<p class="info-text">ℹ️ You collect <strong>{fmt(monthly_input)}</strong> from customers. '
            f"After removing {gst_rate}% GST, your actual sales = <strong>{fmt(monthly_revenue)}</strong>.</p>",
            unsafe_allow_html=True,
        )
    else:
        monthly_revenue = monthly_input
        st.markdown(
            '<p class="info-text">ℹ️ Your total monthly sales — dine-in + takeaway + Swiggy/Zomato + any other income. Enter the amount before subtracting costs.</p>',
            unsafe_allow_html=True,
        )

with col2:
    monthly_expenses = st.number_input(
        "Monthly Costs (₹)",
        min_value=0,
        value=350000,
        step=10000,
        help="Total monthly operating costs.",
    )
    st.markdown(
        '<p class="info-text">ℹ️ Everything you spend to run the restaurant — rent, staff salaries, ingredients, electricity, gas, packaging, etc.</p>',
        unsafe_allow_html=True,
    )

# 5. Presumptive Taxation Toggle
presumptive = st.toggle(
    "Use Simplified Tax Scheme (Section 44AD)",
    value=False,
    help="Simplified tax scheme for small businesses.",
)
st.markdown(
    '<p class="info-text">ℹ️ With this scheme, the government assumes only 6-8% of your sales is profit. You pay tax on that small amount instead of your actual profit. Available if annual sales are under ₹2 crore (₹3 crore if most payments are digital).</p>',
    unsafe_allow_html=True,
)

digital_revenue_pct = 0
if presumptive:
    digital_revenue_pct = st.slider(
        "What % of your payments come digitally? (UPI, cards, online orders)",
        min_value=0, max_value=100, value=50, step=5,
    )
    st.markdown(
        '<p class="info-text">Digital payments (UPI, debit/credit cards, net banking) '
        "are taxed at a lower rate (6%) compared to cash payments (8%). "
        "Higher digital % = lower tax.</p>",
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------------------
# Input Validation
# ---------------------------------------------------------------------------
if monthly_expenses > 0 and monthly_expenses >= monthly_revenue:
    st.warning(
        "Your monthly costs are equal to or higher than your sales. "
        "This means your restaurant is not making a profit. Please double-check your numbers."
    )

# ---------------------------------------------------------------------------
# Calculations
# ---------------------------------------------------------------------------
annual_revenue = monthly_revenue * 12
annual_expenses = monthly_expenses * 12

gst = calculate_gst(monthly_revenue, gst_rate)
tax = calculate_income_tax(annual_revenue, annual_expenses, ownership_type, presumptive, digital_revenue_pct)
comparison = calculate_savings(annual_revenue, annual_expenses, ownership_type, presumptive, digital_revenue_pct)
eligibility = check_eligibility(annual_revenue, ownership_type, digital_revenue_pct)
recommendation = generate_recommendation(annual_revenue, annual_expenses, ownership_type, digital_revenue_pct)

# ---------------------------------------------------------------------------
# Eligibility Alerts (Feature 1)
# ---------------------------------------------------------------------------
if presumptive:
    for w in eligibility["warnings"]:
        st.error(w)
    if eligibility["eligible"]:
        for note in eligibility["info"]:
            st.warning(note)
    if not eligibility["eligible"]:
        st.warning("You selected the simplified scheme but you're not eligible. We've calculated your tax using the regular method instead.")
        # Override: recalculate with normal method
        tax = calculate_income_tax(annual_revenue, annual_expenses, ownership_type, False)

# ---------------------------------------------------------------------------
# Results Dashboard
# ---------------------------------------------------------------------------
st.divider()
st.subheader("📊 Your Tax Estimate")

# Row 1: Key metrics
c1, c2, c3, c4 = st.columns(4)

with c1:
    st.markdown(
        f'<div class="metric-card"><h3>GST You Collect (per year)</h3><p>{fmt(gst["annual_gst"])}</p></div>',
        unsafe_allow_html=True,
    )
with c2:
    st.markdown(
        f'<div class="metric-card"><h3>Your Yearly Sales</h3><p>{fmt(annual_revenue)}</p></div>',
        unsafe_allow_html=True,
    )
with c3:
    st.markdown(
        f'<div class="metric-card"><h3>Your Yearly Profit (Sales - Costs)</h3><p>{fmt(tax["annual_profit"])}</p></div>',
        unsafe_allow_html=True,
    )
with c4:
    st.markdown(
        f'<div class="metric-card"><h3>Income Tax You Owe (per year)</h3><p>{fmt(tax["total_tax"])}</p></div>',
        unsafe_allow_html=True,
    )

st.markdown("<br>", unsafe_allow_html=True)

# GST note
st.info(
    f"**GST Collected: {fmt(gst['annual_gst'])}/year ({fmt(gst['monthly_gst'])}/month)** — "
    "This is collected from customers and passed to the government. It is not your cost."
)

# Tax breakdown
with st.expander("📋 How is your tax calculated?"):
    st.markdown(f"**Business Type:** {ownership_type}")
    method = "Simplified Scheme (govt assumes 6-8% of sales is profit)" if presumptive else "Regular Method (Sales minus Costs)"
    st.markdown(f"**Calculation Method:** {method}")
    st.markdown(f"**Amount the government taxes:** {fmt(tax['taxable_income'])}")
    st.markdown(f"**Income Tax (before surcharge):** {fmt(tax['base_tax'])}")
    st.markdown(f"**Govt surcharge for health & education (4% extra on tax):** {fmt(tax['cess'])}")
    st.markdown(f"**Total Tax You Owe:** {fmt(tax['total_tax'])}")

# ---------------------------------------------------------------------------
# Smart Recommendation (Feature 2 - Decision Engine)
# ---------------------------------------------------------------------------
st.divider()
st.subheader("🧠 Smart Recommendation")

if presumptive and eligibility["eligible"]:
    st.markdown(
        '<div class="recommendation-card">'
        '<h3>✅ You\'re already on the Simplified Scheme</h3>'
        f'<p>You are saving <strong>{fmt(recommendation["savings"])}</strong> per year compared to the regular method. '
        'Keep going!</p></div>',
        unsafe_allow_html=True,
    )
elif recommendation["recommend_presumptive"] and eligibility["eligible"]:
    st.markdown(
        f'<div class="recommendation-card">'
        f'<h3>💡 Recommendation</h3>'
        f'<p>{recommendation["recommendation"]}</p></div>',
        unsafe_allow_html=True,
    )
elif recommendation["recommend_presumptive"] and not eligibility["eligible"]:
    st.markdown(
        '<div class="recommendation-card negative">'
        '<h3>💡 Recommendation</h3>'
        '<p>The simplified tax scheme would save you money, but you are not eligible. '
        'Consult a Chartered Accountant to explore other tax-saving options.</p></div>',
        unsafe_allow_html=True,
    )
else:
    st.markdown(
        f'<div class="recommendation-card negative">'
        f'<h3>💡 Recommendation</h3>'
        f'<p>{recommendation["recommendation"]}</p></div>',
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------------------
# Additional Insights
# ---------------------------------------------------------------------------
st.divider()
st.subheader("📈 Tax Insights")

ins1, ins2, ins3 = st.columns(3)
with ins1:
    st.markdown(
        f'<div class="insight-item"><h4>Tax as % of Sales</h4>'
        f'<p>{recommendation["effective_tax_rate"]:.1f}%</p></div>',
        unsafe_allow_html=True,
    )
with ins2:
    st.markdown(
        f'<div class="insight-item"><h4>For every ₹100 profit, you pay</h4>'
        f'<p>₹{recommendation["tax_pct_of_profit"]:.0f}</p></div>',
        unsafe_allow_html=True,
    )
with ins3:
    st.markdown(
        f'<div class="insight-item"><h4>You Could Save (vs. current method)</h4>'
        f'<p>{fmt(recommendation["savings"])}</p></div>',
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------------------
# Current Tax vs Optimized Tax Comparison
# ---------------------------------------------------------------------------
st.subheader("💡 Current Tax vs Optimized Tax")

col_cur, col_opt = st.columns(2)

with col_cur:
    card_class = "overpay-card" if recommendation["can_save"] else "metric-card"
    label = "Your Current Tax"
    st.markdown(
        f'<div class="{card_class}"><h3>{label}</h3><p>{fmt(recommendation["normal_tax"])}</p></div>',
        unsafe_allow_html=True,
    )

with col_opt:
    card_class = "savings-card" if recommendation["can_save"] else "metric-card"
    st.markdown(
        f'<div class="{card_class}"><h3>Tax with Simplified Scheme</h3><p>{fmt(recommendation["presumptive_tax"])}</p></div>',
        unsafe_allow_html=True,
    )

if recommendation["can_save"]:
    st.markdown(
        f'<div class="savings-card"><h3>🎉 Potential Annual Savings</h3>'
        f'<p>{fmt(recommendation["savings"])}</p></div>',
        unsafe_allow_html=True,
    )
    st.success(
        f"You could save **{fmt(recommendation['savings'])}** per year by switching to the Simplified Tax Scheme!"
    )
else:
    st.markdown(
        '<div class="metric-card" style="margin-top:10px"><h3>✅ Tax Status</h3>'
        "<p style='font-size:1rem'>You're already on the optimal plan!</p></div>",
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------------------
# Potential Tax Loss Indicator
# ---------------------------------------------------------------------------
if recommendation["significant_loss"]:
    st.markdown(
        '<div class="tax-loss-banner">'
        '<h3>⚠️ You May Be Overpaying Tax</h3>'
        '<p>You may be overpaying more than ₹2 lakh in tax per year. A detailed tax review with a '
        'Chartered Accountant is strongly recommended.</p></div>',
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------------------
# Consulting CTA
# ---------------------------------------------------------------------------
st.divider()
st.markdown(
    '<div class="cta-section">'
    "<h2>Want to legally reduce your tax bill?</h2>"
    "<p>Get a <strong>free consultation</strong> to optimize your taxes and keep more of your hard-earned money.</p>"
    "</div>",
    unsafe_allow_html=True,
)

st.markdown("<br>", unsafe_allow_html=True)

with st.form("consultation_form"):
    st.subheader("📞 Book a Free Consultation")
    name = st.text_input("Your Name")
    phone = st.text_input("Phone Number")
    submitted = st.form_submit_button("Get Free Tax Consultation", type="primary", use_container_width=True)

    if submitted:
        phone_clean = phone.strip().replace(" ", "").replace("-", "")
        phone_valid = phone_clean.isdigit() and len(phone_clean) == 10
        if not name:
            st.error("Please enter your name.")
        elif not phone or not phone_valid:
            st.error("Please enter a valid 10-digit phone number (e.g., 9876543210).")
        else:
            st.success(f"Thank you, **{name}**! We'll call you at **{phone}** shortly.")
            # Log to console for now
            print(f"[LEAD] Name: {name}, Phone: {phone}")
            print(f"  Revenue: {monthly_revenue}/mo, Expenses: {monthly_expenses}/mo")
            print(f"  Ownership: {ownership_type}, GST: {gst_rate}%, Presumptive: {presumptive}")
            print(f"  Estimated Tax: {tax['total_tax']:.0f}, Potential Savings: {comparison['savings']:.0f}")

# ---------------------------------------------------------------------------
# Disclaimer
# ---------------------------------------------------------------------------
st.markdown(
    '<p class="disclaimer">⚠️ <strong>Disclaimer:</strong> This is an estimate for informational purposes only. '
    "Actual tax liability may vary based on deductions, exemptions, and other factors. "
    "Please consult a qualified Chartered Accountant for accurate tax planning.</p>",
    unsafe_allow_html=True,
)
