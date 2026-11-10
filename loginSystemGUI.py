import hashlib
import random
import tkinter as tk
from OldFunctions.loginSystem import connect_to_db, storeDetails

def generateSalt():
    saltList = [] #initialises an empty list to store the salt numbers
    for i in range(10):
        saltList.append(str(random.randint(0,9))) #creates a list of 10 random integers (turned to strings) for the salt
        salt = ''.join(saltList) #turns the list of strings into a single string
    return salt

def hashPassword(password, salt):
    passwordSalt = password + str(salt) #combines the entered password and the generated salt
    #hashes the combined password and salt using SHA-256 and returns the hex
    hashedPassword = hashlib.sha256(passwordSalt.encode('utf-8')).hexdigest() 
    return hashedPassword

def register(username, password):
    con, cur = connect_to_db('users.db') #Connects to the SQLite database
    if username == "" or password == "": #Both boxes must be filled in
        con.close()
        return "Both fields are required"
    if len(password) < 8: #Password must be at least 8 characters
        con.close()
        return "Password must be at least 8 characters"
    cur.execute("SELECT userID FROM users WHERE username = ?", (username,)) #Looks for the username
    if cur.fetchone() is not None:
        con.close()
        return "That username already exists"
    salt = generateSalt() #Generates random salt
    hashed_password = hashPassword(password, salt) #hashes the password with the generated salt
    cur.execute("SELECT MAX(userID) FROM users") #Gets the highest userID in the table
    maxUserID = cur.fetchone()[0]
    if maxUserID is None:
        maxUserID = 0
    userID = int(maxUserID) + 1 #Increments the userID by 1 to create a new unique userID
    con.close() #Closes the connection to the database
    #Stores the user details in the database with the default role of 'Volunteer'
    storeDetails(userID, username, hashed_password, salt, 'Volunteer')
    return None

def signIn(username, password):
    con, cur = connect_to_db('users.db') #Connects to the SQLite database
    #Fetches the details associated with the entered username from the database
    cur.execute("SELECT userID, salt, hashedPassword, role FROM users WHERE username = ?", (username,))
    row = cur.fetchone() #Fetches the first row of the result
    con.close() #Closes the connection to the database
    if row is None:
        return None
    salt = str(row[1])
    inputHashedPassword = hashPassword(password, salt) #Hashes the entered password with the fetched salt
    if inputHashedPassword == str(row[2]): #Compares entered hashed password with the stored hashed password
        return row[0], row[3] #Returns the userID and role
    return None

class LoginFrame(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.attempts = 0 #Controls the number of sign-in attempts
        tk.Label(self, text="Archives").pack(pady=(80, 20))
        tk.Label(self, text="Username").pack() #Label for username textbox
        self.username = tk.Entry(self, width=25) #Textbox for the username
        self.username.pack()
        tk.Label(self, text="Password").pack() #Label for password textbox
        self.password = tk.Entry(self, width=25) #Textbox for the password
        self.password.pack()
        self.message = tk.Label(self, text="") #Placeholder for error/success messages
        self.message.pack(pady=10)
        #Sign-In Button which triggers the onSignIn method
        self.signInButton = tk.Button(self, text="Sign In", width=15, command=self.onSignIn)
        self.signInButton.pack()
        #Register Button which triggers the onRegister method
        tk.Button(self, text="Register", width=15, command=self.onRegister).pack(pady=5)

    def refresh(self, data=None):
        self.username.delete(0, "end")
        self.password.delete(0, "end")
        self.message.config(text="")

    def onSignIn(self):
        username = self.username.get().strip()
        result = signIn(username, self.password.get())
        if result is not None: #If attempt is successful
            self.attempts = 0 #Reset attempt counter
            #Tells the App what user is logged in
            self.app.login(result[0], username, result[1])
        else:
            self.attempts = self.attempts + 1 #Increments number of attempts
            #Displays error message
            self.message.config(text="Incorrect details", fg="red")
            if self.attempts >= 3:
                #Lock the button for 30 seconds
                self.signInButton.config(state="disabled")
                self.message.config(text="Too many attempts. Wait 30 seconds.", fg="red")
                self.attempts = 0
                self.after(30000, self.unlock)

    def unlock(self):
        self.signInButton.config(state="normal")

    def onRegister(self):
        #Reads the text boxes, registers the user and gets any errors
        error = register(self.username.get().strip(), self.password.get())
        if error is None: #If the register is successful
            self.message.config(text="Account created. You can sign in.", fg="green")
        else: #If the register is unsuccessful
            self.message.config(text=error, fg="red")