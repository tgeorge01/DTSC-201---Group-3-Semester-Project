import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date
from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER


st.set_page_config(
    page_title="BudgetWise",
    page_icon="💰",
    layout="wide"
)


# ---------------------------------
# CATEGORIES
# ---------------------------------

categories = [
    "Housing",
    "Food",
    "Transportation",
    "Apparel & Services",
    "Healthcare",
    "Insurance",
    "Entertainment",
    "Other"
]

display_names = {category: category for category in categories}


# National monthly averages based on BLS annual figures.
# Other combines the remaining BLS categories.

bls_monthly = {
    "Housing": 27790 / 12,
    "Food": 10633 / 12,
    "Transportation": 13492 / 12,
    "Apparel & Services": 2010 / 12,
    "Healthcare": 6470 / 12,
    "Insurance": 10175 / 12,
    "Entertainment": 4084 / 12,
    "Other": (
        986 + 1583 + 114 + 630 + 365 + 1335 + 2237
    ) / 12
}


# ---------------------------------
# INITIALIZE SESSION STATE
# ---------------------------------

# Default example budget: $4,200 monthly income.

default_expenses = {
    "Housing": 1800,
    "Food": 600,
    "Transportation": 400,
    "Apparel & Services": 150,
    "Healthcare": 250,
    "Insurance": 50,
    "Entertainment": 150,
    "Other": 150
}

# Save budget values separately from the visible input widgets.
# This prevents Streamlit from resetting values when changing pages.

if "saved_income" not in st.session_state:
    st.session_state.saved_income = 4200.0

for category in categories:
    saved_key = "saved_expense_" + category

    if saved_key not in st.session_state:
        st.session_state[saved_key] = float(
            default_expenses[category]
        )

# Initialize the visible input fields from saved values.

if "income_input" not in st.session_state:
    st.session_state.income_input = st.session_state.saved_income

for category in categories:
    input_key = "input_expense_" + category
    saved_key = "saved_expense_" + category

    if input_key not in st.session_state:
        st.session_state[input_key] = st.session_state[saved_key]

if "alert_index" not in st.session_state:
    st.session_state.alert_index = 0

if "recommendation_index" not in st.session_state:
    st.session_state.recommendation_index = 0

if "budget_signature" not in st.session_state:
    st.session_state.budget_signature = None

if "budget_history" not in st.session_state:
    st.session_state.budget_history = []

if "budget_month" not in st.session_state:
    st.session_state.budget_month = date.today().strftime("%B %Y")

if "savings_goal" not in st.session_state:
    st.session_state.savings_goal = 1000.0

if "current_savings" not in st.session_state:
    st.session_state.current_savings = 0.0

if "monthly_savings" not in st.session_state:
    st.session_state.monthly_savings = 100.0


# ---------------------------------
# WEBSITE DESIGN
# ---------------------------------

st.markdown("""
<style>
.stApp {
    background-color: #faf8ef !important;
    color: #26352d !important;
}

.block-container {
    max-width: 1250px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

h1, h2, h3, h4 {
    color: #08734c !important;
    font-family: Georgia, serif !important;
}

h1 {
    font-size: 2.5rem !important;
}

h2 {
    font-size: 2rem !important;
}

h3 {
    font-size: 1.5rem !important;
}

p, label, li {
    color: #26352d !important;
}

.subtitle {
    color: #46564a !important;
    font-size: 1.08rem;
    margin-bottom: 25px;
}

.sidebar-brand {
    color: #08734c !important;
    font-family: Georgia, serif !important;
    font-size: 1.4rem !important;
    font-weight: bold !important;
    white-space: nowrap !important;
    margin-bottom: 20px;
}

/* Actual section borders */

div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #e7ecd9 !important;
    border: 2px solid #b9c9b1 !important;
    border-left: 7px solid #08734c !important;
    border-radius: 15px !important;
    padding: 20px !important;
    margin-bottom: 12px !important;
    box-shadow: 0 4px 12px rgba(40, 60, 40, 0.06);
}

.section-heading {
    font-family: Georgia, serif !important;
    font-size: 1.75rem;
    font-weight: bold;
    color: #08734c !important;
    border-bottom: 2px solid #d4b45f;
    padding-bottom: 9px;
    margin-bottom: 15px;
}

/* Input fields */

div[data-testid="stNumberInput"] input,
div[data-testid="stTextInput"] input {
    background-color: #ffffff !important;
    color: #172c23 !important;
    border: 2px solid #c3d0bd !important;
    border-radius: 8px !important;
    min-height: 44px;
    font-size: 1rem !important;
    -webkit-text-fill-color: #172c23 !important;
}

/* Metrics */

div[data-testid="stMetric"] {
    background-color: #ffffff !important;
    border: 2px solid #c3d0bd !important;
    border-radius: 12px !important;
    padding: 17px !important;
}

div[data-testid="stMetricLabel"],
div[data-testid="stMetricLabel"] * {
    color: #526256 !important;
}

div[data-testid="stMetricValue"],
div[data-testid="stMetricValue"] * {
    color: #08734c !important;
}

/* Buttons */

div[data-testid="stButton"] button,
div[data-testid="stDownloadButton"] button {
    background-color: #08734c !important;
    color: white !important;
    border: 1px solid #075d3e !important;
    border-radius: 9px !important;
    font-weight: bold !important;
    min-height: 43px;
}

div[data-testid="stButton"] button *,
div[data-testid="stDownloadButton"] button * {
    color: white !important;
}

div[data-testid="stButton"] button:hover,
div[data-testid="stDownloadButton"] button:hover {
    background-color: #075d3e !important;
}

/* Sidebar */

[data-testid="stSidebar"] {
    background-color: #e7ecd9 !important;
    border-right: 2px solid #b9c9b1 !important;
}

[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] label {
    color: #26352d !important;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label {
    font-size: 1rem !important;
    font-weight: 600 !important;
}

/* Income progress */

.income-progress-card {
    background: #ffffff;
    border: 2px solid #c3d0bd;
    border-radius: 12px;
    padding: 17px;
    margin-top: 12px;
}

.progress-track {
    height: 19px;
    width: 100%;
    background: #e2e8df;
    border-radius: 20px;
    overflow: hidden;
    margin: 12px 0;
    border: 1px solid #c4d0c0;
}

.progress-fill {
    height: 100%;
    border-radius: 20px;
}

.progress-label {
    font-size: 1rem;
    font-weight: bold;
    color: #26352d;
}

.progress-detail {
    font-size: 0.95rem;
    color: #526256;
}

/* Alerts */

div[data-testid="stAlert"] {
    border-radius: 10px !important;
}

@media (max-width: 700px) {
    .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
    }

    h1 {
        font-size: 2rem !important;
    }

    .section-heading {
        font-size: 1.45rem;
    }
}
</style>
""", unsafe_allow_html=True)


# ---------------------------------
# BUDGET FUNCTIONS
# ---------------------------------

def save_income():
    st.session_state.saved_income = (
        st.session_state.income_input
    )


def save_expense(category):
    input_key = "input_expense_" + category
    saved_key = "saved_expense_" + category

    st.session_state[saved_key] = (
        st.session_state[input_key]
    )


def get_budget():

    income = float(st.session_state.saved_income)

    expenses = {}

    for category in categories:
        key = "saved_expense_" + category

        expenses[category] = float(
            st.session_state[key]
        )

    total_expenses = sum(expenses.values())
    remaining = income - total_expenses

    return income, expenses, total_expenses, remaining


# ---------------------------------
# SPENDING ALERTS
# SHORT PHRASES
# ---------------------------------

def get_spending_alerts(income, expenses, total_expenses, remaining):

    alerts = []

    if income <= 0:
        return ["Enter your monthly income to check your budget."]

    if total_expenses > income:
        alerts.append("Your expenses exceed your monthly income.")

    elif remaining < income * 0.10:
        alerts.append("Less than 10% of your income remains.")

    if expenses["Housing"] > income * 0.35:
        alerts.append("Housing is above 35% of your income.")

    if expenses["Food"] > income * 0.20:
        alerts.append("Food spending is above 20% of your income.")

    if expenses["Transportation"] > income * 0.15:
        alerts.append("Transportation is above 15% of your income.")

    if expenses["Entertainment"] > income * 0.15:
        alerts.append("Entertainment is above 15% of your income.")

    if expenses["Healthcare"] > income * 0.15:
        alerts.append("Healthcare is above 15% of your income.")

    if expenses["Apparel & Services"] > income * 0.08:
        alerts.append("Apparel spending is above 8% of your income.")

    if expenses["Insurance"] > income * 0.20:
        alerts.append("Insurance is above 20% of your income.")

    if expenses["Other"] > income * 0.10:
        alerts.append("Other spending is above 10% of your income.")

    if total_expenses > 0:
        largest = max(expenses, key=expenses.get)

        if expenses[largest] / total_expenses >= 0.40:
            alerts.append(
                largest + " accounts for at least 40% of your expenses."
            )

    if remaining >= 0 and remaining < 100:
        alerts.append("Your remaining balance is below $100.")

    if not alerts:
        alerts.append("Your budget is currently within the alert limits.")

    return list(dict.fromkeys(alerts))


# ---------------------------------
# BUDGETWISE RECOMMENDATIONS
# LONGER PHRASES
# ---------------------------------

def get_recommendations(income, expenses, total_expenses, remaining):

    recommendations = []

    if income <= 0:
        return [
            "Enter your monthly income first. Once you add your income and expenses, BudgetWise can identify spending patterns and suggest practical ways to improve your budget."
        ]

    if total_expenses == 0:
        return [
            "Start by entering your regular monthly expenses. Include housing, food, transportation, insurance, and other purchases. A complete budget will help you understand where your money goes and identify opportunities to save."
        ]

    savings_rate = remaining / income

    if total_expenses > income:

        recommendations.append(
            "Your expenses are currently greater than your income. Start by separating essential expenses from flexible spending. Review housing, food, transportation, subscriptions, and shopping purchases to find areas you could reduce. Your first goal should be bringing your monthly spending below your income."
        )

        recommendations.append(
            "Try setting weekly spending limits for flexible categories such as entertainment and other purchases. Checking your spending once a week can help you identify problems early instead of waiting until the end of the month."
        )

    elif savings_rate < 0.10:

        recommendations.append(
            "Your remaining balance is less than 10% of your income. Consider setting aside a small amount from each paycheck to build a financial cushion. Start with an amount that fits your budget, then increase it gradually as your spending becomes more manageable."
        )

        recommendations.append(
            "Review recurring charges such as subscriptions, memberships, and service plans. Canceling services you rarely use or finding less expensive alternatives could free up money without requiring major changes to your daily routine."
        )

    elif savings_rate < 0.20:

        recommendations.append(
            "You have money remaining after expenses, but you could strengthen your savings. Choose a consistent amount to save each month before spending the rest. Gradually increasing that amount can help you build savings without making your budget feel too restrictive."
        )

    else:

        recommendations.append(
            "You have a strong amount of income remaining after your listed expenses. Consider building an emergency fund that can cover unexpected bills, car repairs, or changes in income. A useful first milestone is saving enough to cover one month of essential expenses."
        )

        recommendations.append(
            "Consider scheduling an automatic transfer to savings after payday. Saving consistently before using the rest of your income can help you reach your financial goals more reliably."
        )

    if expenses["Housing"] > income * 0.35:

        recommendations.append(
            "Housing takes up more than 35% of your income. Review rent or mortgage payments, utilities, internet, and other household costs. If your housing payment cannot change, look for smaller savings through service providers, utility usage, or other household expenses."
        )

    elif expenses["Housing"] > income * 0.25:

        recommendations.append(
            "Housing is one of the largest parts of your budget. Keep track of rent or mortgage payments and utilities together so you can notice increases early. Planning for these costs can help prevent them from interfering with your savings goals."
        )

    if expenses["Food"] > income * 0.20:

        recommendations.append(
            "Food spending takes up more than 20% of your income. Try planning meals before grocery shopping, making a shopping list, and comparing prices between stores. Preparing meals at home and reducing food waste can help lower costs while still covering your food needs."
        )

    elif expenses["Food"] > income * 0.12:

        recommendations.append(
            "Consider setting a weekly grocery budget. Planning meals around food you already have, comparing unit prices, and avoiding unnecessary trips to the store can make food spending more predictable."
        )

    if expenses["Transportation"] > income * 0.15:

        recommendations.append(
            "Transportation is taking up a significant part of your income. Review vehicle payments, fuel, insurance, parking, and maintenance separately. Comparing insurance prices, combining errands, and keeping up with vehicle maintenance may help reduce transportation costs."
        )

    elif expenses["Transportation"] > income * 0.10:

        recommendations.append(
            "Keep track of transportation costs beyond fuel alone. Parking, tolls, insurance, and maintenance can add up throughout the year. Planning for these costs monthly can help prevent unexpected expenses."
        )

    if expenses["Entertainment"] > income * 0.15:

        recommendations.append(
            "Entertainment makes up a noticeable part of your spending. Review streaming subscriptions, gaming services, events, and other entertainment purchases. Keep the activities you enjoy most, but consider setting a monthly limit or replacing some paid activities with free alternatives."
        )

    if expenses["Apparel & Services"] > income * 0.08:

        recommendations.append(
            "Consider setting a monthly shopping allowance for clothing and apparel. Compare prices, look for discounts, and decide whether purchases are necessary before buying. Planning larger purchases ahead of time can help prevent them from disrupting your budget."
        )

    if expenses["Healthcare"] > income * 0.15:

        recommendations.append(
            "Healthcare costs are a large part of your budget. Review medical bills and insurance statements to understand which costs happen regularly. When appropriate, compare in-network providers, ask about payment plans, and check whether your insurance offers lower-cost options."
        )

    if expenses["Insurance"] > income * 0.20:

        recommendations.append(
            "Insurance takes up a significant portion of your income. Review the policies and contributions included in this category so you understand what each payment covers. Compare available options carefully, but avoid reducing important coverage without understanding the consequences."
        )

    if expenses["Other"] > income * 0.10:

        recommendations.append(
            "Your other spending category is relatively high. Try dividing it into smaller groups such as household purchases, gifts, personal items, and unexpected costs. This will make it easier to identify which expenses are increasing and where you might be able to save."
        )

    largest = max(expenses, key=expenses.get)

    if total_expenses > 0 and expenses[largest] / total_expenses >= 0.40:

        recommendations.append(
            largest + " represents at least 40% of your total expenses. Review the individual costs within this category and see whether any can be reduced, renegotiated, or planned differently. Even a small reduction in your largest category could make a noticeable difference to your monthly budget."
        )

    if not recommendations:

        recommendations.append(
            "Your current spending does not trigger any of BudgetWise's main budgeting guidelines. Continue tracking your expenses, review your budget each month, and keep working toward a savings goal so you can stay prepared for future costs."
        )

    return list(dict.fromkeys(recommendations))


# ---------------------------------
# PDF GENERATION
# ---------------------------------

def create_budget_pdf(
    income,
    expenses,
    total_expenses,
    remaining,
    month
):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=45,
        leftMargin=45,
        topMargin=45,
        bottomMargin=45
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "BudgetTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=25,
        textColor=colors.HexColor("#08734c"),
        alignment=TA_CENTER,
        spaceAfter=8
    )

    subtitle_style = ParagraphStyle(
        "BudgetSubtitle",
        parent=styles["Normal"],
        fontSize=11,
        textColor=colors.HexColor("#526256"),
        alignment=TA_CENTER,
        spaceAfter=20
    )

    heading_style = ParagraphStyle(
        "BudgetHeading",
        parent=styles["Heading2"],
        fontSize=15,
        textColor=colors.HexColor("#08734c"),
        spaceBefore=15,
        spaceAfter=10
    )

    story = []

    story.append(Paragraph("BudgetWise", title_style))
    story.append(
        Paragraph(
            "Monthly Budget Report | " + month,
            subtitle_style
        )
    )

    story.append(Paragraph("Budget Summary", heading_style))

    summary_data = [
        ["Monthly Income", "Total Expenses", "Remaining Balance"],
        [
            f"${income:,.2f}",
            f"${total_expenses:,.2f}",
            f"${remaining:,.2f}"
        ]
    ]

    summary_table = Table(
        summary_data,
        colWidths=[170, 170, 170]
    )

    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#08734c")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#e7ecd9")),
        ("TEXTCOLOR", (0, 1), (-1, 1), colors.HexColor("#26352d")),
        ("GRID", (0, 0), (-1, -1), 1, colors.HexColor("#b9c9b1")),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (-1, 1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 12),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 12)
    ]))

    story.append(summary_table)

    story.append(Paragraph("Expense Breakdown", heading_style))

    expense_data = [
        ["Category", "Monthly Amount"]
    ]

    for category in categories:
        expense_data.append([
            category,
            f"${expenses[category]:,.2f}"
        ])

    expense_data.append([
        "Total Expenses",
        f"${total_expenses:,.2f}"
    ])

    expense_table = Table(
        expense_data,
        colWidths=[340, 170]
    )

    expense_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#08734c")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("BACKGROUND", (0, 1), (-1, -2), colors.HexColor("#f5f6ef")),
        ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#e7ecd9")),
        ("TEXTCOLOR", (0, 1), (-1, -1), colors.HexColor("#26352d")),
        ("GRID", (0, 0), (-1, -1), 0.7, colors.HexColor("#b9c9b1")),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
        ("ALIGN", (1, 0), (1, -1), "RIGHT"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 9),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 9)
    ]))

    story.append(expense_table)
    story.append(Spacer(1, 20))

    story.append(
        Paragraph(
            "Generated by BudgetWise. National spending comparisons "
            "are general reference figures and are not spending limits.",
            styles["Normal"]
        )
    )

    document.build(story)

    pdf = buffer.getvalue()
    buffer.close()

    return pdf


# ---------------------------------
# CHARTS
# ---------------------------------

def create_spending_chart(expenses, remaining):

    names = []
    amounts = []

    for category in categories:
        if expenses[category] > 0:
            names.append(category)
            amounts.append(expenses[category])

    if remaining > 0:
        names.append("Remaining")
        amounts.append(remaining)

    if not amounts:
        return None

    chart_data = pd.DataFrame({
        "Category": names,
        "Amount": amounts
    })

    fig = px.pie(
        chart_data,
        names="Category",
        values="Amount",
        hole=0.58,
        color_discrete_sequence=[
            "#08734c",
            "#e9c66d",
            "#15949a",
            "#d96c45",
            "#315849",
            "#8a5db5",
            "#55b6d8",
            "#9a9d52",
            "#b0a28c"
        ]
    )

    fig.update_traces(
        textposition="inside",
        textinfo="percent",
        hovertemplate="<b>%{label}</b><br>$%{value:,.2f}<extra></extra>"
    )

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#26352d", size=13),
        title=dict(
            text="Where Your Money Goes",
            font=dict(color="#08734c", size=21)
        ),
        legend=dict(font=dict(color="#26352d", size=13)),
        margin=dict(l=5, r=5, t=55, b=5)
    )

    return fig


def create_comparison_chart(expenses):

    comparison_data = pd.DataFrame({
        "Category": categories,
        "Your Expenses": [
            expenses[category] for category in categories
        ],
        "National Average": [
            bls_monthly[category] for category in categories
        ]
    })

    chart_data = comparison_data.melt(
        id_vars="Category",
        var_name="Spending Type",
        value_name="Amount"
    )

    fig = px.bar(
        chart_data,
        x="Category",
        y="Amount",
        color="Spending Type",
        barmode="group",
        color_discrete_map={
            "Your Expenses": "#08734c",
            "National Average": "#e9c66d"
        },
        title="Your Expenses Compared to National Averages"
    )

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#26352d", size=13),
        title_font=dict(color="#08734c", size=20),
        xaxis_title="Expense Category",
        yaxis_title="Monthly Amount ($)",
        xaxis=dict(
            tickangle=-20,
            tickfont=dict(color="#26352d")
        ),
        yaxis=dict(
            tickfont=dict(color="#26352d"),
            gridcolor="#d5ddc6"
        ),
        legend_title_text="",
        margin=dict(l=15, r=15, t=60, b=80)
    )

    return fig


# ---------------------------------
# NAVIGATION
# ---------------------------------

st.sidebar.markdown(
    '<div class="sidebar-brand">💰 BudgetWise</div>',
    unsafe_allow_html=True
)

page = st.sidebar.radio(
    "Navigation",
    [
        "Budget Planner",
        "National Spending Comparison",
        "About BudgetWise"
    ],
    label_visibility="collapsed"
)

st.sidebar.divider()

st.sidebar.caption(
    "Plan your budget. Understand your spending. Reach your goals."
)


# ---------------------------------
# ABOUT PAGE
# ---------------------------------

if page == "About BudgetWise":

    st.title("💰 BudgetWise")

    st.markdown(
        '<p class="subtitle">A simple way to understand and manage your money.</p>',
        unsafe_allow_html=True
    )

    with st.container(border=True):

        st.markdown(
            '<div class="section-heading">About BudgetWise</div>',
            unsafe_allow_html=True
        )

        st.write(
            "BudgetWise is a personal budgeting application that helps "
            "users organize monthly income, track expenses, and understand "
            "their spending habits."
        )

        st.write(
            "Users can compare expenses with national averages, create "
            "savings goals, and receive separate spending alerts and "
            "recommendations based on the information they enter."
        )

    with st.container(border=True):

        st.markdown(
            '<div class="section-heading">Features</div>',
            unsafe_allow_html=True
        )

        st.markdown("""
        - Monthly income and expense tracking
        - Eight simple expense categories
        - Spending breakdown charts
        - National spending comparisons
        - Personalized budgeting recommendations
        - Separate spending alerts
        - Savings goal tracking
        - Monthly budget history
        - Downloadable PDF budget reports
        """)

    with st.container(border=True):

        st.markdown(
            '<div class="section-heading">Data Source</div>',
            unsafe_allow_html=True
        )

        st.write(
            "BudgetWise uses Consumer Expenditure information from "
            "the Bureau of Labor Statistics to calculate national "
            "monthly comparison averages."
        )

        st.markdown(
            "[View Bureau of Labor Statistics data](https://www.bls.gov/news.release/cesan.nr0.htm)"
        )

        st.info(
            "National averages are comparison figures, not required "
            "spending limits. Actual expenses vary by household size, "
            "location, and income."
        )


# ---------------------------------
# BUDGET PLANNER
# ---------------------------------

elif page == "Budget Planner":

    st.title("💰 BudgetWise")

    st.markdown(
        '<p class="subtitle">Plan your monthly budget, understand your expenses, and work toward your savings goals.</p>',
        unsafe_allow_html=True
    )

    # INCOME

    with st.container(border=True):

        st.markdown(
            '<div class="section-heading">Monthly Income</div>',
            unsafe_allow_html=True
        )

        st.number_input(
            "Enter your monthly income ($)",
            min_value=0.0,
            max_value=1000000.0,
            step=100.0,
            key="income_input",
            on_change=save_income
        )

    # EXPENSES

    with st.container(border=True):

        st.markdown(
            '<div class="section-heading">Monthly Expenses</div>',
            unsafe_allow_html=True
        )

        st.write(
            "Enter your monthly spending for each category."
        )

        expense_columns = st.columns(2)

        for index, category in enumerate(categories):

            with expense_columns[index % 2]:

                st.number_input(
                    category + " ($)",
                    min_value=0.0,
                    max_value=1000000.0,
                    step=10.0,
                    key="input_expense_" + category,
                    on_change=save_expense,
                    args=(category,)
                )

    income, expenses, total_expenses, remaining = get_budget()

    # RESET PHRASE CYCLES WHEN INPUTS CHANGE

    signature = (
        income,
        tuple(expenses[category] for category in categories)
    )

    if signature != st.session_state.budget_signature:

        st.session_state.budget_signature = signature
        st.session_state.alert_index = 0
        st.session_state.recommendation_index = 0

    alerts = get_spending_alerts(
        income,
        expenses,
        total_expenses,
        remaining
    )

    recommendations = get_recommendations(
        income,
        expenses,
        total_expenses,
        remaining
    )

    # SUMMARY

    with st.container(border=True):

        st.markdown(
            '<div class="section-heading">Budget Summary</div>',
            unsafe_allow_html=True
        )

        month_col, download_col = st.columns([2, 1])

        with month_col:
            st.text_input(
                "Budget month",
                key="budget_month"
            )

        with download_col:

            st.write("")

            pdf_file = create_budget_pdf(
                income,
                expenses,
                total_expenses,
                remaining,
                st.session_state.budget_month
            )

            st.download_button(
                "📄 Download Budget PDF",
                data=pdf_file,
                file_name="BudgetWise_Budget.pdf",
                mime="application/pdf",
                use_container_width=True
            )

        col1, col2, col3 = st.columns(3)

        col1.metric("Monthly Income", f"${income:,.2f}")
        col2.metric("Total Expenses", f"${total_expenses:,.2f}")
        col3.metric("Remaining Balance", f"${remaining:,.2f}")

        if income > 0:

            income_used = total_expenses / income
            percentage = income_used * 100
            bar_width = min(max(percentage, 0), 100)

            if percentage < 70:
                bar_color = "#08734c"
            elif percentage < 100:
                bar_color = "#d49b2a"
            else:
                bar_color = "#c64b3c"

            st.markdown(
                f"""
                <div class="income-progress-card">
                    <div class="progress-label">
                        Income Used: {percentage:.1f}%
                    </div>
                    <div class="progress-track">
                        <div class="progress-fill"
                             style="width:{bar_width}%;
                             background:{bar_color};">
                        </div>
                    </div>
                    <div class="progress-detail">
                        ${total_expenses:,.2f} spent out of
                        ${income:,.2f} monthly income
                    </div>
                    <div class="progress-detail">
                        ${remaining:,.2f} remaining
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

            if remaining < 0:
                st.error(
                    f"You are over budget by ${abs(remaining):,.2f}."
                )

        else:
            st.info("Enter your income to see your budget progress.")

        st.markdown("### Spending Breakdown")

        spending_chart = create_spending_chart(
            expenses,
            max(remaining, 0)
        )

        if spending_chart is not None:
            st.plotly_chart(
                spending_chart,
                use_container_width=True
            )
        else:
            st.info("Enter expenses to see your spending breakdown.")

    # SAVINGS GOAL

    with st.container(border=True):

        st.markdown(
            '<div class="section-heading">Savings Goal</div>',
            unsafe_allow_html=True
        )

        st.write(
            "Set a savings goal and track your progress."
        )

        savings_col1, savings_col2 = st.columns(2)

        with savings_col1:
            st.number_input(
                "Your savings goal ($)",
                min_value=0.0,
                max_value=1000000.0,
                step=100.0,
                key="savings_goal"
            )

        with savings_col2:
            st.number_input(
                "Amount already saved ($)",
                min_value=0.0,
                max_value=1000000.0,
                step=50.0,
                key="current_savings"
            )

        savings_goal = st.session_state.savings_goal
        current_savings = st.session_state.current_savings

        if savings_goal > 0:

            amount_needed = max(
                savings_goal - current_savings,
                0
            )

            progress = min(
                current_savings / savings_goal,
                1
            )

            st.progress(progress)

            st.write(
                f"${current_savings:,.2f} saved out of "
                f"${savings_goal:,.2f}"
            )

            if amount_needed == 0:

                st.success(
                    "Congratulations! You reached your savings goal."
                )

            else:

                st.write(
                    f"${amount_needed:,.2f} more needed to reach your goal."
                )

                st.number_input(
                    "Planned monthly savings ($)",
                    min_value=0.0,
                    max_value=1000000.0,
                    step=25.0,
                    key="monthly_savings"
                )

                monthly_savings = st.session_state.monthly_savings

                if monthly_savings > 0:

                    months = int(
                        (amount_needed + monthly_savings - 1)
                        // monthly_savings
                    )

                    st.caption(
                        f"At ${monthly_savings:,.2f} per month, "
                        f"you could reach your goal in approximately "
                        f"{months} month(s)."
                    )

        else:
            st.info("Enter a savings goal greater than $0.")

    # SPENDING ALERTS

    with st.container(border=True):

        st.markdown(
            '<div class="section-heading">Spending Alerts</div>',
            unsafe_allow_html=True
        )

        st.write(
            "Short notifications about areas of your budget that may need attention."
        )

        alert_index = (
            st.session_state.alert_index % len(alerts)
        )

        st.caption(
            f"Alert {alert_index + 1} of {len(alerts)}"
        )

        st.warning(
            alerts[alert_index],
            icon="⚠️"
        )

        if st.button(
            "Next Alert →",
            use_container_width=True,
            key="next_alert_button"
        ):

            st.session_state.alert_index = (
                st.session_state.alert_index + 1
            ) % len(alerts)

            st.rerun()

    # RECOMMENDATIONS

    with st.container(border=True):

        st.markdown(
            '<div class="section-heading">BudgetWise Recommendations</div>',
            unsafe_allow_html=True
        )

        st.write(
            "Practical suggestions based on your income and spending habits."
        )

        recommendation_index = (
            st.session_state.recommendation_index
            % len(recommendations)
        )

        st.caption(
            f"Recommendation {recommendation_index + 1} "
            f"of {len(recommendations)}"
        )

        st.info(
            "💡 " + recommendations[recommendation_index]
        )

        if st.button(
            "Next Recommendation →",
            use_container_width=True,
            key="next_recommendation_button"
        ):

            st.session_state.recommendation_index = (
                st.session_state.recommendation_index + 1
            ) % len(recommendations)

            st.rerun()

    # MONTHLY HISTORY

    with st.container(border=True):

        st.markdown(
            '<div class="section-heading">Monthly Budget History</div>',
            unsafe_allow_html=True
        )

        st.write(
            "Save your current budget to compare it with other months."
        )

        if st.button(
            "Save This Month's Budget",
            key="save_month_button"
        ):

            snapshot = {
                "Month": st.session_state.budget_month,
                "Income": income,
                "Expenses": total_expenses,
                "Remaining": remaining
            }

            existing_index = None

            for index, item in enumerate(
                st.session_state.budget_history
            ):

                if item["Month"] == snapshot["Month"]:
                    existing_index = index
                    break

            if existing_index is not None:
                st.session_state.budget_history[existing_index] = snapshot
                st.success("Your saved budget was updated.")

            else:
                st.session_state.budget_history.append(snapshot)
                st.success("Your budget was saved.")

        if st.session_state.budget_history:

            history_df = pd.DataFrame(
                st.session_state.budget_history
            )

            st.dataframe(
                history_df.style.format({
                    "Income": "${:,.2f}",
                    "Expenses": "${:,.2f}",
                    "Remaining": "${:,.2f}"
                }),
                use_container_width=True,
                hide_index=True
            )

            history_chart_data = history_df.melt(
                id_vars="Month",
                value_vars=["Income", "Expenses", "Remaining"],
                var_name="Budget Type",
                value_name="Amount"
            )

            history_chart = px.bar(
                history_chart_data,
                x="Month",
                y="Amount",
                color="Budget Type",
                barmode="group",
                title="Monthly Budget Comparison",
                color_discrete_map={
                    "Income": "#08734c",
                    "Expenses": "#d96c45",
                    "Remaining": "#e9c66d"
                }
            )

            history_chart.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#26352d"),
                title_font=dict(color="#08734c"),
                yaxis_title="Amount ($)",
                legend_title_text=""
            )

            st.plotly_chart(
                history_chart,
                use_container_width=True
            )

        else:

            st.info(
                "Your saved budgets will appear here after you save a month."
            )

        st.caption(
            "Monthly history is kept during your current browser session. "
            "Download your PDF budget to keep a copy of your current budget."
        )


# ---------------------------------
# NATIONAL SPENDING COMPARISON
# ---------------------------------

elif page == "National Spending Comparison":

    st.title("National Spending Comparison")

    st.markdown(
        '<p class="subtitle">Compare your monthly expenses with national consumer spending averages.</p>',
        unsafe_allow_html=True
    )

    income, expenses, total_expenses, remaining = get_budget()

    with st.container(border=True):

        st.markdown(
            '<div class="section-heading">Your Spending Compared to National Averages</div>',
            unsafe_allow_html=True
        )

        st.write(
            "This chart compares your entered expenses with estimated "
            "monthly national averages from the Bureau of Labor Statistics."
        )

        comparison_chart = create_comparison_chart(expenses)

        st.plotly_chart(
            comparison_chart,
            use_container_width=True
        )

    with st.container(border=True):

        st.markdown(
            '<div class="section-heading">Expense Comparison Details</div>',
            unsafe_allow_html=True
        )

        comparison_table = pd.DataFrame({
            "Category": categories,
            "Your Expenses": [
                expenses[category] for category in categories
            ],
            "National Monthly Average": [
                bls_monthly[category] for category in categories
            ]
        })

        comparison_table["Difference"] = (
            comparison_table["Your Expenses"]
            - comparison_table["National Monthly Average"]
        )

        st.dataframe(
            comparison_table.style.format({
                "Your Expenses": "${:,.2f}",
                "National Monthly Average": "${:,.2f}",
                "Difference": "${:,.2f}"
            }),
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            "A positive difference means your spending is higher than "
            "the national average. A negative difference means it is lower."
        )

    with st.container(border=True):

        st.markdown(
            '<div class="section-heading">About the Data</div>',
            unsafe_allow_html=True
        )

        st.write(
            "The national monthly averages are calculated by dividing "
            "annual Bureau of Labor Statistics Consumer Expenditure "
            "figures by 12. The Other category combines several smaller "
            "BLS categories."
        )

        st.info(
            "National averages are general comparison figures, not "
            "required spending limits. Actual expenses vary by household "
            "size, location, and income."
        )

        st.markdown(
            "[Source: Bureau of Labor Statistics](https://www.bls.gov/news.release/cesan.nr0.htm)"
        )
