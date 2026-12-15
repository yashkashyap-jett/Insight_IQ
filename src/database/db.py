"""
SQLite Database Management.
Manages connections, schema initialization, and transactional table loading.
"""
from typing import Optional, List, Dict, Any
import sqlite3
import pandas as pd
from pathlib import Path
from config.settings import DATABASE_PATH


def get_db_connection(db_path: Optional[str] = None) -> sqlite3.Connection:
    """
    Get a connection to the SQLite database.
    """
    path = db_path or DATABASE_PATH
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, timeout=10.0)
    conn.row_factory = sqlite3.Row
    return conn


def save_dataframe_to_sqlite(df: pd.DataFrame, table_name: str = "sales_data", db_path: Optional[str] = None) -> bool:
    """
    Persist a DataFrame into SQLite table. Overwrites existing table and indexes key columns.
    """
    try:
        conn = get_db_connection(db_path)
        # Convert datetime columns to ISO string format for SQLite compatibility
        df_to_save = df.copy()
        for col in df_to_save.columns:
            if pd.api.types.is_datetime64_any_dtype(df_to_save[col]):
                df_to_save[col] = df_to_save[col].dt.strftime("%Y-%m-%d %H:%M:%S")

        df_to_save.to_sql(table_name, conn, if_exists="replace", index=False)

        # Create indexes on common filter/join columns if they exist
        cursor = conn.cursor()
        indexable_cols = ["order_id", "order_date", "customer_id", "category", "region", "product_id"]
        for col in indexable_cols:
            if col in df_to_save.columns:
                try:
                    cursor.execute(f"CREATE INDEX IF NOT EXISTS idx_{table_name}_{col} ON {table_name}({col});")
                except Exception:
                    pass

        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error saving to SQLite: {e}")
        return False


def execute_query(query: str, params: Optional[Tuple] = None, db_path: Optional[str] = None) -> pd.DataFrame:
    """
    Execute a read-only SQL query and return results as a Pandas DataFrame.
    """
    conn = get_db_connection(db_path)
    try:
        if params:
            df = pd.read_sql_query(query, conn, params=params)
        else:
            df = pd.read_sql_query(query, conn)
        return df
    finally:
        conn.close()


def get_table_schema(table_name: str = "sales_data", db_path: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Retrieve columns, data types, and nullability for a table.
    """
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    cursor.execute(f"PRAGMA table_info({table_name});")
    rows = cursor.fetchall()
    conn.close()
    return [{"cid": r[0], "name": r[1], "type": r[2], "notnull": r[3], "dflt_value": r[4], "pk": r[5]} for r in rows]

