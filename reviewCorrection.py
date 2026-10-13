from database import connect_to_db
from PIL import Image
from pathlib import Path
import tkinter as tk
from PIL import Image, ImageTk

def SaveFirstVersion(transcription, userID):
    con, cur = connect_to_db('records.db') #Connects to the SQLite database for records
    #SQL statement to select the maximum documentID from the records table
    cur.execute("SELECT MAX(documentID) FROM records")
    maxDocumentID = cur.fetchone()[0] #Fetches the first row of the result set containing the maximum documentID
    if maxDocumentID is None:
        maxDocumentID = 0
    documentID = maxDocumentID + 1
    #Form to collect document details from the user
    documentName = input("Enter the document name: ")
    filePath = input("Enter the file path: ")
    documentDate = input("Enter the document date (YYYY-MM-DD): ")
    status = "Pending"
    reviewerID = ""
    comments = ""
    #SQL statement to insert a new record into the records table with the collected document details and the provided transcription
    cur.execute("INSERT INTO records(documentID, documentName, filePath, transcription, documentDate, status, submittedBy, reviewerID, comments), VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", (documentID, documentName, filePath, transcription, documentDate, status, userID, reviewerID, comments))
    con.commit()
    con.close()

def SaveNewVersion(documentID, newText, oldText, userID):
    con, cur = connect_to_db('versions.db') #Connects to the SQLite database for versions
    #SQL statement to select the maximum versionID and versionNumber for the given documentID from the versions table
    cur.execute("SELECT MAX(versionID), MAX(versionNumber) FROM versions WHERE documentID = ?", (documentID,))
    #Fetches the first row of the result set containing the maximum versionID and versionNumber
    maxVersion, maxVersionNumber = cur.fetchone()
    if maxVersion is None:
        maxVersion = 0
    #newVersion is set to the next versionID by incrementing the maximum versionID by 1
    newVersion = maxVersion + 1
    if maxVersionNumber is None:
        maxVersionNumber = 0
    #newVersionNumber is set to the next versionNumber by incrementing the maximum versionNumber by 1
    newVersionNumber = maxVersionNumber + 1
    #SQL statement to insert a new record into the versions table with the new versionID, documentID, versionNumber, old transcription text, and userID
    cur.execute("INSERT INTO versions (versionID, documentID, versionNumber, transcription, editedBy) VALUES (?, ?, ?, ?, ?)", (newVersion, documentID, newVersionNumber, oldText, userID))
    con.commit()  #Commits the changes to the database
    con.close() #Closes the database connection
    con, cur = connect_to_db('records.db')
    #SQL statement to update the transcription in the records table for the given documentID with the new transcription text
    cur.execute("UPDATE records SET transcription = ? WHERE documentID = ?", (newText, documentID))
    con.commit()
    con.close()  
    print("New version saved successfully.")

def submitForReview(documentID):
    #Changes the status of a document to pending review
    con, cur = connect_to_db('records.db')
    #SQL statement to change the value of status to "Pending Review"
    cur.execute("UPDATE records SET status = 'Pending Review' WHERE documentID = ?", (documentID,))
    con.commit()
    con.close()

def versionHistory(documentID, userID):
    #Function shows all of the old versions of the transcription and allows user to revert back to them.
    con, cur = connect_to_db('versions.db') #Connects to the SQLite database
    #SQL Statement to select versionNumber, transcription and editedBy from the versions database
    cur.execute("SELECT versionNumber, transcription, editedBy FROM versions WHERE documentID = ? ORDER BY versionNumber DESC", (documentID,))
    versions = cur.fetchall()
    con.close() #Closes the connection to the SQLite database
    print(versions)
    #Gives the user the option to revert to an earlier version.
    revert = int(input("Revert to earlier version? Yes (1) No (0) "))
    if revert == 1:
        #User enters the version they want to revert to.
        choice = input("Enter version number: ")
        con, cur = connect_to_db('versions.db')
        #SQL statement to get the transcription of the selected version from the versions table
        cur.execute("SELECT transcription FROM versions WHERE documentID = ? and versionNumber = ?", (documentID, choice,))
        rows = cur.fetchall()
        newText = rows[0][0]
        con.close()
        con, cur = connect_to_db('records.db')
        #SQL statement to get the transcription of the current version from records
        cur.execute("SELECT transcription FROM records WHERE documentID = ?", (documentID,))
        rows = cur.fetchall()
        oldText = rows[0][0]
        con.close()
        #Saves the selected version in the records table and saves the older version in the versions table
        SaveNewVersion(documentID, newText, oldText, userID)
    else:
        pass

def archivistReviewPanel(role, userID):
    #Function allows archivists to view records pending review and approve or reject them.
    con, cur = connect_to_db('users.db') #Connects to the SQLite database for users
    #SQL statement to select the role of the user with the given userID from the users table
    cur.execute("SELECT role FROM users WHERE userID = ?", (userID,))
    rows = cur.fetchall()
    role = rows[0][0]
    con.close()
    if role == "volunteer":
        pass
    else:
        con, cur = connect_to_db('records.db')
        #SQL statement to select all records from the records table with the status 'Pending Review'
        cur.execute("SELECT * FROM records WHERE status = 'Pending Review'")
        pendingRecords = cur.fetchall()
        print(pendingRecords)
        choice = input("Enter the documentID of the record you want to review: ")
        #Opens the side by side viewer so the archivist can compare the transcription with the original document
        approved = sideBySideViewerReview(choice, userID)
        if approved:
            #SQL statements to set the status of the record to 'Approved' and record the reviewer's userID
            cur.execute("UPDATE records SET status = ? WHERE documentID = ?", ("Approved", choice))
            cur.execute("UPDATE records SET reviewerID = ? WHERE documentID = ?", (userID, choice))
            con.commit()
            con.close()
        else:
            con.close() 


def sideBySideViewer(documentID, userID):
    con, cur = connect_to_db('records.db')
    cur.execute("SELECT filePath, transcription FROM records WHERE documentID = ?", (documentID,))
    rows = cur.fetchall()
    con.close()
    imagePath = rows[0][0]
    transcription = rows[0][1]
    root = tk.Tk()
    root.title("Side by Side Viewer")
    img = Image.open(imagePath)
    img.thumbnail((400, 400))
    photo = ImageTk.PhotoImage(img)
    img_label = tk.Label(root, image=photo)
    img_label.grid(row=0, column=0, padx=10, pady=10)
    img_label.image = photo
    text_label = tk.Label(root, text=transcription, font=("Arial", 10), wraplength=300)
    text_label.grid(row=0, column=1, padx=10, pady=10)
    def editTranscription():
        root = tk.Tk()
        root.title("Edit Transcription")
        editedTranscription = tk.StringVar()
        textBox = tk.Entry(root, textvariable=editedTranscription)
        textBox.pack(pady=20)
        saveButton = tk.Button(root, text="Save New Transcription", command=SaveNewVersion(documentID, editedTranscription, transcription, userID))
        saveButton.pack()
    def search(transcription):
        searchTerm = input("Enter Search Term: ")
        position = transcription.find(searchTerm)
        if position != -1:
            highlightedTranscription = transcription[:position] + f"\033[1;31m{searchTerm}\033[0m" + transcription[position + len(searchTerm):]
            print(highlightedTranscription)
        else:
            print(f"'{searchTerm}' not found in transcription")
    def close():
        return 
    tk.Button(root, text="Edit", command=editTranscription, bg="lightgray", fg="black").grid(row=1, column=0, pady=10)
    tk.Button(root, text="Search", command=search, bg="lightgray", fg="black").grid(row=1, column=1, pady=10)
    tk.Button(root, text="Close", command=close, bg="lightgray", fg="black").grid(row=1, column=2, pady=10)
    root.mainloop()

def sideBySideViewerReview(documentID, userID):
    con, cur = connect_to_db('records.db')
    cur.execute("SELECT filePath, transcription FROM records WHERE documentID = ?", (documentID,))
    rows = cur.fetchall()
    imagePath = rows[0][0]
    imagePath = "/workspaces/NEA/TestImages/Old Handwriting.jpg"
    transcription = rows[0][1]
    root = tk.Tk()
    root.title("Document Review")
    img = Image.open(imagePath)
    img.thumbnail((400, 400))
    photo = ImageTk.PhotoImage(img)
    img_label = tk.Label(root, image=photo)
    img_label.grid(row=0, column=0, padx=10, pady=10)
    img_label.image = photo
    text_label = tk.Label(root, text=transcription, font=("Arial", 10), wraplength=300)
    text_label.grid(row=0, column=1, padx=10, pady=10) 
    confirm = tk.BooleanVar(value=False)
    def on_confirm():
        confirm.set(True)
        root.destroy()
    def on_reject():
        comment = input("Enter comment: ")  # Prompt for comment
        confirm.set(False)
        root.destroy()
        # Update the database with the rejection status and comment
        con, cur = connect_to_db('records.db')
        cur.execute("UPDATE records SET status = ? WHERE documentID = ?", ("Rejected", documentID))
        cur.execute("UPDATE records SET comments = ? WHERE documentID = ?", (comment, documentID))
        cur.execute("UPDATE records SET reviewerID = ? WHERE documentID = ?", (userID, documentID))
        con.commit()
        con.close()
    tk.Button(root, text="Confirm", command=on_confirm, bg="lightgray", fg="black").grid(row=1, column=0, pady=10)
    tk.Button(root, text="Reject", command=on_reject, bg="lightgray", fg="black").grid(row=1, column=1, pady=10)
    root.mainloop()
    return confirm.get()

if __name__ == "__main__":
    sideBySideViewerReview(3,2)