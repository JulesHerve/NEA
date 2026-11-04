from database import connect_to_db
from PIL import Image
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
    con, cur = connect_to_db('versions.db')
    # versionID must be unique across the whole table, so no WHERE clause here
    cur.execute("SELECT MAX(versionID) FROM versions")
    maxVersion = cur.fetchone()[0]
    if maxVersion is None:
        maxVersion = 0
    newVersion = maxVersion + 1
    # versionNumber counts per document, so it keeps the WHERE clause
    cur.execute("SELECT MAX(versionNumber) FROM versions WHERE documentID = ?", (documentID,))
    maxVersionNumber = cur.fetchone()[0]
    if maxVersionNumber is None:
        maxVersionNumber = 0
    newVersionNumber = maxVersionNumber + 1
    cur.execute(
        "INSERT INTO versions (versionID, documentID, versionNumber, transcription, editedBy) "
        "VALUES (?, ?, ?, ?, ?)",
        (newVersion, documentID, newVersionNumber, oldText, userID),
    )
    con.commit()
    con.close()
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
    #Opens database connection and fetches the image path and transcription for the document and stores the result
    con, cur = connect_to_db('records.db')
    cur.execute("SELECT filePath, transcription FROM records WHERE documentID = ?",(documentID,),)
    rows = cur.fetchall()
    con.close()
    #Splits the first row of the result into the image path and the transcription
    imagePath, transcription = rows[0]
    #Dictionary holding the latest saved text and if it is empty, None is swapped for an empty string
    current = {"text": transcription or ""}
    #Sets up the main window
    root = tk.Tk()
    root.title("Side by Side Viewer")
    #Opens the image and shrinks it to fit in the window (max 600x600) while keeping its proportions
    img = Image.open(imagePath)
    img.thumbnail((600, 600))
    #Converts the image to a format Tkinter can display and places it in a label
    photo = ImageTk.PhotoImage(img)
    img_label = tk.Label(root, image=photo)
    #Keeps a reference to the image so Python does not delete it and leave the label blank
    img_label.image = photo  
    #Places the image on the left, spanning four rows and aligned to the top
    img_label.grid(row=0, column=0, rowspan=4, padx=10, pady=10, sticky="n")
    #Search_var is linked to the entry, .get() returns what is typed in the box.
    search_var = tk.StringVar()
    #Frame groups the search entry and button together at the top of the right column
    search_frame = tk.Frame(root)
    search_frame.grid(row=0, column=1, padx=10, pady=(10, 0), sticky="ew")
    #Entry box where the user types the word they want to search for, stretches to fill the space
    search_entry = tk.Entry(search_frame, textvariable=search_var)
    search_entry.pack(side="left", fill="x", expand=True)
    #Search button, its command is set after the search function is defined
    search_button = tk.Button(search_frame, text="Search", bg="lightgray", fg="black")
    search_button.pack(side="left", padx=(5, 0))

    #Read only text box that displays the saved transcription so that search results can be highlighted
    view_box = tk.Text(root, font=("Arial", 10), wrap="word", width=50, height=10)
    #Inserts the current transcription at line 1, character 0 (the start of the box)
    view_box.insert("1.0", current["text"])
    #Disables the box so the user cannot type in it
    view_box.config(state="disabled")
    #Defines the style used to highlight search matches (yellow background, red text)
    view_box.tag_config("highlight", background="yellow", foreground="red")
    view_box.grid(row=1, column=1, padx=10, pady=5)

    #Label and editable text box, pre filled with the current transcription so the user can make changes
    tk.Label(root, text="Edit transcription:").grid(row=2, column=1, padx=10, sticky="w")
    edit_box = tk.Text(root, font=("Arial", 10), wrap="word", width=50, height=10)
    edit_box.insert("1.0", current["text"])
    edit_box.grid(row=3, column=1, padx=10, pady=5)

    #Searches the transcription for the typed word and highlights every match. event=None lets it work from both the button and the Enter key
    def search(event=None):
        #Removes any highlighting from a previous search
        view_box.tag_remove("highlight", "1.0", "end")
        #Gets the search term from the entry box and stops if nothing has been typed
        term = search_var.get()
        if not term:
            return
        #start is where each search begins and first stores the position of the first match
        start = "1.0"
        first = None
        #Loops until there are no more matches in the text
        while True:
            #Finds the next match, nocase=True ignores capital letters. Returns an empty value if there are no more matches
            pos = view_box.search(term, start, stopindex="end", nocase=True)
            if not pos:
                break
            #The end of the match is its start position plus the length of the search term
            end = f"{pos}+{len(term)}c"
            #Applies the highlight style to the match
            view_box.tag_add("highlight", pos, end)
            #Remembers the position of the first match only
            first = first or pos
            #The next search carries on from the end of this match
            start = end
        #Scrolls the box to the first match if one was found, otherwise does nothing
        if first:
            view_box.see(first)
        else:
            return

    #Saves the edited transcription as a new version
    def save():
        #Gets all the text in the edit box, "end-1c" removes the extra newline Tkinter adds at the end
        newText = edit_box.get("1.0", "end-1c")
        #Does nothing if the text has not been changed
        if newText == current["text"]:
            return
        #Stores the old text in the versions table and the new text in the records table
        SaveNewVersion(documentID, newText, current["text"], userID)
        #Updates the dictionary so the next save compares against the correct text
        current["text"] = newText
        #Unlocks the display box, replaces its contents with the new text and locks it again
        view_box.config(state="normal")
        view_box.delete("1.0", "end")
        view_box.insert("1.0", newText)
        view_box.config(state="disabled")
        #Re applies the highlighting for any search term still in the search box
        search()

    #Connects the search button to the search function and makes the Enter key run it as well
    search_button.config(command=search)
    search_entry.bind("<Return>", search)

    #Frame along the bottom of the window holding the Save and Close buttons
    button_frame = tk.Frame(root)
    button_frame.grid(row=4, column=0, columnspan=2, pady=10)
    #Save button runs the save function, Close button closes the window
    tk.Button(button_frame, text="Save New Transcription", command=save,
              bg="lightgray", fg="black").pack(side="left", padx=5)
    tk.Button(button_frame, text="Close", command=root.destroy,
              bg="lightgray", fg="black").pack(side="left", padx=5)
    #Starts the event loop so the window stays open and responds to the user until it is closed
    root.mainloop()

def sideBySideViewerReview(documentID, userID):
    con, cur = connect_to_db('records.db')
    cur.execute("SELECT filePath, transcription FROM records WHERE documentID = ?", (documentID,))
    rows = cur.fetchall()
    imagePath = rows[0][0]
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
    sideBySideViewer(23,2)