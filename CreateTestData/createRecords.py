import sqlite3
from OldFunctions.loginSystem import connect_to_db, generateSalt, hashPassword

databasePath = "records.db"

con, cur = connect_to_db(databasePath)
cur.execute("""
        INSERT INTO records (documentID, documentName, filePath, transcription, documentDate, status, submittedBy, reviewerID, comments) 
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (1, "TestUser1", "path/to/file", "Transcription text", "2023-01-01", "Pending", 1, "", ""))
con.commit()
con.close()
