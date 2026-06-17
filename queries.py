"""
queries.py — All 15 analytical SQL queries for the Food Waste Management System.
Each entry: { "id", "title", "section", "sql" }
"""

QUERIES = [
    # ── Food Providers & Receivers ─────────────────────────────────────────────
    {
        "id": 1,
        "section": "Providers & Receivers",
        "title": "Provider & Receiver Count per City",
        "sql": """
            SELECT p.City, COUNT(DISTINCT p.Provider_ID) AS Providers,
                   COUNT(DISTINCT r.Receiver_ID) AS Receivers
            FROM providers p
            LEFT JOIN receivers r ON p.City = r.City
            GROUP BY p.City
            ORDER BY Providers DESC
        """
    },
    {
        "id": 2,
        "section": "Providers & Receivers",
        "title": "Top Provider Types by Food Contributed",
        "sql": """
            SELECT Provider_Type, SUM(Quantity) AS Total_Quantity
            FROM food_listings
            GROUP BY Provider_Type
            ORDER BY Total_Quantity DESC
        """
    },
    {
        "id": 3,
        "section": "Providers & Receivers",
        "title": "Food Providers in a Specific City",
        "sql": """
            SELECT Name, Type, Address, Contact
            FROM providers
            WHERE City = :city
            ORDER BY Name
        """
    },
    {
        "id": 4,
        "section": "Providers & Receivers",
        "title": "Top Receivers by Claims Made",
        "sql": """
            SELECT r.Name, r.Type, r.City, COUNT(c.Claim_ID) AS Total_Claims
            FROM receivers r
            JOIN claims c ON r.Receiver_ID = c.Receiver_ID
            GROUP BY r.Receiver_ID
            ORDER BY Total_Claims DESC
            LIMIT 20
        """
    },

    # ── Food Listings & Availability ───────────────────────────────────────────
    {
        "id": 5,
        "section": "Food Listings & Availability",
        "title": "Total Food Quantity Available",
        "sql": """
            SELECT SUM(Quantity) AS Total_Quantity,
                   COUNT(DISTINCT Food_ID) AS Total_Listings
            FROM food_listings
        """
    },
    {
        "id": 6,
        "section": "Food Listings & Availability",
        "title": "Cities with Highest Food Listings",
        "sql": """
            SELECT Location AS City, COUNT(*) AS Listings, SUM(Quantity) AS Total_Qty
            FROM food_listings
            GROUP BY Location
            ORDER BY Listings DESC
            LIMIT 15
        """
    },
    {
        "id": 7,
        "section": "Food Listings & Availability",
        "title": "Most Commonly Available Food Types",
        "sql": """
            SELECT Food_Name, COUNT(*) AS Times_Listed, SUM(Quantity) AS Total_Qty
            FROM food_listings
            GROUP BY Food_Name
            ORDER BY Times_Listed DESC
            LIMIT 15
        """
    },

    # ── Claims & Distribution ──────────────────────────────────────────────────
    {
        "id": 8,
        "section": "Claims & Distribution",
        "title": "Claims per Food Item",
        "sql": """
            SELECT fl.Food_Name, COUNT(c.Claim_ID) AS Total_Claims
            FROM food_listings fl
            JOIN claims c ON fl.Food_ID = c.Food_ID
            GROUP BY fl.Food_Name
            ORDER BY Total_Claims DESC
            LIMIT 15
        """
    },
    {
        "id": 9,
        "section": "Claims & Distribution",
        "title": "Providers with Highest Successful Claims",
        "sql": """
            SELECT p.Name AS Provider, p.Type, p.City,
                   COUNT(c.Claim_ID) AS Successful_Claims
            FROM providers p
            JOIN food_listings fl ON p.Provider_ID = fl.Provider_ID
            JOIN claims c ON fl.Food_ID = c.Food_ID
            WHERE c.Status = 'Completed'
            GROUP BY p.Provider_ID
            ORDER BY Successful_Claims DESC
            LIMIT 15
        """
    },
    {
        "id": 10,
        "section": "Claims & Distribution",
        "title": "Claim Status Breakdown (%)",
        "sql": """
            SELECT Status,
                   COUNT(*) AS Count,
                   ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM claims), 2) AS Percentage
            FROM claims
            GROUP BY Status
            ORDER BY Count DESC
        """
    },

    # ── Analysis & Insights ────────────────────────────────────────────────────
    {
        "id": 11,
        "section": "Analysis & Insights",
        "title": "Average Quantity Claimed per Receiver",
        "sql": """
            SELECT r.Name, r.Type,
                   ROUND(AVG(fl.Quantity), 2) AS Avg_Quantity_Claimed,
                   COUNT(c.Claim_ID) AS Total_Claims
            FROM receivers r
            JOIN claims c ON r.Receiver_ID = c.Receiver_ID
            JOIN food_listings fl ON c.Food_ID = fl.Food_ID
            GROUP BY r.Receiver_ID
            ORDER BY Avg_Quantity_Claimed DESC
            LIMIT 20
        """
    },
    {
        "id": 12,
        "section": "Analysis & Insights",
        "title": "Most Claimed Meal Types",
        "sql": """
            SELECT fl.Meal_Type, COUNT(c.Claim_ID) AS Total_Claims,
                   SUM(fl.Quantity) AS Total_Qty
            FROM food_listings fl
            JOIN claims c ON fl.Food_ID = c.Food_ID
            GROUP BY fl.Meal_Type
            ORDER BY Total_Claims DESC
        """
    },
    {
        "id": 13,
        "section": "Analysis & Insights",
        "title": "Total Quantity Donated by Each Provider",
        "sql": """
            SELECT p.Name AS Provider, p.Type, p.City,
                   SUM(fl.Quantity) AS Total_Donated
            FROM providers p
            JOIN food_listings fl ON p.Provider_ID = fl.Provider_ID
            GROUP BY p.Provider_ID
            ORDER BY Total_Donated DESC
            LIMIT 20
        """
    },
    {
        "id": 14,
        "section": "Analysis & Insights",
        "title": "Food Wastage Risk (Expiring Soon — Next 7 Days)",
        "sql": """
            SELECT Food_Name, Quantity, Expiry_Date, Location, Provider_Type
            FROM food_listings
            WHERE DATE(Expiry_Date) <= DATE('now', '+7 days')
              AND DATE(Expiry_Date) >= DATE('now')
            ORDER BY Expiry_Date ASC
            LIMIT 50
        """
    },
    {
        "id": 15,
        "section": "Analysis & Insights",
        "title": "Food Type Distribution (Veg / Non-Veg / Vegan)",
        "sql": """
            SELECT Food_Type,
                   COUNT(*) AS Listings,
                   SUM(Quantity) AS Total_Quantity,
                   ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM food_listings), 2) AS Pct
            FROM food_listings
            GROUP BY Food_Type
            ORDER BY Listings DESC
        """
    },
]
