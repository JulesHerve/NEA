from PIL import Image
from pathlib import Path
import tkinter as tk
from PIL import ImageTk

def documentUpload():
    chosen = False #Set to false to control the loop
    while not chosen:
        button = int(input("Enter Upload Type: 1 (Single) or 0 (Batch): ")) 
        if button:
            single() #Calls the single upload function
            chosen = True #Set to true to exit the loop
        elif not button:
            batch() #Calls the batch upload function
            chosen = True #Set to true to exit the loop
        else:
            chosen = False

def uploadImage():
    imagePath = input("Enter Image Filepath: ") #Prompts user for image filepath
    return imagePath

def validateFileType(imagePath):
    with Image.open(imagePath) as img: #Opens the image to check its format
        fileType = img.format #Gets the file type of the image
        fileExtension = Path(imagePath).suffix.lower() #Gets the file extension
        print(fileExtension)
    acceptedFileTypes = ["PNG", "JPEG", "WEBP", "TIFF", "BMP"] #List of accepted file types
    #Checks if the file type and extension are in the accepted list
    if fileType in acceptedFileTypes and fileExtension in ['.png', '.jpg', '.jpeg', '.webp', '.tiff', '.bmp']:
        print("Accepted")
        return True
    else:
        print("Rejected")
        return False

def previewImage(imagePath):
    root = tk.Tk() #Initialises the Tkinter window
    with Image.open(imagePath) as img:
        img.thumbnail((800, 800)) #Resizes the image for preview
        photo = ImageTk.PhotoImage(img) 
    tk.Label(root, image=photo).pack() #Displays the image in the window
    confirm = int(input("Confirm: 1 (Yes) 0 (No): ")) #Asks user for confirmation
    root.mainloop()
    return confirm

def single():
    confirm = False #Used to control the loop
    while not confirm:
        imagePath = uploadImage() #Prompts user for image filepath
        if validateFileType(imagePath): #Validates the file type
            if previewImage(imagePath): #Previews the image and asks for confirmation
                print("User Confirmed")
                confirm = True #Set to true to exit the loop
            else:
                print("User Rejected")
                confirm = False #Set to false to continue the loop
        else:
            print("Invalid File Type")
            confirm = False

def batchUploadPipeline(queue):
    n=0 #Initialises the index for the queue
    m=len(queue) #Gets the length of the queue
    while n-2<m: 
        if n-1>=0 and n-1<m: #Checks if the index is within the bounds of the queue
            HTR(queue[n-1]) #Puts the image through HTR
        if n-2>=0 and n-2<m:
            storeRecord(queue[n-2]) #Stores the record in the database
        n+=1 #Increments the index for the queue

def batch():
    folderPath = Path(input("Enter Folder Path: ")) #Prompts user for folder path
    #Gets all files in the folder
    files = [f.name for f in folderPath.iterdir() if f.is_file()]
    queue = [] #Initialises the queue for the batch upload
    for image in range(len(files)):
        filePath = folderPath / files[image] #Creates the file path
        file = Image.open(filePath) 
        if validateFileType(filePath): #Validates the file type
            queue.append(filePath) #Adds the file path to the queue
        else:
            print(f"{files[image]} skipped - Incorrect File Type")
    batchUploadPipeline(queue) #Processes the queue for batch upload
    
def HTR(image_path):
    print(f"{image_path} is being put through HTR")

def storeRecord(image_path):
    print(f"{image_path} is being stored")

if __name__ == "__main__":
    documentUpload()