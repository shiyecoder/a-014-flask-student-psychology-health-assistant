import pymysql
try:
    conn = pymysql.connect(host='localhost', user='root', password='123456', database='mental_health', charset='utf8mb4')
    cur = conn.cursor()
    # Check existing columns
    cur.execute("SHOW COLUMNS FROM resource")
    cols = [r[0] for r in cur.fetchall()]
    print('Before:', cols)
    if 'file_url' not in cols:
        cur.execute("ALTER TABLE resource ADD COLUMN file_url VARCHAR(512) NULL AFTER content")
        print('Added file_url')
    if 'file_name' not in cols:
        cur.execute("ALTER TABLE resource ADD COLUMN file_name VARCHAR(256) NULL AFTER file_url")
        print('Added file_name')
    conn.commit()
    cur.execute("SHOW COLUMNS FROM resource")
    print('After:', [r[0] for r in cur.fetchall()])
    conn.close()
except Exception as e:
    print(f"Error: {e}")
