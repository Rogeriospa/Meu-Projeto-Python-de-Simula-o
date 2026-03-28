import sqlite3

def create_db():
    conn = sqlite3.connect("drilling_v2.db")
    cursor = conn.cursor()

    cursor.execute("""
                   CREATE TABLE IF NOT EXISTS simulation (
                   depth REAL,
                   pressure REAL,
                   temperature REAL,
                   flow_rate REAL
                   )
                   """)
    
    conn.commit()
    conn.close()

def insert_data(step):
    conn = sqlite3.connect("drilling_v2.db")
    cursor = conn.cursor()

    cursor.execute("""
                   INSERT INTO simulation (depth, pressure, temperature, flow_rate)
                   VALUES (?, ?, ?, ?)
                   """, (
                   step["depth"],
                   step["pressure"],
                   step["temperature"],
                   step["flow_rate"]
                   ))   
    
    conn.commit()
    conn.close()