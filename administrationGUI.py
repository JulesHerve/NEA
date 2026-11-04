import os
import shutil
import tkinter as tk
from datetime import datetime
from tkinter import messagebox
from database import connect_to_db
from loginSystemGUI import hashPassword, generateSalt

DEFAULT_PASSWORD = "Password123!"


class AdminFrame(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.userIDs = []     #The userID of each line in the user list

        tk.Label(self, text="Administration", font=("Arial", 18)).grid(row=0, column=0, columnspan=2, pady=10)

        # ----- HTR model settings
        htr = tk.LabelFrame(self, text="HTR model", padx=10, pady=10)
        htr.grid(row=1, column=0, padx=10, pady=5, sticky="nsew")
        tk.Label(htr, text="API URL").grid(row=0, column=0, sticky="e")
        self.url = tk.Entry(htr, width=35)
        self.url.grid(row=0, column=1)
        tk.Label(htr, text="Auth token").grid(row=1, column=0, sticky="e")
        self.token = tk.Entry(htr, width=35, show="*")
        self.token.grid(row=1, column=1)
        tk.Button(htr, text="Save", command=self.saveHtr).grid(row=2, column=1, sticky="e", pady=5)

        # ----- database settings
        database = tk.LabelFrame(self, text="Database", padx=10, pady=10)
        database.grid(row=2, column=0, padx=10, pady=5, sticky="nsew")
        tk.Label(database, text="Location").grid(row=0, column=0, sticky="e")
        self.path = tk.Entry(database, width=35)
        self.path.grid(row=0, column=1)
        tk.Button(database, text="Save location", command=self.savePath).grid(row=1, column=1, sticky="e", pady=5)
        tk.Label(database, text="Backup name").grid(row=2, column=0, sticky="e")
        self.backupName = tk.Entry(database, width=35)
        self.backupName.insert(0, "backup")
        self.backupName.grid(row=2, column=1)
        tk.Button(database, text="Back up now", command=self.backup).grid(row=3, column=1, sticky="e", pady=5)

        # ----- application settings
        application = tk.LabelFrame(self, text="Application", padx=10, pady=10)
        application.grid(row=3, column=0, padx=10, pady=5, sticky="nsew")
        tk.Label(application, text="Session timeout (minutes)").grid(row=0, column=0, sticky="e")
        self.timeout = tk.Entry(application, width=10)
        self.timeout.grid(row=0, column=1, sticky="w")
        tk.Label(application, text="Maximum upload size (MB)").grid(row=1, column=0, sticky="e")
        self.maxSize = tk.Entry(application, width=10)
        self.maxSize.grid(row=1, column=1, sticky="w")
        tk.Button(application, text="Save", command=self.saveApplication).grid(row=2, column=1, sticky="e", pady=5)

        # ----- user management
        users = tk.LabelFrame(self, text="User management", padx=10, pady=10)
        users.grid(row=1, column=1, rowspan=3, padx=10, pady=5, sticky="nsew")
        self.list = tk.Listbox(users, width=40, height=10)
        self.list.pack()
        self.list.bind("<<ListboxSelect>>", self.onSelectUser)
        form = tk.Frame(users)
        form.pack(pady=5)
        tk.Label(form, text="Username").grid(row=0, column=0)
        self.username = tk.Entry(form, width=20)
        self.username.grid(row=0, column=1)
        tk.Label(form, text="Role").grid(row=1, column=0)
        self.role = tk.StringVar(value="Volunteer")
        tk.OptionMenu(form, self.role, "Volunteer", "Archivist", "Administrator").grid(row=1, column=1, sticky="w")
        buttons = tk.Frame(users)
        buttons.pack()
        tk.Button(buttons, text="Add", command=self.addUser).pack(side="left", padx=3)
        tk.Button(buttons, text="Update", command=self.updateUser).pack(side="left", padx=3)
        tk.Button(buttons, text="Remove", command=self.removeUser).pack(side="left", padx=3)
        tk.Label(users, text="New accounts get the password " + DEFAULT_PASSWORD).pack(pady=5)

    def refresh(self, data=None):
        if self.app.role != "Administrator":
            messagebox.showerror("Access denied", "Only administrators can use this page.")
            self.app.show("menu")
            return
        con, cur = connect_to_db("settings.db")
        cur.execute("SELECT htrApiUrl, authToken, databasePath, timeout, maxUploadSize FROM settings")
        row = cur.fetchone()
        con.close()
        self.url.delete(0, "end")
        self.url.insert(0, str(row[0]))
        self.token.delete(0, "end")
        self.token.insert(0, str(row[1]))
        self.path.delete(0, "end")
        self.path.insert(0, str(row[2]))
        self.timeout.delete(0, "end")
        self.timeout.insert(0, str(row[3]))
        self.maxSize.delete(0, "end")
        self.maxSize.insert(0, str(row[4]))
        self.loadUsers()

    # ----- settings
    def runSQL(self, sql, values):
        con, cur = connect_to_db("settings.db")
        cur.execute(sql, values)
        con.commit()
        con.close()

    def saveHtr(self):
        if self.url.get().strip() == "" or self.token.get().strip() == "":
            messagebox.showwarning("HTR", "Both boxes are required.")
            return
        self.runSQL("UPDATE settings SET htrApiUrl = ?, authToken = ?", (self.url.get().strip(), self.token.get().strip()))
        messagebox.showinfo("Saved", "HTR settings saved.")

    def savePath(self):
        if self.path.get().strip() == "":
            messagebox.showwarning("Database", "Enter a location.")
            return
        self.runSQL("UPDATE settings SET databasePath = ?", (self.path.get().strip(),))
        messagebox.showinfo("Saved", "Database location saved.")

    def saveApplication(self):
        if not (self.timeout.get().isdigit() and self.maxSize.get().isdigit()):
            messagebox.showwarning("Application", "Both values must be whole numbers.")
            return
        timeout = int(self.timeout.get())
        maxSize = int(self.maxSize.get())
        if timeout < 1 or timeout > 240 or maxSize < 1:
            messagebox.showwarning("Application", "Timeout must be 1 to 240 minutes and the size at least 1 MB.")
            return
        self.runSQL("UPDATE settings SET timeout = ?, maxUploadSize = ?", (timeout, maxSize))
        messagebox.showinfo("Saved", "Application settings saved.")

    def backup(self):
        #Copies the four database files into a new folder named with the date and time
        name = self.backupName.get().strip()
        if name == "":
            name = "backup"
        folder = os.path.join("backups", name + "_" + datetime.now().strftime("%Y-%m-%d_%H-%M-%S"))
        os.makedirs(folder)
        for file in ("users.db", "records.db", "settings.db", "versions.db"):
            if os.path.exists(file):
                shutil.copy(file, folder)
        messagebox.showinfo("Backup", "Backup saved in " + folder)

    # ----- users
    def loadUsers(self):
        con, cur = connect_to_db("users.db")
        cur.execute("SELECT userID, username, role FROM users ORDER BY userID")
        rows = cur.fetchall()
        con.close()
        self.userIDs = []
        self.list.delete(0, "end")
        for row in rows:
            self.userIDs.append(row[0])
            self.list.insert("end", str(row[0]) + "   " + str(row[1]) + "   (" + row[2] + ")")

    def onSelectUser(self, event=None):
        selected = self.list.curselection()
        if len(selected) > 0:
            con, cur = connect_to_db("users.db")
            cur.execute("SELECT username, role FROM users WHERE userID = ?", (self.userIDs[selected[0]],))
            row = cur.fetchone()
            con.close()
            self.username.delete(0, "end")
            self.username.insert(0, str(row[0]))
            self.role.set(row[1])

    def usernameTaken(self, username, ignoreID):
        con, cur = connect_to_db("users.db")
        cur.execute("SELECT userID FROM users WHERE username = ?", (username,))
        rows = cur.fetchall()
        con.close()
        for row in rows:
            if str(row[0]) != str(ignoreID):
                return True
        return False

    def countAdministrators(self):
        con, cur = connect_to_db("users.db")
        cur.execute("SELECT COUNT(*) FROM users WHERE role = 'Administrator'")
        count = cur.fetchone()[0]
        con.close()
        return count

    def addUser(self):
        username = self.username.get().strip()
        if username == "":
            messagebox.showwarning("Users", "Enter a username.")
            return
        if self.usernameTaken(username, None):
            messagebox.showwarning("Users", "That username already exists.")
            return
        salt = generateSalt()
        con, cur = connect_to_db("users.db")
        cur.execute("SELECT MAX(userID) FROM users")
        maxID = cur.fetchone()[0]
        if maxID is None:
            maxID = 0
        cur.execute("INSERT INTO users (userID, username, hashedPassword, salt, role) VALUES (?, ?, ?, ?, ?)",
                    (int(maxID) + 1, username, hashPassword(DEFAULT_PASSWORD, salt), salt, self.role.get()))
        con.commit()
        con.close()
        self.loadUsers()

    def updateUser(self):
        selected = self.list.curselection()
        if len(selected) == 0:
            messagebox.showinfo("Users", "Choose a user in the list first.")
            return
        userID = self.userIDs[selected[0]]
        username = self.username.get().strip()
        if username == "" or self.usernameTaken(username, userID):
            messagebox.showwarning("Users", "Enter a username that is not already used.")
            return
        con, cur = connect_to_db("users.db")
        cur.execute("SELECT role FROM users WHERE userID = ?", (userID,))
        oldRole = cur.fetchone()[0]
        con.close()
        if oldRole == "Administrator" and self.role.get() != "Administrator" and self.countAdministrators() <= 1:
            messagebox.showwarning("Users", "There must always be one administrator.")
            return
        con, cur = connect_to_db("users.db")
        cur.execute("UPDATE users SET username = ?, role = ? WHERE userID = ?", (username, self.role.get(), userID))
        con.commit()
        con.close()
        self.loadUsers()

    def removeUser(self):
        selected = self.list.curselection()
        if len(selected) == 0:
            messagebox.showinfo("Users", "Choose a user in the list first.")
            return
        userID = self.userIDs[selected[0]]
        con, cur = connect_to_db("users.db")
        cur.execute("SELECT role FROM users WHERE userID = ?", (userID,))
        role = cur.fetchone()[0]
        con.close()
        if str(userID) == str(self.app.userID):
            messagebox.showwarning("Users", "You cannot remove your own account.")
        elif role == "Administrator" and self.countAdministrators() <= 1:
            messagebox.showwarning("Users", "There must always be one administrator.")
        elif messagebox.askyesno("Remove", "Remove this account?"):
            con, cur = connect_to_db("users.db")
            cur.execute("DELETE FROM users WHERE userID = ?", (userID,))
            con.commit()
            con.close()
            self.loadUsers()