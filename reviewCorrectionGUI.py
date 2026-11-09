import os
import tkinter as tk
from tkinter import messagebox, simpledialog
from PIL import Image, ImageTk
from database import connect_to_db


def SaveFirstVersion(transcription, userID, documentName, filePath, documentDate):
    con, cur = connect_to_db("records.db") #Connects to the records database
    cur.execute("SELECT MAX(documentID) FROM records") #Gets the highest documentID
    maxID = cur.fetchone()[0]
    if maxID is None: #If there are no records
        maxID = 0
    documentID = int(maxID) + 1 #The new documentID is incremented by 1
    #Inserts the new record with the status "Pending" and no reviewerID or comment
    cur.execute("INSERT INTO records (documentID, documentName, filePath, transcription, documentDate, "
                "status, submittedBy, reviewerID, comments) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (documentID, documentName, filePath, transcription, documentDate, "Pending", userID, "", ""))
    con.commit() #Saves the changes
    con.close() #Closes the connection
    return documentID

def getDocument(documentID):
    con, cur = connect_to_db("records.db")
    cur.execute("SELECT documentName, filePath, transcription, documentDate, status, comments "
                "FROM records WHERE documentID = ?", (documentID,))
    row = cur.fetchone() #Gets the one matching record
    con.close()
    return row

def SaveNewVersion(documentID, newText, oldText, userID):
    con, cur = connect_to_db("versions.db")
    cur.execute("SELECT MAX(versionID) FROM versions") #Highest versionID across all documents
    maxVersionID = cur.fetchone()[0]
    #Highest version number for this document
    cur.execute("SELECT MAX(versionNumber) FROM versions WHERE documentID = ?", (documentID,))
    maxNumber = cur.fetchone()[0]
    if maxVersionID is None: #If there are no versions
        maxVersionID = 0
    if maxNumber is None: #If this document has no versions
        maxNumber = 0
    #Stores the old text as a new version
    cur.execute("INSERT INTO versions (versionID, documentID, versionNumber, transcription, editedBy) "
                "VALUES (?, ?, ?, ?, ?)", (int(maxVersionID) + 1, documentID, int(maxNumber) + 1, oldText, userID))
    con.commit()
    con.close()
    con, cur = connect_to_db("records.db")
    #Replaces the current transcription in the records database with the new text
    cur.execute("UPDATE records SET transcription = ? WHERE documentID = ?", (newText, documentID))
    con.commit()
    con.close()

def getVersions(documentID):
    #Returns the version number and text of every old version of a document, newest first
    con, cur = connect_to_db("versions.db")
    cur.execute("SELECT versionNumber, transcription FROM versions WHERE documentID = ? ORDER BY versionNumber DESC",
                (documentID,))
    rows = cur.fetchall()
    con.close()
    return rows

def changeStatus(documentID, status, reviewerID, comment):
    #Changes the status of a document and stores who reviewed it and their comment
    con, cur = connect_to_db("records.db")
    cur.execute("UPDATE records SET status = ?, reviewerID = ?, comments = ? WHERE documentID = ?",
                (status, reviewerID, comment, documentID))
    con.commit()
    con.close()


class ViewerFrame(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.documentID = None #The document being looked at
        self.mode = "edit" #"edit" for normal use or "review" for archivists
        self.back = "review" #The frame the back button returns to
        self.original = "" #The text before any edits
        self.matches = [] #The positions of the search results
        self.matchNumber = -1 #Which search result the user is on
        self.lastTerm = "" #The last term that was searched for

        #Creates the labels at the top for the title, date and status, and the archivist's comment
        self.title = tk.Label(self, font=("Arial", 16))
        self.title.pack(pady=(10, 0))
        self.info = tk.Label(self)
        self.info.pack()
        self.comment = tk.Label(self, fg="red")
        self.comment.pack()

        middle = tk.Frame(self) #Creates a frame to hold the image, text and scrollbar
        middle.pack(fill="both", expand=True, padx=10)
        self.canvas = tk.Canvas(middle, width=450, bg="white") #Creates the canvas which shows the image
        self.canvas.pack(side="left", fill="y")
        self.text = tk.Text(middle, wrap="word", width=50) #Creates the text box which shows the transcription
        self.text.pack(side="left", fill="both", expand=True)
        #Creates one scrollbar which moves both the image and the text using the scrollBoth method
        self.scroll = tk.Scrollbar(middle, command=self.scrollBoth)
        self.scroll.pack(side="left", fill="y")
        self.text.config(yscrollcommand=self.scroll.set) #Makes the scrollbar follow the text box
        self.text.tag_config("hit", background="yellow") #Search results are highlighted yellow
        #Links the mouse wheel to the wheel method so both scroll together
        self.canvas.bind("<MouseWheel>", self.wheel)
        self.text.bind("<MouseWheel>", self.wheel)

        #Creates the row of buttons and links each one to its method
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

        #Creates the search box and the find next button
        row2 = tk.Frame(self)
        row2.pack(pady=(0, 10))
        tk.Label(row2, text="Search:").pack(side="left")
        self.searchBox = tk.Entry(row2, width=20)
        self.searchBox.pack(side="left", padx=3)
        tk.Button(row2, text="Find next", command=self.find).pack(side="left")

    def scrollBoth(self, action, amount, unit=None):
        #Scrolls the text and the image together
        if action == "moveto": #The scrollbar was dragged
            self.text.yview_moveto(amount)
            self.canvas.yview_moveto(amount)
        else: #The scrollbar arrows were used
            self.text.yview_scroll(amount, unit)
            self.canvas.yview_scroll(amount, unit)

    def wheel(self, event):
        #Scrolls both up or down when the mouse wheel is used
        if event.delta > 0:
            self.scrollBoth("scroll", -1, "units") #Scroll up
        else:
            self.scrollBoth("scroll", 1, "units") #Scroll down
        return "break" #Stops the default scrolling so it doesn't happen twice

    def refresh(self, data=None):
        #data is [documentID, mode, back]
        if data is not None:
            self.documentID = data[0]
            self.mode = data[1]
            self.back = data[2]
            self.load() #Loads the document

    def load(self):
        #Gets the document and shows it on the screen
        name, path, text, date, status, comment = getDocument(self.documentID)
        self.original = text #Stores the text so changes can be detected
        self.status = status
        self.title.config(text=name) #Shows the document name as the title
        self.info.config(text="Date: " + str(date) + "      Status: " + status)
        if comment != "": #Only shows the comment if there is one
            self.comment.config(text="Archivist comment: " + comment)
        else:
            self.comment.config(text="")

        self.canvas.delete("all") #Empties the canvas
        self.canvas.config(scrollregion=(0, 0, 450, 100)) #Default scroll area
        if os.path.exists(path): #If the image file exists
            image = Image.open(path).convert("RGB") #Opens the image
            image.thumbnail((450, 5000))
            self.photo = ImageTk.PhotoImage(image) 
            self.canvas.create_image(0, 0, anchor="nw", image=self.photo) #Displays the image
            self.canvas.config(scrollregion=(0, 0, image.width, image.height)) #Scroll area is the size of the image
        else: #If the image can't be found, show a message instead
            self.canvas.create_text(10, 10, anchor="nw", text="Image not found:\n" + str(path))

        self.setText(text) #Shows the transcription
        self.saveButton.config(state="disabled") #Save is disabled until Edit is pressed
        #Sets which buttons can be used depending on the mode
        if self.mode == "review": #An archivist is reviewing so they can approve or reject but not edit
            self.editButton.config(state="disabled")
            self.submitButton.config(state="disabled")
            self.approveButton.config(state="normal")
            self.rejectButton.config(state="normal")
        else:
            self.editButton.config(state="normal")
            self.approveButton.config(state="disabled")
            self.rejectButton.config(state="disabled")
            #A document can only be submitted if it is pending or has been rejected
            if status == "Pending" or status == "Rejected":
                self.submitButton.config(state="normal")
            else:
                self.submitButton.config(state="disabled")

    def setText(self, text):
        #Puts the text in the text box and makes it read only
        self.text.config(state="normal") #Unlocks the text box so it can be changed
        self.text.delete("1.0", "end") #Empties the text box
        self.text.insert("1.0", text) #Inserts the new text
        self.text.config(state="disabled") #Locks the text box until Edit is pressed
        self.text.tag_remove("hit", "1.0", "end") #Removes any search highlights
        self.lastTerm = "" #Resets the last search term

    def goBack(self):
        self.app.show(self.back) #Opens the frame the user came from

    def startEdit(self):
        self.text.config(state="normal") #Unlocks the text box so it can be edited
        self.saveButton.config(state="normal") #Enables the save button

    def save(self):
        newText = self.text.get("1.0", "end-1c") #Gets the text from the text box
        if newText.strip() == "": #If the text box is empty
            messagebox.showwarning("Empty", "The transcription cannot be empty.")
            return
        if newText != self.original: #Only saves a new version if something changed
            SaveNewVersion(self.documentID, newText, self.original, self.app.userID)
            messagebox.showinfo("Saved", "New version saved.")
        self.load() #Reloads the document

    def find(self):
        #Highlights every match of the search term and jumps to the next one
        term = self.searchBox.get()
        if term != self.lastTerm: #If it is a new search term
            self.lastTerm = term
            self.text.tag_remove("hit", "1.0", "end") #Removes the old highlights
            self.matches = [] #Empties the list of results
            self.matchNumber = -1
            start = "1.0" #Starts searching from the beginning
            while term != "":
                #Finds the next match, ignoring upper and lower case
                position = self.text.search(term, start, stopindex="end", nocase=True)
                if position == "": #If there are no more matches
                    break
                end = position + "+" + str(len(term)) + "c" #The position of the end of the match
                self.text.tag_add("hit", position, end) #Highlights the match
                self.matches.append(position) #Stores the position
                start = end #Carries on searching after this match
        if len(self.matches) == 0: #If nothing was found
            messagebox.showinfo("Search", "Not found.")
            return
        #Moves to the next match and goes back to the first one after the last
        self.matchNumber = (self.matchNumber + 1) % len(self.matches)
        self.text.see(self.matches[self.matchNumber]) #Scrolls the text to the match

    def history(self):
        versions = getVersions(self.documentID)
        if len(versions) == 0: #If the document has never been edited
            messagebox.showinfo("History", "There are no earlier versions yet.")
            return
        self.versions = versions
        self.historyWindow = tk.Toplevel(self) #Creates a new window
        self.historyWindow.title("Version History")
        #Creates the list of versions on the left
        self.historyList = tk.Listbox(self.historyWindow, width=15)
        self.historyList.pack(side="left", fill="y", padx=5, pady=5)
        #Creates the text box which previews the selected version
        self.historyBox = tk.Text(self.historyWindow, width=50, height=12, wrap="word")
        self.historyBox.pack(side="left", padx=5, pady=5)
        for version in versions: #Adds each version number to the list
            self.historyList.insert("end", "Version " + str(version[0]))
        self.historyList.bind("<<ListboxSelect>>", self.showVersion) #Previews a version when it is clicked
        #Creates the revert button
        tk.Button(self.historyWindow, text="Revert to this version", command=self.revert).pack(side="top", pady=5)

    def showVersion(self, event=None):
        #Shows the text of the selected version in the preview box
        selected = self.historyList.curselection()
        if len(selected) > 0: #If a version is selected
            self.historyBox.delete("1.0", "end")
            self.historyBox.insert("1.0", self.versions[selected[0]][1])

    def revert(self):
        #Makes the selected old version the current transcription
        selected = self.historyList.curselection()
        if len(selected) > 0: #If a version is selected
            oldVersion = self.versions[selected[0]][1] #The text of the selected version
            #Saves the current text as a version so the revert is kept in the history
            SaveNewVersion(self.documentID, oldVersion, self.original, self.app.userID)
            self.historyWindow.destroy() #Closes the history window
            self.load() #Reloads the document

    def submit(self):
        #Sends the transcription to be reviewed by an archivist
        if messagebox.askyesno("Submit", "Send this transcription for review?"):
            changeStatus(self.documentID, "Pending Review", "", "")
            self.load()

    def approve(self):
        comment = simpledialog.askstring("Approve", "Optional comment:", parent=self) #Asks for a comment
        if comment is not None: #If the user didn't cancel
            changeStatus(self.documentID, "Approved", self.app.userID, comment)
            self.app.show(self.back) #Goes back to the list

    def reject(self):
        comment = simpledialog.askstring("Reject", "Reason for rejection:", parent=self) #Asks for the reason
        if comment is None: #If the user cancelled
            return
        if comment.strip() == "": #A reason is required
            messagebox.showwarning("Comment", "Please give a reason.")
            return
        changeStatus(self.documentID, "Rejected", self.app.userID, comment)
        self.app.show(self.back) #Goes back to the list


class ReviewFrame(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.ids = [] #The documentID of each row in the list

        tk.Label(self, text="Review and Correction", font=("Arial", 18)).pack(pady=10)
        top = tk.Frame(self) #Creates a frame to hold the option buttons
        top.pack()
        self.choice = tk.StringVar(value="mine") #Stores which option button is selected
        #Creates the three option buttons which reload the list when they are pressed
        self.pendingRadio = tk.Radiobutton(top, text="Pending review", variable=self.choice, value="pending", command=self.load)
        self.pendingRadio.pack(side="left", padx=10)
        self.mineRadio = tk.Radiobutton(top, text="My documents", variable=self.choice, value="mine", command=self.load)
        self.mineRadio.pack(side="left", padx=10)
        self.allRadio = tk.Radiobutton(top, text="All documents", variable=self.choice, value="all", command=self.load)
        self.allRadio.pack(side="left", padx=10)

        #Creates the list of documents and opens one when it is double clicked
        self.list = tk.Listbox(self, width=100, height=18)
        self.list.pack(fill="both", expand=True, padx=10, pady=10)
        self.list.bind("<Double-1>", self.onDoubleClick)
        tk.Button(self, text="Open", command=self.openSelected).pack(pady=(0, 10)) #Creates the open button

    def refresh(self, data=None):
        if self.app.role == "Volunteer": #Volunteers can only see their own documents
            self.pendingRadio.config(state="disabled")
            self.allRadio.config(state="disabled")
            self.choice.set("mine")
        else: #Everyone else can see all three lists and starts on pending review
            self.pendingRadio.config(state="normal")
            self.allRadio.config(state="normal")
            self.choice.set("pending")
        self.load() #Fills the list

    def load(self):
        #Fills the list with the documents for the selected option button
        query = "SELECT documentID, documentName, documentDate, status FROM records"
        params = ()
        if self.choice.get() == "pending": #Only documents waiting to be reviewed
            query = query + " WHERE status = 'Pending Review'"
        elif self.choice.get() == "mine": #Only documents submitted by this user
            query = query + " WHERE submittedBy = ?"
            params = (self.app.userID,)
        con, cur = connect_to_db("records.db")
        cur.execute(query + " ORDER BY documentID DESC", params) #Newest first
        rows = cur.fetchall()
        con.close()
        self.ids = [] #Empties the list of IDs
        self.list.delete(0, "end") #Empties the list box
        for row in rows:
            self.ids.append(row[0]) #Stores the documentID so the row can be matched to its document
            #Adds a row showing the ID, name, date and status
            self.list.insert("end", str(row[0]) + "   " + row[1] + "   " + str(row[2]) + "   " + row[3])

    def onDoubleClick(self, event):
        self.openSelected() #Opens the document that was double clicked

    def openSelected(self):
        selected = self.list.curselection() #Gets the selected row
        if len(selected) == 0: #If no row is selected
            messagebox.showinfo("Open", "Choose a document first.")
            return
        mode = "edit"
        #Archivists reviewing the pending list open the document in review mode
        if self.choice.get() == "pending" and self.app.role != "Volunteer":
            mode = "review"
        #Opens the viewer with the documentID, the mode and the frame to go back to
        self.app.show("viewer", [self.ids[selected[0]], mode, "review"])