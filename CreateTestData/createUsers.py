import sqlite3
from OldFunctions.loginSystem import connect_to_db, generateSalt, hashPassword

databasePath = "users.db"

con, cur = connect_to_db(databasePath)
cur.execute("""
        INSERT INTO users (userID, username, hashedPassword, salt, role) 
        VALUES (?, ?, ?, ?, ?)
    """, (3, "TestVolunteer1", hashPassword("Password123!", str(7963524123)), 7963524123, "Volunteer"))
con.commit()
con.close()
