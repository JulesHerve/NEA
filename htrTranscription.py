from PIL import Image
import sqlite3
from pathlib import Path
import base64
from mistralai.client import Mistral, errors
import time

HTR_MODEL = "mistral-ocr-latest" #Constant set to HTR model
MAX_RETRIES = 3 #Constant set to max retry number

settings = {} #Dictionary to store settings from database

def connect_to_db(databasePath):
    con = sqlite3.connect(databasePath) 
    cur = con.cursor()                  
    return con, cur

def loadSettings():
    con, cur = connect_to_db('settings.db') #Connects to the SQLite database
    #SQL statement to select the settings from the settings table
    cur.execute("SELECT htrApiUrl, authToken, timeout FROM settings")
    row = cur.fetchone() #Fetches the first row of the result set
    if row:
        settings["htrApiUrl"] = row[0] #Assigns the HTR API URL from the database
        settings["authToken"] = row[1] #Assigns the authentication token from the database
        settings["timeout"] = row[2] #Assigns the timeout value from the database
    con.commit() #Commits the changes to the database
    con.close() #Closes the connection to the database
    return settings

def imagePreparation(filePath):
    #Opens the image file and converts it to base64 format for sending to the HTR API
    with open(filePath, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')

def sendToHTR(filePath):
    api_key = settings.get("authToken") #Retrieves the authentication token from the settings dictionary
    client = Mistral(api_key=api_key) #Creates a Mistral client object using the authentication token
    base64_image = imagePreparation(filePath) #Prepares the image by converting it to base64 format
    try:
        #Sends the image to the HTR API for processing using the Mistral client
        response = client.ocr.process(
            model="mistral-ocr-latest",
            document={
                "type": "image_url",
                "image_url": f"data:image/jpeg;base64,{base64_image}"
            },
            include_image_base64=True
        )
        #Checks if the response object has a 'pages' attribute and if it is empty, returns the HTTP status
        #code. Otherwise, returns the response object.
        if hasattr(response, 'pages') and not response.pages:
            return response.http_status_code
        return response
    #Catches any SDKError exceptions that occur during the API request and returns a dictionary 
    #containing the status code and error message
    except errors.SDKError as e:
        return {"status": e.status_code, "message": str(e)}

def extractOutput(response):
    #Extracts the transcription from the response object from the dictionary
    #response from the mistral API.
    transcription = "\n\n".join(page.markdown for page in response.pages)
    print("Transcription: ", transcription)
    return transcription

def getStatusCode(result):
    #Extracts the status code from the response object from the dictionary response from the mistral API.
    #result.get('status', None) retrieves the status code from the dictionary if it exists, otherwise it returns None.
    #isinstance check is used to determine if the result is a dictionary or an object with an http_status_code attribute.
    #result.http_status_code retrieves the status code from the object if it is not a dictionary.
    statusCode = result.get('status', None) if isinstance(result, dict) else result.http_status_code
    print(statusCode)

def handleErrors(statusCode):
    #Handles the errors based on the status code and determines the action to take
    if statusCode in (400, 422):
        print(f"Malformed or Invalid Request: Error {statusCode}")
        action = "Fail"
    elif statusCode in (401, 403):
        print(f"Authentication Error: Error {statusCode}")
        action = "Fail"
        print("Check HTR Model Settings")
    elif statusCode == 404:
        print(f"Wrong URL or Model: Error {statusCode}")
        action = "Fail"
        print("Check the HTR API URL")
    elif statusCode == 413:
        print(f"Request Entity Too Large: Error {statusCode}")
        action = "Fail"
    elif statusCode == 429:
        print(f"Rate Limit Exceeded: Error {statusCode}")
        action = "Retry"
    elif statusCode in (500, 502, 503, 504):
        print(f"Server Error: Error {statusCode}")
        action = "Retry"
    elif statusCode in (408, 0):
        print(f"Request Timeout: Error {statusCode}")
        action = "Retry"
    else:
        print(f"Unexpected Error: Error {statusCode}")
        action = "Retry"
    return action

def htrTranscription(filePath):
    loadSettings()  # Load settings from the database
    errors = True #Used to control the loop
    retryCount = 0 #Counts number of retries
    transcription = "Error" #Sets the default transcription to "Error" in case of failure
    while errors:
        response = sendToHTR(filePath) #Sends the image to the HTR API and gets the response
        try: #Tries to extract the transcription from the response object
            transcription = extractOutput(response) #Extracts the transcription from the response object
            errors = False #Sets errors to False to exit the loop if successful
        except: #Catches any exceptions that occur during the extraction of the transcription
            retryCount += 1 #Increments the retry count
            statusCode = getStatusCode(response) #Gets the status code from the response object
            action = handleErrors(statusCode) #Handles the errors based on the status code and determines the action to take
            if action == "Fail":
                errors = False #Sets errors to False to exit the loop if the action is "Fail"
            elif action == "Retry":
                if retryCount >= MAX_RETRIES:  #Checks if the retry count has reached the maximum number of retries
                    print("Max retries reached. Exiting.")
                    errors = False #Sets errors to False to exit the loop if the maximum number of retries has been reached
                else:
                    time.sleep(2) #Waits for 2 seconds before retrying to avoid overwhelming the server
    return transcription

if __name__ == "__main__":
    htrTranscription(input("Enter image file path: "))