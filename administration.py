from database import connect_to_db
from loginSystem import hashPassword, generateSalt

def viewAccount():
    formUserName = input("Enter User Name: ")
    con, cur = connect_to_db('users.db')
    cur.execute("SELECT userID, userName, role FROM users WHERE userName = ?", (formUserName,))
    rows = cur.fetchall()
    userDetails = rows[0]
    print(userDetails)
    con.close()

def addAccount():
    con, cur = connect_to_db('users.db')
    cur.execute("SELECT MAX(userID) FROM users")
    userID = cur.fetchall()[0][0]+1
    userName = input("Enter New UserName: ")
    salt = generateSalt()
    hashedPassword = hashPassword("Password123!", salt)
    role = input("Enter User Role: ")
    cur.execute("INSERT INTO users (userID, userName, hashedPassword, salt, role) VALUES (?, ?, ?, ?, ?)", userID, userName, hashedPassword, salt, role)
    con.commit()
    con.close()

def editAccount():
    userID = input("Enter User ID: ")
    newUserName = input("Ente new username: ")
    newRole = input("Enter new role: ")
    con, cur = connect_to_db('users.db')
    cur.execute("UPDATE users SET userName = ?, role = ? WHERE userID = ?", (newUserName, newRole, userID,))
    con.commit()
    con.close()

def removeAccount():
    userID = input("Enter User ID: ")
    con, cur = connect_to_db('users.db')
    cur.execute("DELETE FROM users WHERE userID = ?", (userID,))
    con.commit()
    con.close()

def userManagement():
    option = int(input("Enter Option:\n 1 - View Accounts\n 2 - Add Account\n 3 - Edit Account\n 4 - Remove Account\n"))
    if option == 1:
        viewAccount()
    elif option == 2:
        addAccount()
    elif option == 3:
        editAccount()
    elif option == 4:
        removeAccount()

def htrModelSettings():
    con, cur = connect_to_db('settings.db')
    cur.execute("SELECT htrApiUrl, authToken FROM settings")
    rows = cur.fetchall()
    print(rows[0])
    newHtrApiUrl = input("Enter new HTR API URL: ")
    newAuthToken = input("Enter new Auth Token: ")
    cur.execute("UPDATE settings SET htrApiUrl = ?, authToken = ?", (newHtrApiUrl, newAuthToken,))
    con.commit()
    con.close()

def databaseSettings():
    con, cur = connect_to_db('settings.db')
    cur.execute("SELECT databasePath FROM settings")
    rows = cur.fetchall()
    print(rows[0])
    choice = int(input("Change Location (1) Back Up (0) "))
    if choice == 1:
        newDatabasePath = input("Enter new Database Path: ")
        cur.execute("UPDATE settings SET databasePath = ?", (newDatabasePath,))
        con.commit()
        con.close()
    elif choice == 0:
        backup()

def backup():
    return True

def applicationSettings():
    return True

def systemSettings():
    option = int(input("Enter Option:\n 1 - HTR Model Settings\n 2 - Database Settings\n 3 - Application Settings\n"))
    if option == 1:
        htrModelSettings()
    elif option == 2:
        databaseSettings()
    elif option == 3:
        applicationSettings()

userManagement()

'''
import os
import sqlite3

def backup_databases(users_db, records_db, versions_db, settings_db, backup_db_path):
    """
    Backs up 4 separate databases into a single target database.
    
    If the backup database already exists, it is removed to ensure a fresh, 
    consistent copy.
    """
    # 1. Clean up any existing backup file to prevent duplicate errors or stale data
    if os.path.exists(backup_db_path):
        os.remove(backup_db_path)
        
    # Mapping of target table names to their source database file paths
    db_mapping = {
        "users": users_db,
        "records": records_db,
        "versions": versions_db,
        "settings": settings_db
    }
    
    # 2. Connect directly to the main destination backup database
    with sqlite3.connect(backup_db_path) as conn:
        cursor = conn.cursor()
        
        # 3. Process each database sequentially
        for table_name, db_path in db_mapping.items():
            # Create a unique alias for the attached database
            alias = f"src_{table_name}"
            
            try:
                # Attach the source database file under the alias
                cursor.execute("ATTACH DATABASE ? AS ?", (db_path, alias))
                
                # Copy the exact table schema (structure) into the backup
                cursor.execute(f"""
                    CREATE TABLE main.{table_name} AS 
                    SELECT * FROM {alias}.{table_name} 
                    WHERE 0
                """)
                
                # Migrate all rows from the source table to the backup table
                cursor.execute(f"INSERT INTO main.{table_name} SELECT * FROM {alias}.{table_name}")
                
            finally:
                # Always detach the database when finished with it
                cursor.execute(f"DETACH DATABASE {alias}")
                
        # Commit all transactions safely to disk
        conn.commit()
    
    print(f"Success: Consolidated backup saved to '{backup_db_path}'")

# --- Example Usage ---
if __name__ == "__main__":
    # Mocking setup to create sample tables and data for verification
    for name in ["users", "records", "versions", "settings"]:
        with sqlite3.connect(f"{name}.db") as c:
            c.execute(f"DROP TABLE IF EXISTS {name}")
            c.execute(f"CREATE TABLE {name} (id INTEGER PRIMARY KEY, data TEXT)")
            c.execute(f"INSERT INTO {name} (data) VALUES ('Sample {name} info')")
            c.commit()

    # Executing the backup function
    backup_databases(
        users_db="users.db",
        records_db="records.db",
        versions_db="versions.db",
        settings_db="settings.db",
        backup_db_path="consolidated_backup.db"
    )
'''