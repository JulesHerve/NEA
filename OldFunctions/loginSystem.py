import hashlib
import sqlite3
import random

def connect_to_db(databasePath): 
    try:
        with sqlite3.connect(databasePath) as con: #Opens the SQLite database with the databasePath provided
            print(f"Opened SQLite database with version {sqlite3.sqlite_version} successfully.") 
    except sqlite3.OperationalError as e: #Checks for error when opening the database
        print(f"Failed to open database: {e}") 
    cur = con.cursor() #initialises the cursor to be used for executing SQL commands
    return con, cur #Returns con and cur to be used in other functions

def generateSalt():
    saltList = [] #initialises an empty list to store the salt numbers
    for i in range(10):
        saltList.append(str(random.randint(0,9))) #creates a list of 10 random integers (turned to strings) for the salt
        salt = ''.join(saltList) #turns the list of strings into a single string
    return salt

def hashPassword(password, salt):
    passwordSalt = password + salt #combines the entered password and the generated salt
    #hashes the combined password and salt using SHA-256 and returns the hex
    hashedPassword = hashlib.sha256(passwordSalt.encode('utf-8')).hexdigest() 
    return hashedPassword

def storeDetails(userID, username, hashedPassword, salt, role): 
    con, cur = connect_to_db('users.db') #Connects to the SQLite database
    #SQL statement to insert the user details into the users table in the database
    cur.execute("""
        INSERT INTO users (userID, username, hashedPassword, salt, role) 
        VALUES (?, ?, ?, ?, ?) 
    """, (userID, username, hashedPassword, salt, role)) 
    con.commit() #Commits the changes to the database
    con.close() #Closes the connection to the database

def validateInputs(username, password):
    con, cur = connect_to_db('users.db') #Connects to the SQLite database
    #SQL statement to select all users with the same username as the one inputted
    cur.execute("SELECT * FROM users WHERE username = ?", (username,)) 
    count = cur.fetchall() #Fetches all of the results of the SQL query
    con.commit() #Commits the changes to the database
    con.close() #Closes the connection to the database
    if username == "" or password == "": #Checks if either the username or password is empty
        print("Both Fields are Required")
        return False
    if len(count)!=0: #Checks if the username already exists in the database
        print("Username already exists")
        return False
    if len(password) <=7: #Checks if the password is less than or equal to 7 characters
        print("Password must be at least 8 characters long")
        return False
    return True #Returns True if all the input validation checks pass

def register():    
    valid = False #Used to control the loop until the user has entered valid inputs
    con, cur = connect_to_db('users.db') #Connects to the SQLite database
    while not valid:
        username = input("Enter a username: ") #Prompts the user to enter a username
        password = input("Enter a password: ") #Prompts the user to enter a password
        valid = validateInputs(username, password) #Validates inputs
    salt = generateSalt() #Generates random salt
    hashed_password = hashPassword(password, salt) #hashes the password with the generated salt
    cur.execute("SELECT userID FROM users") #Selects all userIDs from the users table
    rows = cur.fetchall()[-1] 
    maxUserID = int(rows[-1]) #Gets the last userID in the database and converts it to an integer
    userID = maxUserID + 1 #Increments the userID by 1 to create a new unique userID
    con.commit() #Commits the changes to the database
    con.close() #Closes the connection to the database
    #Stores the user details in the database with the default role of 'volunteer'
    storeDetails(userID, username, hashed_password, salt, 'volunteer') 

def signIn():
    MAX_ATTEMPTS = 3 #Sets the maximum number of login attempts allowed
    attempts = 0 #Initialises the attempts counter
    finished = False #Controls the loop until the user has logged in or exceed the login attempt limit
    con, cur = connect_to_db('users.db') #Connects to the SQLite database
    while attempts < MAX_ATTEMPTS:
        username = input("Enter Username: ") #Prompts the user to enter their username
        #Fetches the salt associated with the entered username from the database
        cur.execute("SELECT salt FROM users WHERE username = ?", (username,)) 
        row = cur.fetchone() #Fetches the first row of the result
        salt=str(row[0]) #Converts the salt to a string
        inputHashedPassword = hashPassword(input("Enter Password: "), salt) #Hashes the entered password with the fetched salt
        #Fetches the hashed password associated with the entered username from the database
        cur.execute("SELECT hashedPassword FROM users WHERE username = ?", (username,))
        row = cur.fetchone() #Fetches the first row of the result
        hashedPassword = str(row[0]) #Converts the hashed password to a string
        if inputHashedPassword == hashedPassword: #Compares entered hashed password with the stored hashed password
            finished = True #Sets finished to True to exit the loop
            print("Login Successful")
        else:
            attempts+=1 #Increments the attempts counter
            print("Incorrect Details")
    if not finished: #Checks if the user has exceeded the maximum number of login attempts
        print("Too Many Login Attempts")
    con.commit() #Commits the changes to the database
    con.close() #Closes the connection to the database


def loginSystem():
    chosen=False #Used to control the loop until the user has chosen an option
    while not chosen: 
        button = int(input("1 (Register) or 0 (Sign-In): ")) #Boolean to determine which function to call
        if button: 
            register() #if button is true, call register function
            chosen=True #ends the while loop
        elif not button: 
            signIn() #if button is false, call signIn function
            chosen=True #ends the while loop
        else: 
            chosen=False  
    
if __name__ == "__main__":
    loginSystem() 