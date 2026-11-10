# Document Transcription Tool

A desktop app for transcribing handwritten documents. You give it a scan, it gets a draft transcription from an OCR service, and you correct that draft with the original image sitting next to it. The finished text, the image path and the full edit history are kept together in a local database you can search.

I wrote it for my A-level Computer Science NEA (OCR H446). It's written in Python with Tkinter and SQLite.

## Why I made it

I volunteer as an archivist at the Jersey Archives. A big part of the job is transcribing old documents, and a lot of the handwriting is hard to read, even for people who have been doing it for years.

This tool gets a first draft from an OCR model, so a volunteer is correcting text instead of typing it all out from scratch.

## How it works

You sign in, and what you can do depends on your role. A document then goes through roughly this:

1. Pick one image, or a whole folder. Every file is checked for type (PNG, JPEG, WebP, TIFF or BMP), for size against the limit set in Administration, and for whether it really opens as an image. Files that fail are listed as skipped, with the reason.
2. The images go to Mistral's OCR API one at a time. Timeouts and server errors are retried up to three times. Problems that won't fix themselves, like a bad API key or an oversized image, stop straight away with a plain message.
3. With a single image you tidy the text, give it a name and a date (YYYY-MM-DD, or Unknown) and save it. With a folder, each result is saved automatically as a pending record named after its file, dated Unknown, ready to be corrected later.
4. Records open in a viewer with the scan on the left and the transcription on the right. One scrollbar moves both. You can search the text (matches are highlighted and Find next steps through them) and edit it. Every save keeps the previous text as a numbered version, and Version History lets you bring any of them back. Restoring a version saves what was there first, so you can always step back again.
5. When a volunteer is happy with a transcription they submit it for review. An archivist works through the pending queue and either approves it or rejects it with a reason, which shows up on the record. Rejected documents can be edited and sent back.

There's also a search screen (filter by name, document ID or status) and a small progress dashboard on the same page that counts documents by status.

### Roles

- Volunteer: upload, transcribe, edit and submit their own documents. The dashboard shows their own submissions. Anyone who registers from the login screen starts as a Volunteer.
- Archivist: everything a volunteer can do, plus the pending review queue, the list of all documents, and approve or reject. Their dashboard shows how many documents are waiting and how many they've reviewed.
- Administrator: the Administration page, where you can add, edit and remove accounts, set the Mistral API key, set the maximum upload size and back up the databases. The dashboard covers every document.

## Running it

You need Python 3 with Tkinter (it comes with the normal Windows and macOS installers; on Ubuntu or Debian it's `sudo apt install python3-tk`), and two packages:

```
pip install pillow mistralai
```

The code imports `from mistralai.client import Mistral`, which works with mistralai 3.7.0. If you get an ImportError there, upgrade the package.

Run everything from the project folder, because the database files are found relative to wherever you start the program.

To set up from scratch:

```
python database.py
python -m CreateTestData.createSettings
python mainMenuGUI.py
```

The first command creates the four SQLite files (`users.db`, `records.db`, `settings.db`, `versions.db`). The second puts in a placeholder API URL and key so the settings screens have something to read.

You'll need an administrator to do anything useful, and there's no way to create the first one from inside the app. So register an account on the login screen, then open `users.db` in something like DB Browser for SQLite and run:

```
UPDATE users SET role = 'Administrator' WHERE username = 'yourusername';
```

Sign in again, open Administration, and paste in a Mistral API key (you can make one at console.mistral.ai). After that you can promote or add everyone else from the app.

`CreateTestData/` has scripts that add some sample users and records. The sample records point at made-up file paths, so the viewer will say "Image not found" for them. For real ones, upload something from `TestImages/` through the app.

## What's in the repo

```
mainMenuGUI.py          starts the app, holds the window and switches between screens
loginSystemGUI.py       sign in and register
documentUploadGUI.py    choosing and checking files
htrTranscriptionGUI.py  sending images to the OCR model, saving records
reviewCorrectionGUI.py  record lists, side-by-side viewer, version history, approve/reject
databaseSearchGUI.py    search and the progress dashboard
administrationGUI.py    accounts, API key, upload limit, backups
database.py             creates the tables, plus a small connect helper
CreateTestData/         scripts for sample users, records and settings
TestImages/             scans I used for testing
```

`mainMenu.py`, `loginSystem.py`, `documentUpload.py`, `htrTranscription.py`, `reviewCorrection.py`, `databaseSearch.py` and `administration.py` are the command line versions I wrote first, before moving to a GUI. I've left them in because they show how the project developed. Only `loginSystemGUI.py` still imports from one of them.

Backups from the Administration page go into a `backups/` folder, in a subfolder named with the date and time.
