import duckdb
import streamlit as st

con = duckdb.connect()

st.title("Website Sessions Dashboard")
st.write("Website session data analysis")

total = con.execute("""
    SELECT COUNT(*)
    FROM read_parquet('meow.parquet')
""").fetchone()[0]

customers = con.execute("""
    SELECT COUNT(DISTINCT customer_id)
    FROM read_parquet('meow.parquet')
""").fetchone()[0]

purchases = con.execute("""
    SELECT COUNT(*)
    FROM read_parquet('meow.parquet')
    WHERE LOWER(CAST(session_purchase_made AS VARCHAR)) = 'true'
""").fetchone()[0]

duration = con.execute("""
    SELECT ROUND(AVG(session_duration_minutes), 2)
    FROM read_parquet('meow.parquet')
""").fetchone()[0]

pages = con.execute("""
    SELECT ROUND(AVG(session_pages_visited), 2)
    FROM read_parquet('meow.parquet')
""").fetchone()[0]

col1, col2, col3 = st.columns(3)

col1.metric("Total Sessions", total)
col2.metric("Total Customers", customers)
col3.metric("Total Purchases", purchases)

col4, col5 = st.columns(2)

col4.metric("Average Duration", duration)
col5.metric("Average Pages", pages)

st.divider()

st.subheader("Sessions by Device")

device = con.execute("""
    SELECT device_type, COUNT(*)
    FROM read_parquet('meow.parquet')
    GROUP BY device_type
""").fetchall()

st.bar_chart({
    "Device": [row[0] for row in device],
    "Sessions": [row[1] for row in device]
}, x="Device", y="Sessions")

st.subheader("Sessions by Browser")

browser = con.execute("""
    SELECT browser, COUNT(*)
    FROM read_parquet('meow.parquet')
    GROUP BY browser
""").fetchall()

st.bar_chart({
    "Browser": [row[0] for row in browser],
    "Sessions": [row[1] for row in browser]
}, x="Browser", y="Sessions")

st.subheader("Monthly Sessions")

monthly = con.execute("""
    SELECT
        DATE_TRUNC('month',
            CAST(COALESCE(
                TRY_STRPTIME(CAST(session_date AS VARCHAR), '%m/%d/%Y'),
                TRY_CAST(session_date AS DATE)
            ) AS DATE)
        ) AS month,
        COUNT(*)
    FROM read_parquet('meow.parquet')
    GROUP BY month
    ORDER BY month
""").fetchall()

st.line_chart({
    "Month": [str(row[0]) for row in monthly],
    "Sessions": [row[1] for row in monthly]
}, x="Month", y="Sessions")

st.subheader("Website Data")

rows = con.execute("""
    SELECT *
    FROM read_parquet('meow.parquet')
    LIMIT 100
""").fetchall()

columns = [column[0] for column in con.description]

st.dataframe([
    dict(zip(columns, row)) for row in rows
])
