import sqlite3

# Create the users database
con = sqlite3.connect('users.db')
cur=con.cursor()
cur.execute('''CREATE TABLE IF NOT EXISTS users
               (userID STRING PRIMARY KEY,
                username STRING NOT NULL,
                hashedPassword STRING NOT NULL,
                salt STRING NOT NULL,
                role STRING NOT NULL)''')

#create the records database
con = sqlite3.connect('records.db')
cur = con.cursor()
cur.execute('''CREATE TABLE IF NOT EXISTS records
               (documentID STRING PRIMARY KEY,
               documentName STRING NOT NULL,
               filePath STRING NOT NULL,
               transcription STRING NOT NULL,
               documentDate STRING NOT NULL,
               status STRING NOT NULL,
               submittedBy STRING NOT NULL,
               reviewerID STRING NOT NULL,
               comments STRING NOT NULL,
               FOREIGN KEY (reviewerID) REFERENCES users(userID),
               FOREIGN KEY (submittedBy) REFERENCES users(userID))''')

#create the settings database
con = sqlite3.connect('settings.db')
cur = con.cursor()
cur.execute('''CREATE TABLE IF NOT EXISTS settings
               (htrApiUrl STRING NOT NULL,
               authToken STRING NOT NULL,
               databasePath STRING NOT NULL,
               theme STRING NOT NULL,
               timeout INTEGER NOT NULL,
               maxUploadSize INTEGER NOT NULL)''')

#create the versions database
con = sqlite3.connect('versions.db')
cur = con.cursor()
cur.execute('''CREATE TABLE IF NOT EXISTS versions
               (versionID STRING PRIMARY KEY,
               documentID STRING NOT NULL,
               versionNumber INTEGER NOT NULL,
               transcription STRING NOT NULL,
               editedBy STRING NOT NULL,
               FOREIGN KEY (documentID) REFERENCES records(documentID),
               FOREIGN KEY (editedBy) REFERENCES users(userID))''')



def connect_to_db(database_path):
    con = sqlite3.connect(database_path)
    cur = con.cursor()
    return con, cur