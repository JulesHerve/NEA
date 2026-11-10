from database import connect_to_db
from OldFunctions.reviewCorrection import sideBySideViewer, SaveFirstVersion, SaveNewVersion

def searchFilter(userID):
    running = True #Used to control the loop
    while running:
        #form for the user to filter the documents
        formDocumentName = input("Enter Document Name: ")
        formDocumentID = input("Enter Document ID: ")
        formStatus = input("Enter Document Status: ")
        #if the inputs are empty, they are replaced with a wildcard
        if formDocumentName == "":
            formDocumentName = "%"
        if formDocumentID == "":
            formDocumentID = "%"
        if formStatus == "":
            formStatus = "%"
        con, cur = connect_to_db('records.db') #Connect to SQLite DB
        #SQL Statement to select the documentName, ID and status where the inputs match
        cur.execute("SELECT documentName, documentID, status FROM records WHERE documentName LIKE ? AND documentID LIKE ? AND status LIKE ?", (formDocumentName, formDocumentID, formStatus,))
        rows = cur.fetchall()
        if rows and rows[0] != "":
            print(rows)
            #User chooses document and views in SideBySideViewer
            choice = input("Enter DocumentID to open Document: ")
            sideBySideViewer(choice, userID)
            #User has option to continue or quit
            continueChoice = input("Continue? Yes(1) No(0): ")
            if continueChoice == "0":
                running = False
        else:
            print("No Records Found")
            continueChoice = input("Continue? Yes(1) No(0): ")
            if continueChoice == "0":
                running = False

def progressDashboard(userID):
    con, cur = connect_to_db('users.db')
    cur.execute("SELECT role FROM users WHERE userID = ?", (userID,))
    rows = cur.fetchall()
    role = rows[0][0]
    con.close()
    con, cur = connect_to_db('records.db')
    if role == "Volunteer":
        cur.execute("SELECT status FROM records WHERE submittedBy = ?", (userID,))
        stats = cur.fetchall()
        submitted, approved, rejected, notReviewed = calculateResults(stats)
        print(f"Submitted: {submitted}")
        print(f"Approved: {approved}")
        print(f"Rejected: {rejected}")
        print(f"Not Reviewed: {notReviewed}")
    if role == "Archivist":
        cur.execute("SELECT status FROM records WHERE reviewerID = ?", (userID,))
        stats = cur.fetchall()
        submitted, approved, rejected, notReviewed = calculateResults(stats)
        print(f"Received: {submitted}")
        print(f"Approved: {approved}")
        print(f"Rejected: {rejected}")
    if role == "Administrator":
        cur.execute("SELECT status FROM records")
        stats = cur.fetchall()
        submitted, approved, rejected, notReviewed = calculateResults(stats)
        print(f"Submitted: {submitted}")
        print(f"Approved: {approved}")
        print(f"Rejected: {rejected}")
        print(f"Not Reviewed: {notReviewed}")
    con.close()

def calculateResults(stats):
    approved = 0
    rejected = 0
    notReviewed = 0
    submitted = len(stats)
    for i in range(submitted):
        if stats[i][0] == "Approved":
            approved += 1
        elif stats[i][0] == "Rejected":
            rejected += 1
        else:
            notReviewed += 1
    return submitted, approved, rejected, notReviewed

def databaseSearch(userID, documentID, newText, oldText):
    choice = input("Store Record(0) Search (1) Progress Dashboad (2)")
    if choice == 0:
        SaveNewVersion(documentID, newText, oldText, userID)
    if choice == 1:
        searchFilter(userID)
    if choice == 2:
        progressDashboard(userID)
    

progressDashboard(3)
        
