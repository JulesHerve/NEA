def mainMenu():
    chosen = False
    while not chosen:
        print("Choose an option:")
        print("1. Document Upload")
        print("2. HTR and Transcription")
        print("3. Review and Correction")
        print("4. Database and Search")
        print("5. Administration")
        choice = input("Enter your choice (1-5): ")
        if choice == '1':
            print("Document Upload selected.")
            chosen = True
            # Call the function for Document Upload
        elif choice == '2':
            print("HTR and Transcription selected.")
            chosen = True
            # Call the function for HTR and Transcription
        elif choice == '3':
            print("Review and Correction selected.")
            chosen = True
            # Call the function for Review and Correction
        elif choice == '4':
            print("Database and Search selected.")
            chosen = True
            # Call the function for Database and Search
        elif choice == '5':
            print("Administration selected.")
            chosen = True
            # Call the function for Administration
        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    mainMenu() 