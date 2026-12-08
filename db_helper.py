import sqlite3, json
from pathlib import Path
DB_PATH=Path(__file__).resolve().parent/"snakeid.db"
def get_snake_by_class_id(class_id):
    with sqlite3.connect(DB_PATH) as con:
        con.row_factory=sqlite3.Row
        row=con.execute("SELECT * FROM ular WHERE class_id=?",(class_id,)).fetchone()
        if not row: return None
        item=dict(row)
        try: item["referensi_ilmiah"]=json.loads(item.get("referensi_ilmiah") or "[]")
        except (ValueError,TypeError): item["referensi_ilmiah"]=[]
        return item
