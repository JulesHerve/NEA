import base64
import os
import time
import tkinter as tk
from datetime import datetime
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
from mistralai.client import Mistral
from database import connect_to_db
from reviewCorrectionGUI import SaveFirstVersion

MAX_RETRIES = 3

FAIL_MESSAGES = {
    400: "The request was invalid.",
    401: "Authentication failed. Ask an administrator to check the HTR settings.",
    403: "Authentication failed. Ask an administrator to check the HTR settings.",
    404: "Wrong URL or model. Ask an administrator to check the HTR settings.",
    413: "The image is too large for the HTR model.",
    422: "The request was invalid.",
}

def getToken():
    con, cur = connect_to_db("settings.db")
    cur.execute("SELECT authToken FROM settings")
    token = cur.fetchone()[0]
    con.close()
    return token

def htrTranscription(path):
    file = open(path, "rb") #Opens image and encodes as base64
    encoded = base64.b64encode(file.read()).decode("utf-8")
    file.close()
    for attempt in range(MAX_RETRIES):
        try: #Sends image to Mistral OCR
            client = Mistral(api_key=getToken())
            response = client.ocr.process(
                model="mistral-ocr-latest",
                document={
                    "type": "image_url", 
                    "image_url": "data:image/jpeg;base64," + encoded})
            text = ""
            #Extracts the transcription from the response 
            for page in response.pages:
                text = text + page.markdown + "\n\n"
            return text.strip(), None
        except Exception as error:
            #Checks the errors
            status = 0
            if hasattr(error, "status_code"):
                status = error.status_code
            if status in FAIL_MESSAGES: #If the error is unsolveable
                return None, FAIL_MESSAGES[status] #End the function
            time.sleep(5) #Wait 5 seconds and retry
    return None, "Could not reach the HTR model. Check the connection and try again."

def checkDate(text):
    #Returns True if date in correct format
    if text == "Unknown":
        return True
    try:
        datetime.strptime(text, "%Y-%m-%d")
        return True
    except ValueError:
        return False

class HTRFrame(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.files = [] #Images waiting to be transcribed
        self.texts = {} #Links filepath to transcription
        self.state = {} #Links filepath to status
        self.current = None #The image being looked at

        tk.Label(self, text="HTR and Transcription", font=("Arial", 18)).pack(pady=10)
        top = tk.Frame(self) #Creates a top frame to hold everything which will be at the top
        top.pack()
        #Creates two buttons (choose images and run htr) with the chooseImages and runHTR methods
        tk.Button(top, text="Choose images", command=self.chooseImages).pack(side="left", padx=5)
        tk.Button(top, text="Run HTR", command=self.runHTR).pack(side="left", padx=5)
        self.status = tk.Label(self, text="")
        self.status.pack()

        middle = tk.Frame(self) #Creates a frame to hold everything which will be in the middle
        middle.pack(fill="both", expand=True, padx=10)
        #Creates the sidebar to list all files uploaded
        self.list = tk.Listbox(middle, width=32, exportselection=False)
        self.list.pack(side="left", fill="y")
        #Links the onSelect method to clicking an item in the sidebar
        self.list.bind("<<ListboxSelect>>", self.onSelect)
        self.preview = tk.Label(middle) #Creates the preview label
        self.preview.pack(side="left", padx=10)

        right = tk.Frame(middle) #Creates a frame to hold everything which will be on the right
        right.pack(side="left", fill="both", expand=True)
        tk.Label(right, text="Document name").pack(anchor="w")
        self.nameBox = tk.Entry(right) #Creates a text box for the document name
        self.nameBox.pack(fill="x")
        tk.Label(right, text="Document date (YYYY-MM-DD or Unknown)").pack(anchor="w")
        self.dateBox = tk.Entry(right) #Creates a text box for the document date
        self.dateBox.pack(fill="x")
        self.text = tk.Text(right, wrap="word", width=45, height=15)
        self.text.pack(fill="both", expand=True, pady=5)
        #Creates a button to saved a record linked to the saveRecord method
        tk.Button(right, text="Save record", command=self.saveRecord).pack()

    def refresh(self, data=None):
        #data is the list of image paths sent from the upload screen
        if data is not None and len(data) > 0:
            self.files = [] #Empties the files list
            for path in data:
                self.files.append(path)
            self.texts = {} #Empties the texts dictionary
            self.state = {} #Empties the state dictionary
            self.current = None #Sets the current file to none
            self.fillList() #Refills the sidebar with the empty list

    def chooseImages(self):
        #User selects images from file expolrer
        paths = filedialog.askopenfilenames()
        if len(paths) > 0:
            self.refresh(paths)

    def fillList(self):
        #Fills the sidebar with the files and their states
        self.list.delete(0, "end")
        for path in self.files:
            state = "Waiting" #Default state is waiting
            if path in self.state:
                state = self.state[path]
            self.list.insert("end", os.path.basename(path) + "  [" + state + "]")

    def saveCurrentText(self):
        #Saves the current text in the dictionary with the file as the key
        if self.current is not None:
            self.texts[self.current] = self.text.get("1.0", "end").strip()

    def onSelect(self, event=None):
        #When document is selected, save the current text and preview the image file and text
        selected = self.list.curselection()
        if len(selected) > 0:
            self.saveCurrentText() #Saves current text
            self.current = self.files[selected[0]]
            self.showCurrent() #Previews current image file and current file's text

    def showCurrent(self):
        #Displays current file's image and text
        if self.current is None:
            return
        image = Image.open(self.current).convert("RGB")
        image.thumbnail((300, 400))
        self.photo = ImageTk.PhotoImage(image) 
        self.preview.config(image=self.photo) #Previews current image
        self.nameBox.delete(0, "end") #Empties namebox
        #Fills namebox with file name without the file extension
        self.nameBox.insert(0, os.path.splitext(os.path.basename(self.current))[0])
        self.text.delete("1.0", "end") #Empties the text box
        if self.current in self.texts:
            #Fills text box with current files text from the texts dictionary
            self.text.insert("1.0", self.texts[self.current])

    def runHTR(self):
        if len(self.files) == 0: #Checks if any images have been selected
            messagebox.showinfo("HTR", "Choose some images first.") #Shows error message
            return
        self.saveCurrentText() #Saves the current text in the texts dictionary
        failed = [] #Initialises a failed list
        for path in self.files: #Checks if the file has already been saved and skips if so
            if path in self.state and (self.state[path] == "Done" or self.state[path] == "Saved"):
                continue
            name = os.path.basename(path) #Gets the document name
            self.status.config(text="Sending " + name + " to the HTR model...")
            self.update() #???    
            text, error = htrTranscription(path) #Gets the transcription and error from HTR
            if error is not None: #If there is an error
                self.state[path] = "Failed" #Set state to "Failed"
                failed.append(name + ": " + error) #Add the actual error
            else: #If there is no error
                self.texts[path] = text #Save the transcription
                self.state[path] = "Done" #Change the state
                if len(self.files) > 1: #???
                    #Save the document with the transcription, userID, name, filePath and date
                    SaveFirstVersion(text, self.app.userID, os.path.splitext(name)[0], path, "Unknown")
                    self.state[path] = "Saved" #Change state to saved
        self.status.config(text="Finished") #Show success message
        self.fillList() #Refill the list with the new states
        self.showCurrent() #Show the currently selected image and transcription
        if len(failed) > 0: #If there is a failed transcription
            message = ""
            for line in failed: #Check each error
                message = message + line + "\n"
            messagebox.showerror("HTR error", message) #Display error messagebox

    def saveRecord(self):
        self.saveCurrentText() #Save the current text to texts dictionary
        if self.current is None: #Checks if nothing is selected
            messagebox.showinfo("Save", "Choose an image first.") #Show error message
            return
        #Check if it is already saved
        if self.current in self.state and self.state[self.current] == "Saved":
            messagebox.showinfo("Save", "This record is already saved.") #Show error message
            return
        name = self.nameBox.get().strip() #Get name from nameBox
        date = self.dateBox.get().strip() #Get date from dateBox
        text = ""
        if self.current in self.texts: #Gets the text from the texts dictionary
            text = self.texts[self.current].strip()
        #Displays error messages for various errors (name/text empty and date in wrong format)
        if name == "":
            messagebox.showwarning("Save", "Enter a document name.")
        elif not checkDate(date):
            messagebox.showwarning("Save", "Enter the date as YYYY-MM-DD, or Unknown.")
        elif text == "":
            messagebox.showwarning("Save", "There is no transcription to save.")
        else: #If there is no error, save the record
            documentID = SaveFirstVersion(text, self.app.userID, name, self.current, date)
            self.state[self.current] = "Saved"
            self.fillList()
            messagebox.showinfo("Saved", "Record saved as document " + str(documentID) + ".")