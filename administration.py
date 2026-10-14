from database import connect_to_db
from loginSystem import hashPassword, generateSalt
import sqlite3
import os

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
    db_mapping = [
        ("records.db", "records", "recordsBackup"),
        ("users.db", "users", "usersBackup"),
        ("settings.db", "settings", "settingsBackup"),
        ("versions.db", "versions", "versionsBackup")
    ]
    con, cur = connect_to_db('backup.db')
    try:
        for db_file, src_table, backup_table in db_mapping:
            if not os.path.exists(db_file):
                print(f"Skipping: {db_file} (File not found)")
                continue
            cur.execute(f"DROP TABLE IF EXISTS {backup_table};")
            con.commit()
            src_con, src_cur = connect_to_db(db_file)
            temp_db = f"temp_{src_table}.db"
            temp_con = sqlite3.connect(temp_db)
            src_con.backup(temp_con)
            src_con.close()
            temp_con.close()
            cur.execute("ATTACH DATABASE ? AS temp_src;", (temp_db,))
            cur.execute(f"CREATE TABLE {backup_table} AS SELECT * FROM temp_src.{src_table};")
            cur.execute("DETACH DATABASE temp_src;")
            con.commit()
            if os.path.exists(temp_db):
                os.remove(temp_db)                        
    except sqlite3.Error as e:
        print(f"\nDatabase error encountered: {e}")
    finally:
        con.close()

def applicationSettings():
    con, cur = connect_to_db('settings.db')
    cur.execute("SELECT theme, timeout, maxUploadSize FROM settings")
    rows = cur.fetchall()
    print(rows[0])
    newTheme = input("Enter new Theme (Dark, Light, High Contrast): ")
    newTimeout = int(input("Enter new session timeout (minutes): "))
    newMaxSize = int(input("Enter New Maximum Upload Size (MB): "))
    cur.execute("UPDATE settings SET theme = ?, timeout = ?, maxUploadSize = ?", (newTheme, newTimeout, newMaxSize))
    con.commit()
    con.close()

def systemSettings():
    running = True
    while running:
        option = int(input("Enter Option:\n 1 - HTR Model Settings\n 2 - Database Settings\n 3 - Application Settings\n 4 - User Management\n"))
        if option == 1:
            htrModelSettings()
            running = False
        elif option == 2:
            databaseSettings()
            running = False
        elif option == 3:
            applicationSettings()
            running = False
        elif option == 4:
            userManagement()
            running = False
        else:
            running = True


systemSettings()