"""
app.py — Local Food Wastage Management System
Run: streamlit run app.py
"""

import sqlite3
import os
import pandas as pd
import streamlit as st
import plotly.express as px
from datetime import date

from queries import QUERIES

# ─── Config ──────────────────────────────────────────────────────────────────
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "food_waste.db")

st.set_page_config(
    page_title="Food Waste Management",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
    /* Main palette */
    :root {
        --green:  #2D6A4F;
        --mint:   #52B788;
        --cream:  #F8F4EF;
        --amber:  #E76F51;
        --text:   #1B2D24;
    }
    .block-container { padding-top: 1.5rem; }
    h1 { color: #2D6A4F; font-size: 2rem !important; }
    h2, h3 { color: #2D6A4F; }
    .metric-card {
        background: white;
        border-left: 4px solid #52B788;
        border-radius: 8px;
        padding: 1rem 1.2rem;
        box-shadow: 0 1px 6px rgba(0,0,0,0.07);
        margin-bottom: 0.5rem;
    }
    .metric-card .val { font-size: 2rem; font-weight: 700; color: #2D6A4F; }
    .metric-card .lbl { font-size: 0.82rem; color: #888; text-transform: uppercase; letter-spacing: .05em; }
    .status-completed { color: #2D6A4F; font-weight: 600; }
    .status-pending   { color: #E9C46A; font-weight: 600; }
    .status-cancelled { color: #E76F51; font-weight: 600; }
    div[data-testid="stSidebarNav"] { padding-top: 1rem; }
    .section-tag {
        display: inline-block;
        background: #EAF5EE;
        color: #2D6A4F;
        border-radius: 4px;
        padding: 2px 8px;
        font-size: 0.75rem;
        font-weight: 600;
        margin-bottom: 4px;
    }
</style>
""", unsafe_allow_html=True)

# ─── DB helpers ───────────────────────────────────────────────────────────────
@st.cache_resource
def get_conn():
    if not os.path.exists(DB_PATH):
        st.error("Database not found. Run `python setup_db.py` first.", icon="⚠️")
        st.stop()
    return sqlite3.connect(DB_PATH, check_same_thread=False)

def run_query(sql, params=None):
    conn = get_conn()
    try:
        return pd.read_sql_query(sql, conn, params=params or {})
    except Exception as e:
        st.error(f"Query error: {e}")
        return pd.DataFrame()

def run_write(sql, params=None):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(sql, params or [])
    conn.commit()

# ─── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.image("https://img.icons8.com/color/96/salad.png", width=64)
    st.title("🌱 FoodShare")
    st.caption("Local Food Wastage Management")
    st.divider()
    page = st.radio(
        "Navigate",
        ["📊 Dashboard", "📈 EDA & Visualizations", "🔍 SQL Queries", "🥗 Food Listings",
         "📋 Claims", "🏢 Providers", "👥 Receivers", "✏️ CRUD Operations",
         "💡 Insights & Recommendations"],
        label_visibility="collapsed"
    )

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE: DASHBOARD
# ═══════════════════════════════════════════════════════════════════════════════
if page == "📊 Dashboard":
    st.title("🌱 Food Waste Management Dashboard")
    st.caption("Real-time overview of food donations, claims, and distribution.")

    # KPI row
    kpi = run_query("""
        SELECT
            (SELECT COUNT(*) FROM providers)    AS providers,
            (SELECT COUNT(*) FROM receivers)    AS receivers,
            (SELECT COUNT(*) FROM food_listings) AS listings,
            (SELECT SUM(Quantity) FROM food_listings) AS total_qty,
            (SELECT COUNT(*) FROM claims)       AS claims,
            (SELECT COUNT(*) FROM claims WHERE Status='Completed') AS completed
    """)
    if not kpi.empty:
        r = kpi.iloc[0]
        c1, c2, c3, c4, c5, c6 = st.columns(6)
        for col, val, lbl in zip(
            [c1, c2, c3, c4, c5, c6],
            [r.providers, r.receivers, r.listings,
             f"{int(r.total_qty):,}", r.claims, r.completed],
            ["Providers", "Receivers", "Food Listings",
             "Total Quantity", "Total Claims", "Completed Claims"]
        ):
            col.markdown(f"""
            <div class="metric-card">
                <div class="val">{val}</div>
                <div class="lbl">{lbl}</div>
            </div>""", unsafe_allow_html=True)

    st.divider()

    col1, col2 = st.columns(2)

    # Chart 1 – Claim status
    with col1:
        st.subheader("Claim Status Distribution")
        df = run_query("SELECT Status, COUNT(*) AS Count FROM claims GROUP BY Status")
        if not df.empty:
            fig = px.pie(df, names="Status", values="Count",
                         color_discrete_sequence=["#52B788","#E9C46A","#E76F51"],
                         hole=0.4)
            fig.update_layout(margin=dict(t=20,b=0,l=0,r=0), height=280)
            st.plotly_chart(fig, use_container_width=True)

    # Chart 2 – Top cities
    with col2:
        st.subheader("Top 10 Cities by Food Listings")
        df = run_query("""
            SELECT Location, COUNT(*) AS Listings
            FROM food_listings GROUP BY Location
            ORDER BY Listings DESC LIMIT 10
        """)
        if not df.empty:
            fig = px.bar(df, x="Listings", y="Location", orientation="h",
                         color="Listings", color_continuous_scale="Greens")
            fig.update_layout(margin=dict(t=10,b=0,l=0,r=0), height=280,
                              yaxis=dict(autorange="reversed"),
                              coloraxis_showscale=False)
            st.plotly_chart(fig, use_container_width=True)

    col3, col4 = st.columns(2)

    # Chart 3 – Meal type
    with col3:
        st.subheader("Claims by Meal Type")
        df = run_query("""
            SELECT fl.Meal_Type, COUNT(c.Claim_ID) AS Claims
            FROM food_listings fl JOIN claims c ON fl.Food_ID = c.Food_ID
            GROUP BY fl.Meal_Type ORDER BY Claims DESC
        """)
        if not df.empty:
            fig = px.bar(df, x="Meal_Type", y="Claims",
                         color="Meal_Type",
                         color_discrete_sequence=px.colors.qualitative.Safe)
            fig.update_layout(margin=dict(t=10,b=0), height=280,
                              showlegend=False)
            st.plotly_chart(fig, use_container_width=True)

    # Chart 4 – Food type
    with col4:
        st.subheader("Food Type Breakdown")
        df = run_query("""
            SELECT Food_Type, SUM(Quantity) AS Qty
            FROM food_listings GROUP BY Food_Type
        """)
        if not df.empty:
            fig = px.pie(df, names="Food_Type", values="Qty",
                         color_discrete_sequence=["#52B788","#95D5B2","#E76F51"],
                         hole=0.35)
            fig.update_layout(margin=dict(t=10,b=0,l=0,r=0), height=280)
            st.plotly_chart(fig, use_container_width=True)

    # Recent claims table
    st.subheader("Recent Claims")
    df = run_query("""
        SELECT c.Claim_ID, fl.Food_Name, r.Name AS Receiver,
               c.Status, c.Timestamp
        FROM claims c
        JOIN food_listings fl ON c.Food_ID = fl.Food_ID
        JOIN receivers r      ON c.Receiver_ID = r.Receiver_ID
        ORDER BY c.Claim_ID DESC LIMIT 10
    """)
    st.dataframe(df, use_container_width=True, hide_index=True)


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE: EDA & VISUALIZATIONS
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "📈 EDA & Visualizations":
    st.title("📈 EDA & Visualizations")
    st.caption("Exploratory Data Analysis — Univariate, Bivariate, and Multivariate charts.")

    tab1, tab2, tab3, tab4 = st.tabs(["🔹 Univariate", "🔸 Bivariate", "🔺 Multivariate", "🕳️ Null Value Analysis"])

    # ── UNIVARIATE ────────────────────────────────────────────────────────────
    with tab1:
        st.subheader("Univariate Analysis")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**Provider Type Distribution**")
            df = run_query("SELECT Type, COUNT(*) AS Count FROM providers GROUP BY Type ORDER BY Count DESC")
            if not df.empty:
                fig = px.bar(df, x="Type", y="Count", color="Type",
                             color_discrete_sequence=px.colors.qualitative.Safe)
                fig.update_layout(height=300, showlegend=False, margin=dict(t=10,b=0))
                st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.markdown("**Receiver Type Distribution**")
            df = run_query("SELECT Type, COUNT(*) AS Count FROM receivers GROUP BY Type ORDER BY Count DESC")
            if not df.empty:
                fig = px.pie(df, names="Type", values="Count", hole=0.4,
                             color_discrete_sequence=px.colors.qualitative.Pastel)
                fig.update_layout(height=300, margin=dict(t=10,b=0))
                st.plotly_chart(fig, use_container_width=True)

        col3, col4 = st.columns(2)

        with col3:
            st.markdown("**Food Type Distribution**")
            df = run_query("SELECT Food_Type, COUNT(*) AS Count FROM food_listings GROUP BY Food_Type ORDER BY Count DESC")
            if not df.empty:
                fig = px.pie(df, names="Food_Type", values="Count", hole=0.35,
                             color_discrete_sequence=["#52B788","#95D5B2","#E76F51"])
                fig.update_layout(height=300, margin=dict(t=10,b=0))
                st.plotly_chart(fig, use_container_width=True)

        with col4:
            st.markdown("**Meal Type Distribution**")
            df = run_query("SELECT Meal_Type, COUNT(*) AS Count FROM food_listings GROUP BY Meal_Type ORDER BY Count DESC")
            if not df.empty:
                fig = px.bar(df, x="Meal_Type", y="Count", color="Meal_Type",
                             color_discrete_sequence=px.colors.qualitative.Bold)
                fig.update_layout(height=300, showlegend=False, margin=dict(t=10,b=0))
                st.plotly_chart(fig, use_container_width=True)

    # ── BIVARIATE ─────────────────────────────────────────────────────────────
    with tab2:
        st.subheader("Bivariate Analysis")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**City vs Food Listings**")
            df = run_query("""
                SELECT Location AS City, COUNT(*) AS Listings
                FROM food_listings GROUP BY Location ORDER BY Listings DESC LIMIT 12
            """)
            if not df.empty:
                fig = px.bar(df, x="Listings", y="City", orientation="h",
                             color="Listings", color_continuous_scale="Greens")
                fig.update_layout(height=350, yaxis=dict(autorange="reversed"),
                                  coloraxis_showscale=False, margin=dict(t=10,b=0))
                st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.markdown("**Provider Type vs Quantity**")
            df = run_query("SELECT Provider_Type, SUM(Quantity) AS Total_Qty FROM food_listings GROUP BY Provider_Type ORDER BY Total_Qty DESC")
            if not df.empty:
                fig = px.bar(df, x="Provider_Type", y="Total_Qty", color="Provider_Type",
                             color_discrete_sequence=px.colors.qualitative.Safe)
                fig.update_layout(height=350, showlegend=False, margin=dict(t=10,b=0))
                st.plotly_chart(fig, use_container_width=True)

        col3, col4 = st.columns(2)

        with col3:
            st.markdown("**Food Type vs Quantity**")
            df = run_query("SELECT Food_Type, SUM(Quantity) AS Total_Qty FROM food_listings GROUP BY Food_Type ORDER BY Total_Qty DESC")
            if not df.empty:
                fig = px.bar(df, x="Food_Type", y="Total_Qty", color="Food_Type",
                             color_discrete_sequence=["#52B788","#E9C46A","#E76F51"])
                fig.update_layout(height=350, showlegend=False, margin=dict(t=10,b=0))
                st.plotly_chart(fig, use_container_width=True)

        with col4:
            st.markdown("**Meal Type vs Quantity**")
            df = run_query("SELECT Meal_Type, SUM(Quantity) AS Total_Qty FROM food_listings GROUP BY Meal_Type ORDER BY Total_Qty DESC")
            if not df.empty:
                fig = px.bar(df, x="Meal_Type", y="Total_Qty", color="Meal_Type",
                             color_discrete_sequence=px.colors.qualitative.Bold)
                fig.update_layout(height=350, showlegend=False, margin=dict(t=10,b=0))
                st.plotly_chart(fig, use_container_width=True)

    # ── MULTIVARIATE ──────────────────────────────────────────────────────────
    with tab3:
        st.subheader("Multivariate Analysis")

        # Chart 1 – City + Provider Type + Quantity
        st.markdown("**City × Provider Type × Quantity**")
        df = run_query("""
            SELECT Location AS City, Provider_Type, SUM(Quantity) AS Total_Qty
            FROM food_listings
            GROUP BY Location, Provider_Type
            ORDER BY Total_Qty DESC
            LIMIT 60
        """)
        if not df.empty:
            fig = px.bar(df, x="City", y="Total_Qty", color="Provider_Type",
                         barmode="stack",
                         color_discrete_sequence=px.colors.qualitative.Safe,
                         labels={"Total_Qty": "Total Quantity"})
            fig.update_layout(height=380, margin=dict(t=10,b=0),
                              xaxis_tickangle=-40, legend_title="Provider Type")
            st.plotly_chart(fig, use_container_width=True)

        st.divider()

        col1, col2 = st.columns(2)

        # Chart 2 – Food Type + Meal Type + Quantity
        with col1:
            st.markdown("**Food Type × Meal Type × Quantity**")
            df = run_query("""
                SELECT Food_Type, Meal_Type, SUM(Quantity) AS Total_Qty
                FROM food_listings
                GROUP BY Food_Type, Meal_Type
                ORDER BY Total_Qty DESC
            """)
            if not df.empty:
                fig = px.bar(df, x="Meal_Type", y="Total_Qty", color="Food_Type",
                             barmode="group",
                             color_discrete_sequence=["#52B788","#E9C46A","#E76F51"],
                             labels={"Total_Qty": "Total Quantity"})
                fig.update_layout(height=350, margin=dict(t=10,b=0), legend_title="Food Type")
                st.plotly_chart(fig, use_container_width=True)

        # Chart 3 – Provider + Claims + Quantity (bubble)
        with col2:
            st.markdown("**Provider × Claims × Quantity Donated**")
            df = run_query("""
                SELECT p.Name AS Provider, p.Type,
                       COUNT(c.Claim_ID) AS Total_Claims,
                       SUM(fl.Quantity) AS Total_Qty
                FROM providers p
                JOIN food_listings fl ON p.Provider_ID = fl.Provider_ID
                LEFT JOIN claims c ON fl.Food_ID = c.Food_ID
                GROUP BY p.Provider_ID
                ORDER BY Total_Claims DESC
                LIMIT 20
            """)
            if not df.empty:
                fig = px.scatter(df, x="Total_Qty", y="Total_Claims",
                                 color="Type", size="Total_Qty",
                                 hover_name="Provider",
                                 color_discrete_sequence=px.colors.qualitative.Safe,
                                 labels={"Total_Qty": "Quantity Donated", "Total_Claims": "Claims"},
                                 size_max=30)
                fig.update_layout(height=350, margin=dict(t=10,b=0), legend_title="Provider Type")
                st.plotly_chart(fig, use_container_width=True)

        st.divider()

        # Chart 4 – Receiver + Claims + Quantity (bubble)
        st.markdown("**Receiver × Claims × Avg Quantity Claimed**")
        df = run_query("""
            SELECT r.Name AS Receiver, r.Type,
                   COUNT(c.Claim_ID) AS Total_Claims,
                   ROUND(AVG(fl.Quantity), 1) AS Avg_Qty
            FROM receivers r
            JOIN claims c ON r.Receiver_ID = c.Receiver_ID
            JOIN food_listings fl ON c.Food_ID = fl.Food_ID
            GROUP BY r.Receiver_ID
            ORDER BY Total_Claims DESC
            LIMIT 20
        """)
        if not df.empty:
            fig = px.scatter(df, x="Total_Claims", y="Avg_Qty",
                             color="Type", size="Total_Claims",
                             hover_name="Receiver",
                             color_discrete_sequence=px.colors.qualitative.Pastel,
                             labels={"Total_Claims": "Total Claims", "Avg_Qty": "Avg Quantity Claimed"},
                             size_max=30)
            fig.update_layout(height=380, margin=dict(t=10,b=0), legend_title="Receiver Type")
            st.plotly_chart(fig, use_container_width=True)

    # ── NULL VALUE ANALYSIS ───────────────────────────────────────────────────
    with tab4:
        st.subheader("Null Value Analysis")
        st.caption("Missing data check across all 4 datasets, with likely reasons.")

        null_reasons = {
            "providers":     {"Contact": "Provider forgot to enter details.",
                               "Address": "Provider forgot to enter details."},
            "receivers":     {"Contact": "Receiver may not want to share contact."},
            "food_listings": {"Expiry_Date": "Food information not entered properly.",
                               "Quantity": "Food information not entered properly."},
            "claims":        {"Status": "Claim process incomplete.",
                               "Timestamp": "Claim process incomplete."},
        }

        for table, reasons in null_reasons.items():
            df_table = run_query(f"SELECT * FROM {table}")
            null_counts = df_table.isnull().sum()
            null_counts = null_counts[null_counts > 0]

            st.markdown(f"**{table.replace('_', ' ').title()}**")
            if null_counts.empty:
                st.success("No missing values found in this table.")
            else:
                rows = []
                for col, cnt in null_counts.items():
                    pct = round(cnt * 100.0 / len(df_table), 2)
                    reason = reasons.get(col, "Reason not documented.")
                    rows.append({"Column": col, "Missing Count": int(cnt),
                                 "Missing %": pct, "Likely Reason": reason})
                st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
            st.divider()


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE: SQL QUERIES
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "🔍 SQL Queries":
    st.title("🔍 SQL Queries & Analysis")
    st.caption("All 15 analytical queries from the project specification.")

    sections = list(dict.fromkeys(q["section"] for q in QUERIES))
    sel_section = st.selectbox("Filter by section", ["All"] + sections)

    shown = QUERIES if sel_section == "All" else [q for q in QUERIES if q["section"] == sel_section]

    for q in shown:
        with st.expander(f"Q{q['id']}. {q['title']}"):
            st.markdown(f'<span class="section-tag">{q["section"]}</span>', unsafe_allow_html=True)

            # Q3 needs a city param
            if q["id"] == 3:
                cities = run_query("SELECT DISTINCT City FROM providers ORDER BY City")["City"].tolist()
                city = st.selectbox("Select City", cities, key=f"city_{q['id']}")
                df = run_query(q["sql"], {"city": city})
            else:
                df = run_query(q["sql"])

            st.code(q["sql"].strip(), language="sql")

            if not df.empty:
                st.dataframe(df, use_container_width=True, hide_index=True)

                # Auto-chart for select queries
                if q["id"] in [1, 2, 6, 7, 8, 10, 12, 13]:
                    num_cols = df.select_dtypes("number").columns.tolist()
                    cat_cols = df.select_dtypes(exclude="number").columns.tolist()
                    if num_cols and cat_cols:
                        fig = px.bar(df.head(15), x=cat_cols[0], y=num_cols[0],
                                     color_discrete_sequence=["#52B788"])
                        fig.update_layout(height=300, margin=dict(t=10,b=0))
                        st.plotly_chart(fig, use_container_width=True)
                elif q["id"] == 15:
                    fig = px.pie(df, names="Food_Type", values="Total_Quantity",
                                 color_discrete_sequence=["#52B788","#95D5B2","#E76F51"])
                    fig.update_layout(height=300, margin=dict(t=10,b=0))
                    st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No data returned.")


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE: FOOD LISTINGS
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "🥗 Food Listings":
    st.title("🥗 Food Listings")

    df_all = run_query("SELECT * FROM food_listings")

    with st.expander("🔽 Filters", expanded=True):
        c1, c2, c3, c4 = st.columns(4)
        cities     = ["All"] + sorted(df_all["Location"].dropna().unique().tolist())
        providers  = ["All"] + sorted(df_all["Provider_Type"].dropna().unique().tolist())
        food_types = ["All"] + sorted(df_all["Food_Type"].dropna().unique().tolist())
        meal_types = ["All"] + sorted(df_all["Meal_Type"].dropna().unique().tolist())

        sel_city  = c1.selectbox("City",          cities)
        sel_ptype = c2.selectbox("Provider Type", providers)
        sel_ftype = c3.selectbox("Food Type",     food_types)
        sel_mtype = c4.selectbox("Meal Type",     meal_types)
        search    = st.text_input("Search food name", "")

    df = df_all.copy()
    if sel_city  != "All": df = df[df["Location"]     == sel_city]
    if sel_ptype != "All": df = df[df["Provider_Type"] == sel_ptype]
    if sel_ftype != "All": df = df[df["Food_Type"]     == sel_ftype]
    if sel_mtype != "All": df = df[df["Meal_Type"]     == sel_mtype]
    if search:             df = df[df["Food_Name"].str.contains(search, case=False, na=False)]

    st.caption(f"Showing {len(df)} listings")
    st.dataframe(df, use_container_width=True, hide_index=True)


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE: CLAIMS
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "📋 Claims":
    st.title("📋 Claims Tracker")

    df_all = run_query("""
        SELECT c.Claim_ID, fl.Food_Name, fl.Food_Type, fl.Meal_Type,
               fl.Location, r.Name AS Receiver, r.Type AS Receiver_Type,
               c.Status, c.Timestamp
        FROM claims c
        JOIN food_listings fl ON c.Food_ID = fl.Food_ID
        JOIN receivers r      ON c.Receiver_ID = r.Receiver_ID
    """)

    with st.expander("🔽 Filters", expanded=True):
        c1, c2 = st.columns(2)
        statuses = ["All"] + sorted(df_all["Status"].dropna().unique().tolist())
        cities   = ["All"] + sorted(df_all["Location"].dropna().unique().tolist())
        sel_status = c1.selectbox("Status", statuses)
        sel_city   = c2.selectbox("City",   cities)

    df = df_all.copy()
    if sel_status != "All": df = df[df["Status"]   == sel_status]
    if sel_city   != "All": df = df[df["Location"] == sel_city]

    # Summary
    c1, c2, c3 = st.columns(3)
    c1.metric("Total",     len(df))
    c2.metric("Completed", len(df[df["Status"] == "Completed"]))
    c3.metric("Pending",   len(df[df["Status"] == "Pending"]))

    st.dataframe(df, use_container_width=True, hide_index=True)


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE: PROVIDERS
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "🏢 Providers":
    st.title("🏢 Food Providers")

    df_all = run_query("SELECT * FROM providers")

    with st.expander("🔽 Filters", expanded=True):
        c1, c2 = st.columns(2)
        cities = ["All"] + sorted(df_all["City"].dropna().unique().tolist())
        types  = ["All"] + sorted(df_all["Type"].dropna().unique().tolist())
        sel_city = c1.selectbox("City", cities)
        sel_type = c2.selectbox("Type", types)
        search   = st.text_input("Search by name", "")

    df = df_all.copy()
    if sel_city != "All": df = df[df["City"] == sel_city]
    if sel_type != "All": df = df[df["Type"] == sel_type]
    if search:            df = df[df["Name"].str.contains(search, case=False, na=False)]

    st.caption(f"{len(df)} providers found")
    st.dataframe(df[["Provider_ID","Name","Type","City","Contact","Address"]],
                 use_container_width=True, hide_index=True)


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE: RECEIVERS
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "👥 Receivers":
    st.title("👥 Receivers")

    df_all = run_query("SELECT * FROM receivers")

    with st.expander("🔽 Filters", expanded=True):
        c1, c2 = st.columns(2)
        cities = ["All"] + sorted(df_all["City"].dropna().unique().tolist())
        types  = ["All"] + sorted(df_all["Type"].dropna().unique().tolist())
        sel_city = c1.selectbox("City", cities)
        sel_type = c2.selectbox("Type", types)
        search   = st.text_input("Search by name", "")

    df = df_all.copy()
    if sel_city != "All": df = df[df["City"] == sel_city]
    if sel_type != "All": df = df[df["Type"] == sel_type]
    if search:            df = df[df["Name"].str.contains(search, case=False, na=False)]

    st.caption(f"{len(df)} receivers found")
    st.dataframe(df, use_container_width=True, hide_index=True)


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE: CRUD OPERATIONS
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "✏️ CRUD Operations":
    st.title("✏️ CRUD Operations")

    tab1, tab2, tab3 = st.tabs(["➕ Add", "✏️ Update", "🗑️ Delete"])

    # ── ADD ───────────────────────────────────────────────────────────────────
    with tab1:
        entity = st.selectbox("Add to", ["Food Listing", "Provider", "Receiver", "Claim"], key="add_entity")

        if entity == "Food Listing":
            st.subheader("Add New Food Listing")
            providers_df = run_query("SELECT Provider_ID, Name FROM providers ORDER BY Name")
            c1, c2 = st.columns(2)
            food_name   = c1.text_input("Food Name")
            quantity    = c2.number_input("Quantity", min_value=1, value=10)
            expiry      = c1.date_input("Expiry Date", value=date.today())
            prov_choice = c2.selectbox("Provider", providers_df["Name"].tolist())
            prov_id     = int(providers_df[providers_df["Name"] == prov_choice]["Provider_ID"].iloc[0])
            prov_type   = run_query(f"SELECT Type FROM providers WHERE Provider_ID={prov_id}").iloc[0,0]
            location    = c1.text_input("Location / City")
            food_type   = c2.selectbox("Food Type",  ["Vegetarian","Non-Vegetarian","Vegan"])
            meal_type   = c1.selectbox("Meal Type",  ["Breakfast","Lunch","Dinner","Snacks"])

            if st.button("➕ Add Food Listing", type="primary"):
                if food_name and location:
                    run_write("""
                        INSERT INTO food_listings
                        (Food_Name, Quantity, Expiry_Date, Provider_ID, Provider_Type,
                         Location, Food_Type, Meal_Type)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """, [food_name, quantity, str(expiry), prov_id, prov_type,
                          location, food_type, meal_type])
                    st.success(f"✅ '{food_name}' added successfully!")
                    st.cache_resource.clear()
                else:
                    st.warning("Please fill Food Name and Location.")

        elif entity == "Provider":
            st.subheader("Add New Provider")
            c1, c2 = st.columns(2)
            name    = c1.text_input("Provider Name")
            ptype   = c2.selectbox("Type", ["Restaurant","Grocery Store","Supermarket","Catering Service","Bakery"])
            address = c1.text_area("Address", height=68)
            city    = c2.text_input("City")
            contact = c1.text_input("Contact")

            if st.button("➕ Add Provider", type="primary"):
                if name and city:
                    run_write("INSERT INTO providers (Name, Type, Address, City, Contact) VALUES (?,?,?,?,?)",
                              [name, ptype, address, city, contact])
                    st.success(f"✅ Provider '{name}' added!")
                    st.cache_resource.clear()
                else:
                    st.warning("Name and City are required.")

        elif entity == "Receiver":
            st.subheader("Add New Receiver")
            c1, c2 = st.columns(2)
            name    = c1.text_input("Receiver Name")
            rtype   = c2.selectbox("Type", ["NGO","Individual","Community Center","Shelter","Food Bank"])
            city    = c1.text_input("City")
            contact = c2.text_input("Contact")

            if st.button("➕ Add Receiver", type="primary"):
                if name and city:
                    run_write("INSERT INTO receivers (Name, Type, City, Contact) VALUES (?,?,?,?)",
                              [name, rtype, city, contact])
                    st.success(f"✅ Receiver '{name}' added!")
                    st.cache_resource.clear()
                else:
                    st.warning("Name and City are required.")

        elif entity == "Claim":
            st.subheader("Add New Claim")
            food_df = run_query("SELECT Food_ID, Food_Name FROM food_listings ORDER BY Food_Name")
            recv_df = run_query("SELECT Receiver_ID, Name FROM receivers ORDER BY Name")
            c1, c2 = st.columns(2)
            food_choice = c1.selectbox("Food Item",  food_df["Food_Name"].tolist())
            recv_choice = c2.selectbox("Receiver",   recv_df["Name"].tolist())
            food_id = int(food_df[food_df["Food_Name"] == food_choice]["Food_ID"].iloc[0])
            recv_id = int(recv_df[recv_df["Name"]      == recv_choice]["Receiver_ID"].iloc[0])
            status  = c1.selectbox("Status", ["Pending","Completed","Cancelled"])

            if st.button("➕ Add Claim", type="primary"):
                from datetime import datetime
                ts = datetime.now().strftime("%m/%d/%Y %H:%M")
                run_write("INSERT INTO claims (Food_ID, Receiver_ID, Status, Timestamp) VALUES (?,?,?,?)",
                          [food_id, recv_id, status, ts])
                st.success("✅ Claim added!")
                st.cache_resource.clear()

    # ── UPDATE ────────────────────────────────────────────────────────────────
    with tab2:
        st.subheader("Update Claim Status")
        claims_df = run_query("""
            SELECT c.Claim_ID, fl.Food_Name, r.Name AS Receiver, c.Status
            FROM claims c
            JOIN food_listings fl ON c.Food_ID = fl.Food_ID
            JOIN receivers r      ON c.Receiver_ID = r.Receiver_ID
            ORDER BY c.Claim_ID DESC LIMIT 100
        """)
        st.dataframe(claims_df, use_container_width=True, hide_index=True)

        c1, c2, c3 = st.columns(3)
        claim_id    = c1.number_input("Claim ID", min_value=1, step=1)
        new_status  = c2.selectbox("New Status", ["Pending","Completed","Cancelled"], key="upd_status")
        if c3.button("✏️ Update", type="primary"):
            run_write("UPDATE claims SET Status=? WHERE Claim_ID=?", [new_status, int(claim_id)])
            st.success(f"✅ Claim #{int(claim_id)} updated to '{new_status}'")
            st.cache_resource.clear()
            st.rerun()

        st.divider()
        st.subheader("Update Food Listing Quantity")
        c1, c2, c3 = st.columns(3)
        food_id  = c1.number_input("Food ID", min_value=1, step=1)
        new_qty  = c2.number_input("New Quantity", min_value=0, step=1)
        if c3.button("✏️ Update Quantity", type="primary"):
            run_write("UPDATE food_listings SET Quantity=? WHERE Food_ID=?", [int(new_qty), int(food_id)])
            st.success(f"✅ Food #{int(food_id)} quantity updated to {int(new_qty)}")
            st.cache_resource.clear()

    # ── DELETE ────────────────────────────────────────────────────────────────
    with tab3:
        st.subheader("Delete Records")
        st.warning("⚠️ Deletions are permanent.", icon="⚠️")

        del_entity = st.selectbox("Delete from", ["Food Listing","Claim","Provider","Receiver"])
        del_id     = st.number_input(f"{del_entity} ID to delete", min_value=1, step=1)

        table_map = {
            "Food Listing": ("food_listings", "Food_ID"),
            "Claim":        ("claims",         "Claim_ID"),
            "Provider":     ("providers",      "Provider_ID"),
            "Receiver":     ("receivers",      "Receiver_ID"),
        }

        if st.button("🗑️ Delete", type="primary"):
            table, pk = table_map[del_entity]
            existing = run_query(f"SELECT {pk} FROM {table} WHERE {pk}=?", {"1": int(del_id)})
            # simpler direct check
            conn = get_conn()
            row = conn.execute(f"SELECT {pk} FROM {table} WHERE {pk}=?", (int(del_id),)).fetchone()
            if row:
                run_write(f"DELETE FROM {table} WHERE {pk}=?", [int(del_id)])
                st.success(f"✅ {del_entity} #{int(del_id)} deleted.")
                st.cache_resource.clear()
            else:
                st.error(f"No {del_entity} found with ID {int(del_id)}.")


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE: INSIGHTS & RECOMMENDATIONS
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "💡 Insights & Recommendations":
    st.title("💡 Business Insights & Recommendations")
    st.caption("Data-driven answers to key business questions and actionable recommendations.")

    # ── Compute answers ───────────────────────────────────────────────────────
    top_city_food = run_query("""
        SELECT Location AS City, SUM(Quantity) AS Total_Qty
        FROM food_listings GROUP BY Location ORDER BY Total_Qty DESC LIMIT 1
    """)
    top_wasted_meal = run_query("""
        SELECT fl.Meal_Type, COUNT(*) AS Unclaimed
        FROM food_listings fl
        LEFT JOIN claims c ON fl.Food_ID = c.Food_ID
        WHERE c.Claim_ID IS NULL
        GROUP BY fl.Meal_Type ORDER BY Unclaimed DESC LIMIT 1
    """)
    top_provider = run_query("""
        SELECT p.Name, SUM(fl.Quantity) AS Total_Donated
        FROM providers p JOIN food_listings fl ON p.Provider_ID = fl.Provider_ID
        GROUP BY p.Provider_ID ORDER BY Total_Donated DESC LIMIT 1
    """)
    top_receiver = run_query("""
        SELECT r.Name, COUNT(c.Claim_ID) AS Total_Claims
        FROM receivers r JOIN claims c ON r.Receiver_ID = c.Receiver_ID
        GROUP BY r.Receiver_ID ORDER BY Total_Claims DESC LIMIT 1
    """)
    claim_status = run_query("""
        SELECT Status, ROUND(COUNT(*)*100.0/(SELECT COUNT(*) FROM claims),1) AS Pct
        FROM claims GROUP BY Status
    """)
    top_demand_city = run_query("""
        SELECT fl.Location AS City, COUNT(c.Claim_ID) AS Total_Claims
        FROM food_listings fl JOIN claims c ON fl.Food_ID = c.Food_ID
        GROUP BY fl.Location ORDER BY Total_Claims DESC LIMIT 1
    """)

    # ── Insight cards ─────────────────────────────────────────────────────────
    st.subheader("📌 Key Business Insights")

    def insight_card(icon, question, answer, detail=""):
        st.markdown(f"""
        <div style="background:white; border-left:4px solid #52B788; border-radius:8px;
                    padding:1rem 1.2rem; margin-bottom:0.8rem;
                    box-shadow:0 1px 6px rgba(0,0,0,0.07);">
            <div style="font-size:0.78rem;color:#888;text-transform:uppercase;letter-spacing:.05em;">{icon} {question}</div>
            <div style="font-size:1.3rem;font-weight:700;color:#2D6A4F;margin:4px 0;">{answer}</div>
            <div style="font-size:0.85rem;color:#555;">{detail}</div>
        </div>""", unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        city = top_city_food.iloc[0]["City"] if not top_city_food.empty else "N/A"
        qty  = f'{int(top_city_food.iloc[0]["Total_Qty"]):,}' if not top_city_food.empty else ""
        insight_card("🏙️", "Which city has the most food?", city, f"Total quantity: {qty} units")

        provider = top_provider.iloc[0]["Name"] if not top_provider.empty else "N/A"
        donated  = f'{int(top_provider.iloc[0]["Total_Donated"]):,}' if not top_provider.empty else ""
        insight_card("🏢", "Which provider contributes most?", provider, f"Total donated: {donated} units")

        demand_city = top_demand_city.iloc[0]["City"] if not top_demand_city.empty else "N/A"
        dclaims     = f'{int(top_demand_city.iloc[0]["Total_Claims"]):,}' if not top_demand_city.empty else ""
        insight_card("📍", "Which city has highest food demand?", demand_city, f"Total claims: {dclaims}")

    with col2:
        meal = top_wasted_meal.iloc[0]["Meal_Type"] if not top_wasted_meal.empty else "N/A"
        uncl = f'{int(top_wasted_meal.iloc[0]["Unclaimed"]):,}' if not top_wasted_meal.empty else ""
        insight_card("🍽️", "Which meal type gets wasted most?", meal, f"Unclaimed listings: {uncl}")

        receiver = top_receiver.iloc[0]["Name"] if not top_receiver.empty else "N/A"
        rclaims  = f'{int(top_receiver.iloc[0]["Total_Claims"]):,}' if not top_receiver.empty else ""
        insight_card("👥", "Which receiver claims most food?", receiver, f"Total claims: {rclaims}")

        if not claim_status.empty:
            completed_row = claim_status[claim_status["Status"] == "Completed"]
            pct = f'{completed_row.iloc[0]["Pct"]}%' if not completed_row.empty else "N/A"
        else:
            pct = "N/A"
        insight_card("✅", "What % of claims are completed?", pct, "Remaining are Pending or Cancelled")

    # ── Claim status breakdown mini chart ─────────────────────────────────────
    st.divider()
    col1, col2 = st.columns([1, 2])
    with col1:
        st.subheader("Claim Status Breakdown")
        if not claim_status.empty:
            fig = px.pie(claim_status, names="Status", values="Pct", hole=0.45,
                         color_discrete_sequence=["#52B788","#E9C46A","#E76F51"])
            fig.update_traces(textinfo="percent+label")
            fig.update_layout(height=280, margin=dict(t=10,b=0), showlegend=False)
            st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("Top 10 Cities by Demand (Claims)")
        df = run_query("""
            SELECT fl.Location AS City, COUNT(c.Claim_ID) AS Claims
            FROM food_listings fl JOIN claims c ON fl.Food_ID = c.Food_ID
            GROUP BY fl.Location ORDER BY Claims DESC LIMIT 10
        """)
        if not df.empty:
            fig = px.bar(df, x="Claims", y="City", orientation="h",
                         color="Claims", color_continuous_scale="Greens")
            fig.update_layout(height=280, yaxis=dict(autorange="reversed"),
                              coloraxis_showscale=False, margin=dict(t=10,b=0))
            st.plotly_chart(fig, use_container_width=True)

    # ── Recommendations ───────────────────────────────────────────────────────
    st.divider()
    st.subheader("🎯 Business Recommendations")

    recommendations = [
        ("🤝", "Recommendation 1 — Expand NGO Partnerships",
         "Cities with high food surplus but low claim rates should be prioritised for new NGO partnerships. "
         "This will ensure donated food reaches beneficiaries before it expires rather than being wasted."),
        ("🏆", "Recommendation 2 — Recognise Top Contributors",
         "Providers who consistently donate the highest quantities should receive public recognition — "
         "certificates, leaderboard listings, or social media features — to incentivise continued participation."),
        ("🔔", "Recommendation 3 — Automated Expiry Notifications",
         "Implement automated alerts to both providers and nearby receivers when food listings are within "
         "7 days of expiry. This can dramatically reduce wastage of near-expiry food (currently tracked via Query 14)."),
        ("📦", "Recommendation 4 — Increase Collection in High-Demand Cities",
         "Cities with the highest claim volumes indicate strong receiver demand. "
         "Logistics efforts — pickup schedules, volunteer deployment — should be increased in these cities."),
    ]

    for icon, title, body in recommendations:
        st.markdown(f"""
        <div style="background:white; border-left:4px solid #E76F51; border-radius:8px;
                    padding:1rem 1.2rem; margin-bottom:0.8rem;
                    box-shadow:0 1px 6px rgba(0,0,0,0.07);">
            <div style="font-size:1rem;font-weight:700;color:#2D6A4F;margin-bottom:4px;">{icon} {title}</div>
            <div style="font-size:0.9rem;color:#444;line-height:1.6;">{body}</div>
        </div>""", unsafe_allow_html=True)
