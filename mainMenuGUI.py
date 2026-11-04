import tkinter as tk
from loginSystemGUI import LoginFrame
from documentUploadGUI import UploadFrame
from htrTranscriptionGUI import HTRFrame
from reviewCorrectionGUI import ReviewFrame, ViewerFrame
from databaseSearchGUI import SearchFrame
from administrationGUI import AdminFrame

class MenuFrame(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        tk.Label(self, text="Main Menu").pack(pady=30)
        tk.Button(self, text="Document Upload", width=30, command=self.openUpload).pack(pady=5)
        tk.Button(self, text="HTR and Transcription", width=30, command=self.openHTR).pack(pady=5)
        tk.Button(self, text="Review and Correction", width=30, command=self.openReview).pack(pady=5)
        tk.Button(self, text="Database and Search", width=30, command=self.openSearch).pack(pady=5)
        tk.Button(self, text="Administration", width=30, command=self.openAdmin).pack(pady=5)
    def openUpload(self):
        self.app.show("upload")
    def openHTR(self):
        self.app.show("htr")
    def openReview(self):
        self.app.show("review")
    def openSearch(self):
        self.app.show("search")
    def openAdmin(self):
        self.app.show("admin")

class App(tk.Tk):
    def __init__(self):
        super().__init__() #Creates the window
        self.title("Document Transcription Tool")
        self.geometry("1000x700")

        self.userID = None
        self.username = None
        self.role = None

        #Bar at the top of every screen except the login screen
        self.topbar = tk.Frame(self)
        tk.Button(self.topbar, text="Main Menu", command=self.goMenu).pack(side="left", padx=5, pady=5)
        self.userLabel = tk.Label(self.topbar)
        self.userLabel.pack(side="left", padx=10)
        tk.Button(self.topbar, text="Log out", command=self.logout).pack(side="right", padx=5, pady=5)

        #Every screen is a frame in the same place. 
        #.show() brings one to the front.
        self.container = tk.Frame(self)
        self.container.pack(fill="both", expand=True)
        self.container.rowconfigure(0, weight=1)
        self.container.columnconfigure(0, weight=1)
        #Creates each frame and stores it in the frames dictionary
        self.frames = {}
        self.frames["login"] = LoginFrame(self.container, self)
        self.frames["menu"] = MenuFrame(self.container, self)
        self.frames["upload"] = UploadFrame(self.container, self)
        self.frames["htr"] = HTRFrame(self.container, self)
        self.frames["review"] = ReviewFrame(self.container, self)
        self.frames["viewer"] = ViewerFrame(self.container, self)
        self.frames["search"] = SearchFrame(self.container, self)
        self.frames["admin"] = AdminFrame(self.container, self)
        #Used to put every screen in the same grid cell
        #sticky="nsew" stretches each frame to fill the cell
        self.frames["login"].grid(row=0, column=0, sticky="nsew")
        self.frames["menu"].grid(row=0, column=0, sticky="nsew")
        self.frames["upload"].grid(row=0, column=0, sticky="nsew")
        self.frames["htr"].grid(row=0, column=0, sticky="nsew")
        self.frames["review"].grid(row=0, column=0, sticky="nsew")
        self.frames["viewer"].grid(row=0, column=0, sticky="nsew")
        self.frames["search"].grid(row=0, column=0, sticky="nsew")
        self.frames["admin"].grid(row=0, column=0, sticky="nsew")

        self.show("login")

    def goMenu(self):
        self.show("menu")

    def show(self, name, data=None):
        #If nobody is signed in, send them to the login screen
        if self.userID is None:
            name = "login"
        #The top bar is hidden on the login screen and shown on all others
        if name == "login":
            self.topbar.pack_forget() #Hides the top bar
        else:
            #Shows the top bar across the full width (fill="x"), above the screens (before=self.container)
            self.topbar.pack(fill="x", before=self.container)
        #finds the frame which is wanted
        frame = self.frames[name]
        #Only calls refresh if the frame which has been selected has the method
        if hasattr(frame, "refresh"):
            frame.refresh(data) #Lets the screen reload its information each time it is opened
        #tkraise() brings this frame to the front of the stack
        frame.tkraise()

    def login(self, userID, username, role):
        self.userID = userID
        self.username = username
        self.role = role.title() #Capitalises first character of role to match code
        #Changes the text in the top bar
        self.userLabel.config(text="Signed in as " + username + " (" + self.role + ")")
        self.show("menu")

    def logout(self):
        #Sets all attributes to None, then goes back to the login screen
        self.userID = None
        self.username = None
        self.role = None
        self.show("login")

if __name__ == "__main__":
    App().mainloop()