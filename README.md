# 🌱 Local Food Wastage Management System

A full-stack food redistribution platform built with **Python · SQLite · Streamlit · Plotly**.

---

## 📁 Project Structure

```
food_waste_project/
├── app.py                  ← Main Streamlit application
├── setup_db.py             ← One-time database setup script
├── queries.py              ← All 15 SQL queries
├── requirements.txt        ← Python dependencies
├── providers_data.csv      ← Dataset (copy here)
├── receivers_data.csv      ← Dataset (copy here)
├── food_listings_data.csv  ← Dataset (copy here)
├── claims_data.csv         ← Dataset (copy here)
└── food_waste.db           ← SQLite DB (auto-created by setup_db.py)
```

---

## 🚀 Setup (one time)

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Copy the 4 CSV files into this folder
Make sure these 4 files are in the same directory as `app.py`:
- `providers_data.csv`
- `receivers_data.csv`
- `food_listings_data.csv`
- `claims_data.csv`

### 3. Create the database
```bash
python setup_db.py
```
You should see: `✅ Database ready → food_waste.db`

### 4. Run the app
```bash
streamlit run app.py
```

The app opens at **http://localhost:8501**

---

## 📱 App Pages

| Page | Description |
|------|-------------|
| 📊 Dashboard | KPI metrics, charts — claim status, top cities, meal types, food types |
| 📈 EDA & Visualizations | Univariate, Bivariate, Multivariate charts + Null Value Analysis |
| 🔍 SQL Queries | All 15 analytical queries with results + auto-charts |
| 🥗 Food Listings | Browse & filter food by city, type, meal type, provider |
| 📋 Claims | Track all claims by status and city |
| 🏢 Providers | Search and filter food providers |
| 👥 Receivers | Search and filter receivers |
| ✏️ CRUD Operations | Add / Update / Delete records across all tables |
| 💡 Insights & Recommendations | Key business insights + 4 actionable recommendations |

---

## 🗄️ Database Schema

```
providers    → Provider_ID, Name, Type, Address, City, Contact
receivers    → Receiver_ID, Name, Type, City, Contact
food_listings→ Food_ID, Food_Name, Quantity, Expiry_Date, Provider_ID,
               Provider_Type, Location, Food_Type, Meal_Type
claims       → Claim_ID, Food_ID, Receiver_ID, Status, Timestamp
```

---

## 📊 SQL Queries Covered (15)

### Providers & Receivers
1. Provider & Receiver count per city
2. Top provider types by food contributed
3. Contact info of providers in a specific city
4. Top receivers by number of claims made

### Food Listings & Availability
5. Total food quantity available
6. Cities with highest number of food listings
7. Most commonly available food types

### Claims & Distribution
8. Claims per food item
9. Providers with highest successful claims
10. Claim status breakdown (%)

### Analysis & Insights
11. Average quantity claimed per receiver
12. Most claimed meal types
13. Total quantity donated by each provider
14. Food wastage risk (expiring in next 7 days)
15. Food type distribution (Veg / Non-Veg / Vegan)

---

## 🛠️ Tech Stack

- **Python 3.8+**
- **SQLite** — local relational database
- **Streamlit** — interactive web UI
- **Plotly** — charts and visualizations
- **Pandas** — data manipulation
