import os
import tkinter as tk
from tkinter import messagebox, simpledialog
from PIL import Image, ImageTk
from database import connect_to_db

#Each status is shown with an icon AND a word, so it does not rely on colour
ICONS = {"Approved": "✔", "Rejected": "✖", "Pending Review": "⏳", "Pending": "●"}

def statusText(status):
    icon = "●"
    if status in ICONS:
        icon = ICONS[status]
    return icon + " " + status


# ---------- database functions (no widgets) ----------

def getDocument(documentID):
    con, cur = connect_to_db("records.db")
    cur.execute("SELECT documentName, filePath, transcription, documentDate, status, comments "
                "FROM records WHERE documentID = ?", (documentID,))
    row = cur.fetchone()
    con.close()
    return row

def SaveFirstVersion(transcription, userID, documentName, filePath, documentDate):
    #Stores a new record and returns its documentID
    con, cur = connect_to_db("records.db")
    cur.execute("SELECT MAX(documentID) FROM records")
    maxID = cur.fetchone()[0]
    if maxID is None:
        maxID = 0
    documentID = int(maxID) + 1
    cur.execute("INSERT INTO records (documentID, documentName, filePath, transcription, documentDate, "
                "status, submittedBy, reviewerID, comments) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (documentID, documentName, filePath, transcription, documentDate, "Pending", userID, "", ""))
    con.commit()
    con.close()
    return documentID

def SaveNewVersion(documentID, newText, oldText, userID):
    #The OLD text goes into versions.db, the NEW text becomes the current transcription
    con, cur = connect_to_db("versions.db")
    cur.execute("SELECT MAX(versionID) FROM versions")          #unique across all documents
    maxVersionID = cur.fetchone()[0]
    cur.execute("SELECT MAX(versionNumber) FROM versions WHERE documentID = ?", (documentID,))   #1, 2, 3 for this document
    maxNumber = cur.fetchone()[0]
    if maxVersionID is None:
        maxVersionID = 0
    if maxNumber is None:
        maxNumber = 0
    cur.execute("INSERT INTO versions (versionID, documentID, versionNumber, transcription, editedBy) "
                "VALUES (?, ?, ?, ?, ?)", (int(maxVersionID) + 1, documentID, int(maxNumber) + 1, oldText, userID))
    con.commit()
    con.close()
    con, cur = connect_to_db("records.db")
    cur.execute("UPDATE records SET transcription = ? WHERE documentID = ?", (newText, documentID))
    con.commit()
    con.close()

def getVersions(documentID):
    #Returns [(versionNumber, transcription), ...] newest first
    con, cur = connect_to_db("versions.db")
    cur.execute("SELECT versionNumber, transcription FROM versions WHERE documentID = ? ORDER BY versionNumber DESC",
                (documentID,))
    rows = cur.fetchall()
    con.close()
    return rows

def changeStatus(documentID, status, reviewerID, comment):
    con, cur = connect_to_db("records.db")
    cur.execute("UPDATE records SET status = ?, reviewerID = ?, comments = ? WHERE documentID = ?",
                (status, reviewerID, comment, documentID))
    con.commit()
    con.close()


# ---------- the side-by-side viewer ----------

class ViewerFrame(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.documentID = None
        self.mode = "edit"       #"edit" for normal use, "review" for archivists
        self.back = "review"     #The frame the Back button returns to
        self.original = ""
        self.matches = []
        self.matchNumber = -1
        self.lastTerm = ""

        self.title = tk.Label(self, font=("Arial", 16))
        self.title.pack(pady=(10, 0))
        self.info = tk.Label(self)
        self.info.pack()
        self.comment = tk.Label(self, fg="red")
        self.comment.pack()

        #Image on the left, text on the right, ONE scrollbar that moves both
        middle = tk.Frame(self)
        middle.pack(fill="both", expand=True, padx=10)
        self.canvas = tk.Canvas(middle, width=450, bg="white")
        self.canvas.pack(side="left", fill="y")
        self.text = tk.Text(middle, wrap="word", width=50)
        self.text.pack(side="left", fill="both", expand=True)
        self.scroll = tk.Scrollbar(middle, command=self.scrollBoth)
        self.scroll.pack(side="left", fill="y")
        self.text.config(yscrollcommand=self.scroll.set)
        self.text.tag_config("hit", background="yellow")
        self.canvas.bind("<MouseWheel>", self.wheel)
        self.text.bind("<MouseWheel>", self.wheel)

        row1 = tk.Frame(self)
        row1.pack(pady=5)
        tk.Button(row1, text="Back", command=self.goBack).pack(side="left", padx=3)
        self.editButton = tk.Button(row1, text="Edit", command=self.startEdit)
        self.editButton.pack(side="left", padx=3)
        self.saveButton = tk.Button(row1, text="Save", command=self.save)
        self.saveButton.pack(side="left", padx=3)
        tk.Button(row1, text="Version History", command=self.history).pack(side="left", padx=3)
        self.submitButton = tk.Button(row1, text="Submit for Review", command=self.submit)
        self.submitButton.pack(side="left", padx=3)
        self.approveButton = tk.Button(row1, text="Approve", command=self.approve)
        self.approveButton.pack(side="left", padx=3)
        self.rejectButton = tk.Button(row1, text="Reject", command=self.reject)
        self.rejectButton.pack(side="left", padx=3)

        row2 = tk.Frame(self)
        row2.pack(pady=(0, 10))
        tk.Label(row2, text="Search:").pack(side="left")
        self.searchBox = tk.Entry(row2, width=20)
        self.searchBox.pack(side="left", padx=3)
        tk.Button(row2, text="Find next", command=self.find).pack(side="left")

    # ----- scrolling both panels together
    def scrollBoth(self, action, amount, unit=None):
        #The scrollbar calls this with ("moveto", position) or ("scroll", number, "units")
        if action == "moveto":
            self.text.yview_moveto(amount)
            self.canvas.yview_moveto(amount)
        else:
            self.text.yview_scroll(amount, unit)
            self.canvas.yview_scroll(amount, unit)

    def wheel(self, event):
        if event.delta > 0:
            self.scrollBoth("scroll", -1, "units")
        else:
            self.scrollBoth("scroll", 1, "units")
        return "break"

    # ----- loading a document
    def refresh(self, data=None):
        #data is [documentID, mode, back]
        if data is not None:
            self.documentID = data[0]
            self.mode = data[1]
            self.back = data[2]
            self.load()

    def load(self):
        name, path, text, date, status, comment = getDocument(self.documentID)
        self.original = text
        self.status = status
        self.title.config(text=name)
        self.info.config(text="Date: " + str(date) + "      Status: " + statusText(status))
        if comment != "":
            self.comment.config(text="Archivist comment: " + comment)
        else:
            self.comment.config(text="")

        self.canvas.delete("all")
        self.canvas.config(scrollregion=(0, 0, 450, 100))
        if os.path.exists(path):
            image = Image.open(path).convert("RGB")
            image.thumbnail((450, 5000))
            self.photo = ImageTk.PhotoImage(image)    #Keep a reference or the picture disappears
            self.canvas.create_image(0, 0, anchor="nw", image=self.photo)
            self.canvas.config(scrollregion=(0, 0, image.width, image.height))
        else:
            self.canvas.create_text(10, 10, anchor="nw", text="Image not found:\n" + str(path))

        self.setText(text)
        self.saveButton.config(state="disabled")
        if self.mode == "review":
            #An archivist is reviewing: they can approve or reject but not edit
            self.editButton.config(state="disabled")
            self.submitButton.config(state="disabled")
            self.approveButton.config(state="normal")
            self.rejectButton.config(state="normal")
        else:
            self.editButton.config(state="normal")
            self.approveButton.config(state="disabled")
            self.rejectButton.config(state="disabled")
            if status == "Pending" or status == "Rejected":
                self.submitButton.config(state="normal")
            else:
                self.submitButton.config(state="disabled")

    def setText(self, text):
        self.text.config(state="normal")
        self.text.delete("1.0", "end")
        self.text.insert("1.0", text)
        self.text.config(state="disabled")      #Read-only until Edit is pressed
        self.text.tag_remove("hit", "1.0", "end")
        self.lastTerm = ""

    def goBack(self):
        self.app.show(self.back)

    # ----- editing
    def startEdit(self):
        self.text.config(state="normal")
        self.saveButton.config(state="normal")

    def save(self):
        newText = self.text.get("1.0", "end-1c")
        if newText.strip() == "":
            messagebox.showwarning("Empty", "The transcription cannot be empty.")
            return
        if newText != self.original:
            SaveNewVersion(self.documentID, newText, self.original, self.app.userID)
            messagebox.showinfo("Saved", "New version saved.")
        self.load()

    # ----- searching the text
    def find(self):
        term = self.searchBox.get()
        if term != self.lastTerm:
            #A new search term: highlight every match
            self.lastTerm = term
            self.text.tag_remove("hit", "1.0", "end")
            self.matches = []
            self.matchNumber = -1
            start = "1.0"
            while term != "":
                position = self.text.search(term, start, stopindex="end", nocase=True)
                if position == "":
                    break
                end = position + "+" + str(len(term)) + "c"
                self.text.tag_add("hit", position, end)
                self.matches.append(position)
                start = end
        if len(self.matches) == 0:
            messagebox.showinfo("Search", "Not found.")
            return
        #Jump to the next match
        self.matchNumber = (self.matchNumber + 1) % len(self.matches)
        self.text.see(self.matches[self.matchNumber])

    # ----- version history
    def history(self):
        versions = getVersions(self.documentID)
        if len(versions) == 0:
            messagebox.showinfo("History", "There are no earlier versions yet.")
            return
        self.versions = versions
        self.historyWindow = tk.Toplevel(self)
        self.historyWindow.title("Version History")
        self.historyList = tk.Listbox(self.historyWindow, width=15)
        self.historyList.pack(side="left", fill="y", padx=5, pady=5)
        self.historyBox = tk.Text(self.historyWindow, width=50, height=12, wrap="word")
        self.historyBox.pack(side="left", padx=5, pady=5)
        for version in versions:
            self.historyList.insert("end", "Version " + str(version[0]))
        self.historyList.bind("<<ListboxSelect>>", self.showVersion)
        tk.Button(self.historyWindow, text="Revert to this version", command=self.revert).pack(side="top", pady=5)

    def showVersion(self, event=None):
        selected = self.historyList.curselection()
        if len(selected) > 0:
            self.historyBox.delete("1.0", "end")
            self.historyBox.insert("1.0", self.versions[selected[0]][1])

    def revert(self):
        selected = self.historyList.curselection()
        if len(selected) > 0:
            oldVersion = self.versions[selected[0]][1]
            SaveNewVersion(self.documentID, oldVersion, self.original, self.app.userID)
            self.historyWindow.destroy()
            self.load()

    # ----- review actions
    def submit(self):
        if messagebox.askyesno("Submit", "Send this transcription for review?"):
            changeStatus(self.documentID, "Pending Review", "", "")
            self.load()

    def approve(self):
        comment = simpledialog.askstring("Approve", "Optional comment:", parent=self)
        if comment is not None:
            changeStatus(self.documentID, "Approved", self.app.userID, comment)
            self.app.show(self.back)

    def reject(self):
        comment = simpledialog.askstring("Reject", "Reason for rejection:", parent=self)
        if comment is None:
            return
        if comment.strip() == "":
            messagebox.showwarning("Comment", "Please give a reason.")
            return
        changeStatus(self.documentID, "Rejected", self.app.userID, comment)
        self.app.show(self.back)


# ---------- the Review and Correction list ----------

class ReviewFrame(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.ids = []        #The documentID of each line in the list

        tk.Label(self, text="Review and Correction", font=("Arial", 18)).pack(pady=10)
        top = tk.Frame(self)
        top.pack()
        self.choice = tk.StringVar(value="mine")
        self.pendingRadio = tk.Radiobutton(top, text="Pending review", variable=self.choice, value="pending", command=self.load)
        self.pendingRadio.pack(side="left", padx=10)
        self.mineRadio = tk.Radiobutton(top, text="My documents", variable=self.choice, value="mine", command=self.load)
        self.mineRadio.pack(side="left", padx=10)
        self.allRadio = tk.Radiobutton(top, text="All documents", variable=self.choice, value="all", command=self.load)
        self.allRadio.pack(side="left", padx=10)

        self.list = tk.Listbox(self, width=100, height=18)
        self.list.pack(fill="both", expand=True, padx=10, pady=10)
        self.list.bind("<Double-1>", self.onDoubleClick)
        tk.Button(self, text="Open", command=self.openSelected).pack(pady=(0, 10))

    def refresh(self, data=None):
        if self.app.role == "Volunteer":
            #Volunteers can only see their own documents
            self.pendingRadio.config(state="disabled")
            self.allRadio.config(state="disabled")
            self.choice.set("mine")
        else:
            self.pendingRadio.config(state="normal")
            self.allRadio.config(state="normal")
            self.choice.set("pending")
        self.load()

    def load(self):
        query = "SELECT documentID, documentName, documentDate, status FROM records"
        params = ()
        if self.choice.get() == "pending":
            query = query + " WHERE status = 'Pending Review'"
        elif self.choice.get() == "mine":
            query = query + " WHERE submittedBy = ?"
            params = (self.app.userID,)
        con, cur = connect_to_db("records.db")
        cur.execute(query + " ORDER BY documentID DESC", params)
        rows = cur.fetchall()
        con.close()
        self.ids = []
        self.list.delete(0, "end")
        for row in rows:
            self.ids.append(row[0])
            self.list.insert("end", str(row[0]) + "   " + row[1] + "   " + str(row[2]) + "   " + statusText(row[3]))

    def onDoubleClick(self, event):
        self.openSelected()

    def openSelected(self):
        selected = self.list.curselection()
        if len(selected) == 0:
            messagebox.showinfo("Open", "Choose a document first.")
            return
        mode = "edit"
        if self.choice.get() == "pending" and self.app.role != "Volunteer":
            mode = "review"
        self.app.show("viewer", [self.ids[selected[0]], mode, "review"])