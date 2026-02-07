import sqlite3
import requests
import json
import os
import sys
import time

# Robust import for config
try:
    import config
except ImportError:
    # If run as a package or with src/ in path, this might fail if __name__ logic is weird
    # But usually if src is in sys.path, 'import config' works.
    # If relative import is needed:
    from . import config

def init_db():
    conn = sqlite3.connect(config.DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS drugs
                 (license_id TEXT PRIMARY KEY, 
                  chinese_name TEXT, 
                  english_name TEXT, 
                  indication TEXT, 
                  applicant TEXT,
                  ingredients TEXT,
                  usage TEXT,
                  package TEXT,
                  form TEXT)''')
    conn.commit()
    conn.close()

def is_db_populated():
    if not os.path.exists(config.DB_PATH):
        return False
    try:
        conn = sqlite3.connect(config.DB_PATH)
        c = conn.cursor()
        c.execute("SELECT count(*) FROM drugs")
        count = c.fetchone()[0]
        conn.close()
        return count > 0
    except sqlite3.OperationalError:
        return False

def update_db():
    """Download and update the database. This might take time."""
    print("Updating drug database...", file=sys.stderr)
    try:
        response = requests.get(config.JSON_URL, stream=True, timeout=60)
        response.raise_for_status()
        
        # Load JSON directly (might be memory intensive, but standard python json is okay for <500MB usually)
        # If it fails, we need streaming.
        data = response.json()
        
        conn = sqlite3.connect(config.DB_PATH)
        c = conn.cursor()
        
        # Use transaction for speed
        c.execute("BEGIN TRANSACTION")
        c.execute("DELETE FROM drugs") # Clear old data
        
        for item in data:
            # Extract fields safely
            lic_id = item.get('許可證字號', '')
            chi_name = item.get('中文品名', '')
            eng_name = item.get('英文品名', '')
            ind = item.get('適應症', '')
            app = item.get('申請商名稱', '')
            ing = item.get('主成分略述', '')
            use = item.get('用法用量', '')
            pkg = item.get('包裝', '')
            form = item.get('劑型', '')
            
            c.execute("INSERT OR REPLACE INTO drugs VALUES (?,?,?,?,?,?,?,?,?)",
                      (lic_id, chi_name, eng_name, ind, app, ing, use, pkg, form))
        
        conn.commit()
        conn.close()
        print(f"Database updated. {len(data)} records.", file=sys.stderr)
        return True
    except Exception as e:
        print(f"Error updating DB: {e}", file=sys.stderr)
        return False

def search_drug(keyword: str, limit: int = 10):
    if not is_db_populated():
        # Auto-update if empty? Or warn?
        # For first run, let's try to update, but timeout quickly?
        # No, let's return a message "Database empty, please run update tool".
        # Or trigger update in background?
        # Better: try to update now if it's the first time.
        success = update_db()
        if not success:
            return [{"error": "Database update failed. Please check network."}]

    conn = sqlite3.connect(config.DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    
    # Search in multiple fields
    query = f"%{keyword}%"
    sql = """SELECT * FROM drugs 
             WHERE chinese_name LIKE ? 
             OR english_name LIKE ? 
             OR license_id LIKE ? 
             OR applicant LIKE ? 
             OR indication LIKE ?
             LIMIT ?"""
    
    c.execute(sql, (query, query, query, query, query, limit))
    rows = c.fetchall()
    conn.close()
    
    results = []
    for row in rows:
        results.append(dict(row))
    return results

def get_drug_details(license_id: str):
    if not is_db_populated():
         update_db()
         
    conn = sqlite3.connect(config.DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM drugs WHERE license_id = ?", (license_id,))
    row = c.fetchone()
    conn.close()
    
    if row:
        return dict(row)
    return None

# Initialize on import (safe)
if __name__ != "__main__":
    try:
        init_db()
    except Exception as e:
        print(f"DB Init error: {e}", file=sys.stderr)
