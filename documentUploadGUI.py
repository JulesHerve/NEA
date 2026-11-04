import os
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
from database import connect_to_db

EXTENSIONS = (".png", ".jpg", ".jpeg", ".webp", ".tiff", ".tif", ".bmp")

def getMaxSize():
    #Maximum upload size in MB, from the settings
    con, cur = connect_to_db("settings.db")
    cur.execute("SELECT maxUploadSize FROM settings")
    size = cur.fetchone()[0]
    con.close()
    return size

def checkFile(path, maxMB):
    #Returns "" if the file is fine, otherwise the reason it was rejected
    if not path.lower().endswith(EXTENSIONS):
        return "wrong file type"
    if os.path.getsize(path) > maxMB * 1024 * 1024:
        return "file too large"
    try:
        Image.open(path).verify()
    except Exception:
        return "not a real image"
    return ""

class UploadFrame(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.allPaths = [] #Creates empty paths list
        self.files = [] #Creates empty files list

        tk.Label(self, text="Document Upload").pack(pady=10)
        top = tk.Frame(self) #Creates a top frame inside of the upload frame to hold the buttons
        top.pack()
        #Creates two buttons, one for single upload and one for batch upload
        tk.Button(top, text="Choose one image", command=self.chooseImage).pack(side="left", padx=5)
        tk.Button(top, text="Choose a folder (batch)", command=self.chooseFolder).pack(side="left", padx=5)

        middle = tk.Frame(self) #Creates a middle frame inside of the upload frame
        middle.pack(fill="both", expand=True, padx=10, pady=10)
        #Creates the sidebar to show all of the filepaths
        self.list = tk.Listbox(middle, width=50)
        self.list.pack(side="left", fill="y")
        #Connects the showPreview method to the List box
        self.list.bind("<<ListboxSelect>>", self.showPreview)
        self.preview = tk.Label(middle) #Creates the preview label to show image previews
        self.preview.pack(side="left", padx=10)
        #Creates the HTR button but in a disabled state
        self.sendButton = tk.Button(self, text="Send to HTR", state="disabled", command=self.send)
        self.sendButton.pack(pady=10)

    def refresh(self, data=None):
        pass #Do Nothing

    def chooseImage(self):
        #Open the file explorer and select a file
        path = filedialog.askopenfilename()
        if path != "": #If path is not empty
            self.addFiles([path]) #Add the file

    def chooseFolder(self):
        #Open file explorer and select a folder
        folder = filedialog.askdirectory()
        if folder == "": #If no folder is chosen
            return #Do Nothing
        paths = []
        #Get a list of the file names in the folder
        names = os.listdir(folder)
        names.sort()
        for name in names:
            #Create the full file path for each file
            full = os.path.join(folder, name)
            if os.path.isfile(full):
                paths.append(full) #Append to paths list
        self.addFiles(paths)

    def clear(self):
        self.allPaths = [] #Clear the allPaths list
        self.files = [] #Clear the files list
        self.list.delete(0, "end") #Empty the sidebar
        self.preview.config(image="") #Empty the preview
        self.sendButton.config(state="disabled") #Disable the HTR button

    def addFiles(self, paths):
        maxMB = getMaxSize() #Get the maximum file size
        self.clear() #Clear the screen
        self.allPaths = paths #Get the paths list
        for path in paths:
            #Check each file
            problem = checkFile(path, maxMB)
            if problem == "":
                self.files.append(path) #Add correct file to files list
                self.list.insert("end", "OK       " + os.path.basename(path))
            else: #Don't add incorrect files to files list
                self.list.insert("end", "SKIPPED  " + os.path.basename(path) + " (" + problem + ")")
        if len(self.files) > 0: #If list isn't empty
            self.sendButton.config(state="normal") #Enable HTR button
        else: #If list is empty show warning
            messagebox.showwarning("Upload", "None of those files could be accepted.")

    def showPreview(self, event=None):
        #Gets the selected file
        selected = self.list.curselection()
        #If there are no selected files, return nothing
        if len(selected) == 0:
            return
        #Gets the selected filepath
        path = self.allPaths[selected[0]]
        if path in self.files:
            #Converts image to RGB and displays it
            image = Image.open(path).convert("RGB")
            image.thumbnail((400, 400))
            #Keeps a reference in self.photo
            self.photo = ImageTk.PhotoImage(image)   
            self.preview.config(image=self.photo)
        else: #File is skipped so no image to preview
            self.preview.config(image="")

    def send(self):
        files = self.files #Gets the approved files
        self.clear() #Clears the screen
        self.app.show("htr", files) #Opens the htr frame