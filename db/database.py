import pandas as pd
import psycopg2
from sqlalchemy import create_engine, text
import os
from dotenv import load_dotenv

load_dotenv()

### Create a new Database 

# conn = psycopg2.connect(dbname=os.getnenv("DB_NAME"), user=os.getenv("DB_USER"), password=os.getenv("DB_PASSWORD"), host=os.getenv("DB_HOST"), port=os.getenv("DB_PORT"))
# conn.autocommit = True
# cursor = conn.cursor()
# cursor.execute(f"DROP DATABASE IF EXISTS {os.getenv('DB_NAME')}")
# cursor.execute(f"CREATE DATABASE {os.getenv('DB_NAME')}")
# cursor.close()

# print(f"Database {os.getenv('DB_NAME')} created successfully.")

### Create a connection to the PostgreSQL database
engine = create_engine(f"postgresql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}")
conn = engine.connect()

### Load the Excel file and create tables
BASE_DIR = os.getcwd()
print(BASE_DIR)
DATA_PATH = os.path.join(BASE_DIR, "Adidas.csv")
print(DATA_PATH)

# if os.path.exists(DATA_PATH):
#     try:
#         df = pd.read_csv(DATA_PATH)
#         ### Data Cleaning
#         df["Operating_Margin(%)"]  = df["Operating_Margin(%)"].str.replace('%', '')
#         df["Operating_Profit($)"]  = df["Operating_Profit($)"].str.replace('$', '')
#         df["Total_Sales($)"] = df["Total_Sales($)"].str.replace('$','')
#         df["Price_per_Unit($)"] = df['Price_per_Unit($)'].str.replace('$', '')
#         df.to_csv("Adidas.csv", index=False)
#         df.columns = [col.lower().strip() for col in df.columns] # clean column names
#         df.to_sql("adidas_sales_data", engine, if_exists="replace", index=False)
#         # print(f"✅ Table '{table_name}' created with {len(df)} rows.")
#     except Exception as e:
#         print(f"❌ Error reading {DATA_PATH}: {e}")
# else:
#     print(f"⚠️ File not found: {DATA_PATH}")
    
# conn.close()

df = pd.read_csv(DATA_PATH)
# df["Operating_Margin(%)"]  = df["Operating_Margin(%)"].str.replace('%', '')
# df["Operating_Profit($)"]  = df["Operating_Profit($)"].str.replace('$', '')
# df["Total_Sales($)"] = df["Total_Sales($)"].str.replace('$','')
# df["Price_per_Unit($)"] = df['Price_per_Unit($)'].str.replace('$', '')
# df.to_csv("cleaned_adidas_sales_data.csv", index=False)
print(df.columns)

