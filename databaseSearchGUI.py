import tkinter as tk
from tkinter import messagebox
from database import connect_to_db


def calculateResults(stats):
    approved = 0
    rejected = 0
    notReviewed = 0
    for status in stats:
        if status == "Approved":
            approved = approved + 1
        elif status == "Rejected":
            rejected = rejected + 1
        else: #Anything else has not been reviewed yet
            notReviewed = notReviewed + 1
    return len(stats), approved, rejected, notReviewed #len(stats) is the number submitted

def getDashboard(userID, role):
    #Returns the text for the progress dashboard. The role decides which documents are counted
    con, cur = connect_to_db("records.db")
    if role == "Volunteer": #Volunteers see the documents they submitted
        cur.execute("SELECT status FROM records WHERE submittedBy = ?", (userID,))
        title = "Your submissions"
    elif role == "Archivist": #Archivists see the documents they reviewed
        cur.execute("SELECT status FROM records WHERE reviewerID = ?", (userID,))
        title = "Documents you have reviewed"
    else: #Administrators see every document
        cur.execute("SELECT status FROM records")
        title = "All documents"
    statuses = [] #Creates a list of the statuses
    for row in cur.fetchall():
        statuses.append(row[0])
    waiting = 0
    if role == "Archivist": #Archivists also see how many documents are waiting for review
        cur.execute("SELECT COUNT(*) FROM records WHERE status = 'Pending Review'")
        waiting = cur.fetchone()[0]
    con.close()
    submitted, approved, rejected, notReviewed = calculateResults(statuses) #Counts each kind of status
    #Builds the text to display one line at a time
    lines = title + "\n\n"
    if role == "Archivist":
        lines = lines + "Waiting for review: " + str(waiting) + "\n"
        lines = lines + "Reviewed: " + str(submitted) + "\n"
    else:
        lines = lines + "Submitted: " + str(submitted) + "\n"
    lines = lines + "Approved: " + str(approved) + "\n"
    lines = lines + "Rejected: " + str(rejected) + "\n"
    if role != "Archivist": #Archivists only see documents they have already reviewed
        lines = lines + "Not reviewed: " + str(notReviewed)
    return lines


class SearchFrame(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.ids = [] #The documentID of each row in the list

        tk.Label(self, text="Database and Search", font=("Arial", 18)).pack(pady=10)

        form = tk.Frame(self) #Creates a frame to hold the search form
        form.pack()
        tk.Label(form, text="Name contains").grid(row=0, column=0, padx=5)
        tk.Label(form, text="Document ID").grid(row=0, column=1, padx=5)
        tk.Label(form, text="Status").grid(row=0, column=2, padx=5)
        self.nameBox = tk.Entry(form, width=25) #Creates a text box for the document name
        self.nameBox.grid(row=1, column=0, padx=5)
        self.idBox = tk.Entry(form, width=10) #Creates a text box for the document ID
        self.idBox.grid(row=1, column=1, padx=5)
        self.status = tk.StringVar(value="Any") #Stores the selected status, which starts as Any
        #Creates the status drop-down menu
        tk.OptionMenu(form, self.status, "Any", "Pending", "Pending Review", "Approved", "Rejected").grid(row=1, column=2, padx=5)
        #Creates the search button linked to the search method
        tk.Button(form, text="Search", command=self.search).grid(row=1, column=3, padx=5)

        #Creates the list which shows the results
        self.list = tk.Listbox(self, width=100, height=12)
        self.list.pack(fill="both", expand=True, padx=10, pady=10)
        self.list.bind("<Double-1>", self.onDoubleClick) #Links a double click to the onDoubleClick method
        tk.Button(self, text="Open", command=self.openSelected).pack() #Creates the open button

        #Creates a box with a title to hold the dashboard
        box = tk.LabelFrame(self, text="Progress dashboard", padx=10, pady=10)
        box.pack(fill="x", padx=10, pady=10)
        self.dashboard = tk.Label(box, justify="left") #Creates the label which shows the dashboard text
        self.dashboard.pack(anchor="w")

    def refresh(self, data=None):
        self.search() #Fills the list
        self.dashboard.config(text=getDashboard(self.app.userID, self.app.role))

    def search(self):
        name = self.nameBox.get().strip()
        documentID = self.idBox.get().strip()
        status = self.status.get()
        if status == "Any":
            status = "%" #A wildcard so every status is matched
        #SQL Statement to select everything from the db which match the search terms
        query = "SELECT documentID, documentName, documentDate, status FROM records WHERE documentName LIKE ? AND status LIKE ?"
        params = ["%" + name + "%", status] #The name can be anywhere in the document name
        if documentID != "": #Only filters by ID if one was entered
            query = query + " AND CAST(documentID AS TEXT) = ?"
            params.append(documentID)
        con, cur = connect_to_db("records.db")
        cur.execute(query + " ORDER BY documentID DESC", params)
        rows = cur.fetchall()
        con.close()
        self.ids = [] #Empties the list of IDs
        self.list.delete(0, "end") #Empties the list
        for row in rows:
            self.ids.append(row[0]) #Stores the documentID so the row can be matched to its document
            #Adds a row showing the ID, name, date and status
            self.list.insert("end", str(row[0]) + "   " + row[1] + "   " + str(row[2]) + "   " + row[3])
        if len(rows) == 0: #If nothing matched
            self.list.insert("end", "No records found")

    def onDoubleClick(self, event):
        self.openSelected() #Opens the row that was double clicked

    def openSelected(self):
        selected = self.list.curselection() #Gets the selected row
        #If no row is selected, or the only row is "No records found"
        if len(selected) == 0 or len(self.ids) == 0:
            messagebox.showinfo("Open", "Choose a record first.")
            return
        #Opens the viewer with the documentID, the mode and the frame to go back to
        self.app.show("viewer", [self.ids[selected[0]], "edit", "search"])