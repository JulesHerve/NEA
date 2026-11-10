from database import connect_to_db
from OldFunctions.loginSystem import hashPassword, generateSalt
import sqlite3
import os

def viewAccount():
    #The user enters the username of the account they want to view
    formUserName = input("Enter User Name: ") 
    con, cur = connect_to_db('users.db') #Connect to SQLite database
    #SQL statement which retrieves userID, userName and role from users table
    cur.execute("SELECT userID, userName, role FROM users WHERE userName = ?", (formUserName,))
    rows = cur.fetchall() #Retrieves the output as a tuple
    userDetails = rows[0]
    print(userDetails)
    con.close() #Closes connection to database

def addAccount():
    con, cur = connect_to_db('users.db') #Connect to SQLite database
    #Gets the maximum userID from the table
    cur.execute("SELECT MAX(userID) FROM users")
    #Get all of the variables required to create a new account
    userID = cur.fetchall()[0][0]+1
    userName = input("Enter New UserName: ")
    salt = generateSalt()
    hashedPassword = hashPassword("Password123!", salt)
    role = input("Enter User Role: ")
    #SQL statement to create the new account
    cur.execute("INSERT INTO users (userID, userName, hashedPassword, salt, role) VALUES (?, ?, ?, ?, ?)", (userID, userName, hashedPassword, salt, role))
    con.commit()
    con.close()

def editAccount():
    #Enter the userID of the account to be edited
    userID = input("Enter User ID: ")
    #Enter the new variables
    newUserName = input("Ente new username: ")
    newRole = input("Enter new role: ")
    con, cur = connect_to_db('users.db') #Connect to SQLite database
    #SQL statement to update the variables with the new variables
    cur.execute("UPDATE users SET userName = ?, role = ? WHERE userID = ?", (newUserName, newRole, userID,))
    con.commit()
    con.close() #Close connection to SQLite database

def removeAccount():
    #Enter the userID of the account to be edited
    userID = input("Enter User ID: ")
    con, cur = connect_to_db('users.db') #Connect to SQLite database
    #SQL statement to delete the user from the table
    cur.execute("DELETE FROM users WHERE userID = ?", (userID,))
    con.commit()
    con.close() #Close connection to database

def userManagement():
    #Menu for userManagement with all of the options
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
    con, cur = connect_to_db('settings.db') #Connect to SQLite database
    #SQL statement to get htrapiurl and authtoken from settings
    cur.execute("SELECT htrApiUrl, authToken FROM settings")
    rows = cur.fetchall()
    print(rows[0]) #Display settings
    #Get new variables
    newHtrApiUrl = input("Enter new HTR API URL: ")
    newAuthToken = input("Enter new Auth Token: ")
    #SQL statement to update the values
    cur.execute("UPDATE settings SET htrApiUrl = ?, authToken = ?", (newHtrApiUrl, newAuthToken,))
    con.commit()
    con.close() #Close connection to SQLite database

def databaseSettings():
    con, cur = connect_to_db('settings.db') #Connect to SQLite database
    #SQL statement to get databasePath from table
    cur.execute("SELECT databasePath FROM settings")
    rows = cur.fetchall()
    #Display the database path
    print(rows[0])
    #Option to either backup or change database path
    choice = int(input("Change Location (1) Back Up (0) "))
    if choice == 1:
        #New databasepath
        newDatabasePath = input("Enter new Database Path: ")
        #SQL statement to update database path
        cur.execute("UPDATE settings SET databasePath = ?", (newDatabasePath,))
        con.commit()
        con.close() #Close connection to database
    elif choice == 0:
        backup() #backup the tables

def backup():
    #Map of database structures
    db_mapping = [
        ("records.db", "records", "recordsBackup"),
        ("users.db", "users", "usersBackup"),
        ("settings.db", "settings", "settingsBackup"),
        ("versions.db", "versions", "versionsBackup")
    ]
    con, cur = connect_to_db('backup.db') #Connect to SQLite database
    try:
        #Checks if all of the files exist
        for db_file, src_table, backup_table in db_mapping:
            if not os.path.exists(db_file):
                print(f"Skipping: {db_file} (File not found)")
                continue
            cur.execute(f"DROP TABLE IF EXISTS {backup_table};")
            con.commit()
            #Create a connection to the source database and temporary database
            src_con, src_cur = connect_to_db(db_file)
            temp_db = f"temp_{src_table}.db"
            temp_con = sqlite3.connect(temp_db)
            src_con.backup(temp_con)
            src_con.close()
            temp_con.close() #Closes connections to source and temporary database
            #Attaches temporary database to main backup table
            cur.execute("ATTACH DATABASE ? AS temp_src;", (temp_db,))
            cur.execute(f"CREATE TABLE {backup_table} AS SELECT * FROM temp_src.{src_table};")
            cur.execute("DETACH DATABASE temp_src;")
            con.commit()
            #Deletes temporary database
            if os.path.exists(temp_db):
                os.remove(temp_db) 
    #Catches SQLite errors                       
    except sqlite3.Error as e:
        print(f"\nDatabase error encountered: {e}")
    finally:
        con.close()

def applicationSettings():
    con, cur = connect_to_db('settings.db') #Connect to SQLite database
    #SQL statement to retrieve theme, timeout, and max upload size from settings
    cur.execute("SELECT theme, timeout, maxUploadSize FROM settings")
    rows = cur.fetchall()
    print(rows[0]) #Display current application settings
    #Get new variables for application configuration
    newTheme = input("Enter new Theme (Dark, Light, High Contrast): ")
    newTimeout = int(input("Enter new session timeout (minutes): "))
    newMaxSize = int(input("Enter new Maximum Upload Size (MB): "))
    #SQL statement to update application settings
    cur.execute("UPDATE settings SET theme = ?, timeout = ?, maxUploadSize = ?", (newTheme, newTimeout, newMaxSize))
    con.commit()
    con.close() #Close connection to SQLite database

def systemSettings():
    running = True #Used to control the loop
    while running:
        #Display main system settings menu options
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
            running = True #Loop back if an invalid option is entered

systemSettings()