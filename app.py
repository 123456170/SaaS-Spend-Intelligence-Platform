import streamlit as st
import pandas as pd
import json
from datetime import datetime

st.set_page_config(
    page_title="SaaS Spend Intelligence Platform",
    page_icon="💰",
    layout="wide"
)

st.title("💰 SaaS Spend Intelligence Platform")
st.markdown(
    "Discover SaaS waste, zombie licenses, duplicate tools, and savings opportunities."
)

st.sidebar.header("Upload Data")

inventory_file = st.sidebar.file_uploader(
    "Upload SaaS Inventory CSV",
    type=["csv"]
)

usage_file = st.sidebar.file_uploader(
    "Upload Usage Data CSV",
    type=["csv"]
)

headcount = st.sidebar.number_input(
    "Company Headcount",
    min_value=1,
    value=500
)

sample_inventory = pd.DataFrame({
    "tool": ["Slack", "Zoom", "Asana", "Jira", "Notion"],
    "category": ["Communication", "Communication", "Project Management", "Project Management", "Knowledge Base"],
    "monthly_cost": [1200, 800, 900, 1500, 700],
    "licensed_users": [500, 500, 150, 120, 300],
    "renewal_date": [
        "2026-08-15",
        "2026-09-01",
        "2026-12-01",
        "2026-07-20",
        "2026-08-30"
    ]
})

sample_usage = pd.DataFrame({
    "tool": ["Slack", "Zoom", "Asana", "Jira", "Notion"],
    "active_users": [450, 220, 45, 100, 60],
    "last_login_days": [1, 5, 90, 2, 75]
})

if inventory_file:
    inventory_df = pd.read_csv(inventory_file)
else:
    inventory_df = sample_inventory

if usage_file:
    usage_df = pd.read_csv(usage_file)
else:
    usage_df = sample_usage

st.subheader("Inventory Data")
st.dataframe(inventory_df)

st.subheader("Usage Data")
st.dataframe(usage_df)

df = inventory_df.merge(usage_df, on="tool", how="left")

df["utilization_percent"] = (
    df["active_users"] /
    df["licensed_users"]
) * 100

df["annual_cost"] = df["monthly_cost"] * 12

df["zombie_license"] = df["last_login_days"] > 60

df["annual_waste"] = df.apply(
    lambda x: x["annual_cost"] if x["zombie_license"] else 0,
    axis=1
)

st.header("📊 Usage Efficiency")

st.dataframe(
    df[
        [
            "tool",
            "licensed_users",
            "active_users",
            "utilization_percent"
        ]
    ]
)

low_utilization = df[df["utilization_percent"] < 50]

st.header("⚠️ Low Utilization Tools")

if len(low_utilization):
    st.dataframe(low_utilization)
else:
    st.success("No low-utilization tools detected.")

st.header("🧟 Zombie Licenses")

zombies = df[df["zombie_license"]]

if len(zombies):
    st.dataframe(
        zombies[
            [
                "tool",
                "monthly_cost",
                "last_login_days",
                "annual_waste"
            ]
        ]
    )
else:
    st.success("No zombie licenses detected.")

st.header("🔄 Duplicate Tool Detection")

duplicates = []

for category, group in df.groupby("category"):
    if len(group) > 1:
        keep_tool = group.sort_values(
            "utilization_percent",
            ascending=False
        ).iloc[0]

        remove_tools = group[
            group["tool"] != keep_tool["tool"]
        ]

        savings = remove_tools["annual_cost"].sum()

        duplicates.append({
            "category": category,
            "keep": keep_tool["tool"],
            "remove": list(remove_tools["tool"]),
            "annual_savings": float(savings)
        })

if duplicates:
    st.json(duplicates)
else:
    st.info("No duplicate categories found.")

st.header("💵 ROI Assessment")

roi_report = []

for _, row in df.iterrows():

    if row["monthly_cost"] > 500:

        if row["utilization_percent"] >= 70:
            roi = "High"

        elif row["utilization_percent"] >= 50:
            roi = "Medium"

        else:
            roi = "Low"

        roi_report.append({
            "tool": row["tool"],
            "monthly_cost": row["monthly_cost"],
            "utilization": round(
                row["utilization_percent"],
                2
            ),
            "roi": roi
        })

st.json(roi_report)

st.header("📅 Contract Renewal Alerts")

today = datetime.today()

renewals = []

for _, row in df.iterrows():

    renewal = pd.to_datetime(
        row["renewal_date"]
    )

    days = (renewal - today).days

    if days <= 90:
        renewals.append({
            "tool": row["tool"],
            "renewal_date": str(
                renewal.date()
            ),
            "days_remaining": days
        })

st.json(renewals)

st.header("🛣️ Consolidation Roadmap")

roadmap = []

for _, row in low_utilization.iterrows():

    roadmap.append({
        "action": "Review / Reduce Licenses",
        "tool": row["tool"],
        "annual_savings": float(
            row["annual_cost"] * 0.5
        ),
        "migration_complexity": "Easy"
    })

for item in duplicates:

    roadmap.append({
        "action": "Consolidate Vendors",
        "tool": ", ".join(item["remove"]),
        "annual_savings": item["annual_savings"],
        "migration_complexity": "Medium"
    })

st.json(roadmap)

total_savings = (
    sum(
        item["annual_savings"]
        for item in roadmap
    )
)

st.header("🏆 Total Savings Potential")

st.metric(
    "Annual Savings",
    f"${total_savings:,.0f}"
)

report = {
    "company_size": headcount,
    "saas_inventory": df.to_dict(
        orient="records"
    ),
    "zombie_licenses": zombies.to_dict(
        orient="records"
    ),
    "duplicate_tool_map": duplicates,
    "roi_assessment": roi_report,
    "consolidation_roadmap": roadmap,
    "renewal_alerts": renewals,
    "total_savings_potential": total_savings
}

st.header("📄 JSON Report")

st.json(report)

json_report = json.dumps(
    report,
    indent=2,
    default=str
)

st.download_button(
    "Download JSON Report",
    json_report,
    file_name="saas_spend_report.json",
    mime="application/json"
)