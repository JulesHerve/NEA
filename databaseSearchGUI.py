import tkinter as tk
from tkinter import messagebox
from database import connect_to_db
from reviewCorrectionGUI import statusText


# ---------- logic (no widgets) ----------

def calculateResults(stats):
    #stats is a list of statuses. Counts how many there are of each kind.
    approved = 0
    rejected = 0
    notReviewed = 0
    for status in stats:
        if status == "Approved":
            approved = approved + 1
        elif status == "Rejected":
            rejected = rejected + 1
        else:
            notReviewed = notReviewed + 1
    return len(stats), approved, rejected, notReviewed

def getDashboard(userID, role):
    #The role decides which documents are counted
    con, cur = connect_to_db("records.db")
    if role == "Volunteer":
        cur.execute("SELECT status FROM records WHERE submittedBy = ?", (userID,))
        title = "Your submissions"
    elif role == "Archivist":
        cur.execute("SELECT status FROM records WHERE reviewerID = ?", (userID,))
        title = "Documents you have reviewed"
    else:
        cur.execute("SELECT status FROM records")
        title = "All documents"
    statuses = []
    for row in cur.fetchall():
        statuses.append(row[0])
    waiting = 0
    if role == "Archivist":
        cur.execute("SELECT COUNT(*) FROM records WHERE status = 'Pending Review'")
        waiting = cur.fetchone()[0]
    con.close()
    submitted, approved, rejected, notReviewed = calculateResults(statuses)
    lines = title + "\n\n"
    if role == "Archivist":
        lines = lines + "Waiting for review: " + str(waiting) + "\n"
        lines = lines + "Reviewed: " + str(submitted) + "\n"
    else:
        lines = lines + "Submitted: " + str(submitted) + "\n"
    lines = lines + "✔ Approved: " + str(approved) + "\n"
    lines = lines + "✖ Rejected: " + str(rejected) + "\n"
    if role != "Archivist":
        lines = lines + "⏳ Not reviewed: " + str(notReviewed)
    return lines


# ---------- the search screen ----------

class SearchFrame(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.ids = []

        tk.Label(self, text="Database and Search", font=("Arial", 18)).pack(pady=10)

        form = tk.Frame(self)
        form.pack()
        tk.Label(form, text="Name contains").grid(row=0, column=0, padx=5)
        tk.Label(form, text="Document ID").grid(row=0, column=1, padx=5)
        tk.Label(form, text="Status").grid(row=0, column=2, padx=5)
        self.nameBox = tk.Entry(form, width=25)
        self.nameBox.grid(row=1, column=0, padx=5)
        self.idBox = tk.Entry(form, width=10)
        self.idBox.grid(row=1, column=1, padx=5)
        self.status = tk.StringVar(value="Any")
        tk.OptionMenu(form, self.status, "Any", "Pending", "Pending Review", "Approved", "Rejected").grid(row=1, column=2, padx=5)
        tk.Button(form, text="Search", command=self.search).grid(row=1, column=3, padx=5)

        self.list = tk.Listbox(self, width=100, height=12)
        self.list.pack(fill="both", expand=True, padx=10, pady=10)
        self.list.bind("<Double-1>", self.onDoubleClick)
        tk.Button(self, text="Open", command=self.openSelected).pack()

        box = tk.LabelFrame(self, text="Progress dashboard", padx=10, pady=10)
        box.pack(fill="x", padx=10, pady=10)
        self.dashboard = tk.Label(box, justify="left")
        self.dashboard.pack(anchor="w")

    def refresh(self, data=None):
        self.search()
        self.dashboard.config(text=getDashboard(self.app.userID, self.app.role))

    def search(self):
        name = self.nameBox.get().strip()
        documentID = self.idBox.get().strip()
        status = self.status.get()
        if status == "Any":
            status = "%"
        #Each filter is a ? placeholder, so the typed text can never be run as SQL
        query = "SELECT documentID, documentName, documentDate, status FROM records WHERE documentName LIKE ? AND status LIKE ?"
        params = ["%" + name + "%", status]
        if documentID != "":
            query = query + " AND CAST(documentID AS TEXT) = ?"
            params.append(documentID)
        con, cur = connect_to_db("records.db")
        cur.execute(query + " ORDER BY documentID DESC", params)
        rows = cur.fetchall()
        con.close()
        self.ids = []
        self.list.delete(0, "end")
        for row in rows:
            self.ids.append(row[0])
            self.list.insert("end", str(row[0]) + "   " + row[1] + "   " + str(row[2]) + "   " + statusText(row[3]))
        if len(rows) == 0:
            self.list.insert("end", "No records found")

    def onDoubleClick(self, event):
        self.openSelected()

    def openSelected(self):
        selected = self.list.curselection()
        if len(selected) == 0 or len(self.ids) == 0:
            messagebox.showinfo("Open", "Choose a record first.")
            return
        self.app.show("viewer", [self.ids[selected[0]], "edit", "search"])