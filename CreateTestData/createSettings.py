import sqlite3
from OldFunctions.loginSystem import connect_to_db

htrApiUrl = "https://api.htr.com"
authToken = "your_auth_token"
timeout = 30
databasePath = "settings.db"

con, cur = connect_to_db(databasePath)
cur.execute("""
        INSERT INTO settings (htrApiUrl, authToken, databasePath, theme, timeout, maxUploadSize) 
        VALUES (?, ?, ?, ?, ?, ?)
    """, (htrApiUrl, authToken, databasePath, "default", timeout, 1048576))  # 1MB default max upload size
con.commit()
con.close()
