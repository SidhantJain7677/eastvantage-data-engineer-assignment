import sqlite3
import pandas as pd

# Update this to the provided DB file
db_file = "database.db"

def sql_solution():
    # Pure SQL approach
    conn = sqlite3.connect(db_file)
    query = """
        SELECT c.customer_id AS Customer,
               c.age AS Age,
               i.item_name AS Item,
               SUM(COALESCE(s.quantity, 0)) AS Quantity
        FROM customers c
        JOIN sales s ON c.customer_id = s.customer_id
        JOIN items i ON s.item_id = i.item_id
        WHERE c.age BETWEEN 18 AND 35
        GROUP BY c.customer_id, c.age, i.item_name
        HAVING Quantity > 0
        ORDER BY c.customer_id, i.item_name;
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df


def pandas_solution():
    #  Pandas approach
    conn = sqlite3.connect(db_file)
    customers = pd.read_sql_query("SELECT * FROM customers", conn)
    sales = pd.read_sql_query("SELECT * FROM sales", conn)
    items = pd.read_sql_query("SELECT * FROM items", conn)
    conn.close()

    df = sales.merge(customers, on="customer_id", how="left")
    df = df.merge(items, on="item_id", how="left")

    df = df[(df["age"] >= 18) & (df["age"] <= 35)]
    df["quantity"] = df["quantity"].fillna(0).astype(int)

    result = (
        df.groupby(["customer_id", "age", "item_name"], as_index=False)["quantity"]
        .sum()
    )
    result = result[result["quantity"] > 0]

    result.rename(
        columns={
            "customer_id": "Customer",
            "age": "Age",
            "item_name": "Item",
            "quantity": "Quantity",
        },
        inplace=True,
    )

    return result


def save_to_csv(df, filename):
    df.to_csv(filename, sep=";", index=False)


if __name__ == "__main__":
    df_sql = sql_solution()
    save_to_csv(df_sql, "output_sql.csv")

    df_pandas = pandas_solution()
    save_to_csv(df_pandas, "output_pandas.csv")

    print("Both solutions executed successfully. Files saved as 'output_sql.csv' and 'output_pandas.csv'")
