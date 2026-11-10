import sqlite3
from OldFunctions.loginSystem import connect_to_db

con, cur = connect_to_db('records.db')
cur.execute("""
        INSERT INTO records (documentID, documentName, filePath, transcription, documentDate, status, submittedBy, reviewerID, comments)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (3, "Magna Carta Excerpt", "documents/magna_carta_excerpt.pdf", "No free man shall be seized or imprisoned except by the lawful judgement of his equals or by the law of the land.", "1215-06-15", "Pending", 1, "", ""))
con.commit()
con.close()

con, cur = connect_to_db('records.db')
cur.execute("""
        INSERT INTO records (documentID, documentName, filePath, transcription, documentDate, status, submittedBy, reviewerID, comments)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (4, "Domesday Survey Entry", "documents/domesday_survey_entry.pdf", "In this manor there are four hides of land, a mill worth ten shillings, and woodland for forty pigs.", "1086-08-01", "Pending Review", 2, "", ""))
con.commit()
con.close()

con, cur = connect_to_db('records.db')
cur.execute("""
        INSERT INTO records (documentID, documentName, filePath, transcription, documentDate, status, submittedBy, reviewerID, comments)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (5, "Letter from a Plague Village", "documents/plague_village_letter.pdf", "The sickness has reached our parish. We have closed the roads and ask our neighbours to leave provisions at the boundary stone.", "1666-09-07", "Pending", 3, "", ""))
con.commit()
con.close()

con, cur = connect_to_db('records.db')
cur.execute("""
        INSERT INTO records (documentID, documentName, filePath, transcription, documentDate, status, submittedBy, reviewerID, comments)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (6, "Ship's Log - HMS Endeavour", "documents/endeavour_ships_log.pdf", "Fair weather, light breeze from the south east. Land sighted at noon bearing west north west.", "1770-04-19", "Pending Review", 1, "", ""))
con.commit()
con.close()

con, cur = connect_to_db('records.db')
cur.execute("""
        INSERT INTO records (documentID, documentName, filePath, transcription, documentDate, status, submittedBy, reviewerID, comments)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (7, "Parish Baptism Register", "documents/parish_baptism_register.pdf", "Baptised this day, Thomas, son of John Fairweather, blacksmith, and Mary his wife.", "1742-03-12", "Pending", 2, "", ""))
con.commit()
con.close()

con, cur = connect_to_db('records.db')
cur.execute("""
        INSERT INTO records (documentID, documentName, filePath, transcription, documentDate, status, submittedBy, reviewerID, comments)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (8, "Declaration Draft Notes", "documents/declaration_draft_notes.pdf", "Notes on the grievances to be set before the assembly, with amendments to the second paragraph.", "1776-06-28", "Pending Review", 3, "", ""))
con.commit()
con.close()

con, cur = connect_to_db('records.db')
cur.execute("""
        INSERT INTO records (documentID, documentName, filePath, transcription, documentDate, status, submittedBy, reviewerID, comments)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (9, "Battle of Waterloo Dispatch", "documents/waterloo_dispatch.pdf", "The enemy has been forced from the field. Our losses are heavy but the position is held.", "1815-06-19", "Pending", 1, "", ""))
con.commit()
con.close()

con, cur = connect_to_db('records.db')
cur.execute("""
        INSERT INTO records (documentID, documentName, filePath, transcription, documentDate, status, submittedBy, reviewerID, comments)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (10, "Factory Inspector's Report", "documents/factory_inspector_report.pdf", "Found children under nine employed at the mill contrary to the Act. The owner has been warned.", "1834-11-03", "Pending Review", 2, "", ""))
con.commit()
con.close()

con, cur = connect_to_db('records.db')
cur.execute("""
        INSERT INTO records (documentID, documentName, filePath, transcription, documentDate, status, submittedBy, reviewerID, comments)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (11, "Railway Opening Notice", "documents/railway_opening_notice.pdf", "The public are informed that the line between Liverpool and Manchester will open for passenger traffic on Wednesday next.", "1830-09-10", "Pending", 3, "", ""))
con.commit()
con.close()

con, cur = connect_to_db('records.db')
cur.execute("""
        INSERT INTO records (documentID, documentName, filePath, transcription, documentDate, status, submittedBy, reviewerID, comments)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (12, "Great Exhibition Ticket Record", "documents/great_exhibition_tickets.pdf", "Season tickets issued: gentlemen three guineas, ladies two guineas. Daily admission one shilling.", "1851-05-01", "Pending Review", 1, "", ""))
con.commit()
con.close()

con, cur = connect_to_db('records.db')
cur.execute("""
        INSERT INTO records (documentID, documentName, filePath, transcription, documentDate, status, submittedBy, reviewerID, comments)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (13, "Crimean War Hospital Letter", "documents/crimean_hospital_letter.pdf", "We are in want of clean linen and fresh water. The wards are overcrowded and supplies are slow to arrive.", "1854-12-14", "Pending", 2, "", ""))
con.commit()
con.close()

con, cur = connect_to_db('records.db')
cur.execute("""
        INSERT INTO records (documentID, documentName, filePath, transcription, documentDate, status, submittedBy, reviewerID, comments)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (14, "Census Return - Household 47", "documents/census_household_47.pdf", "Head of household: William Hart, age 42, coal miner. Wife: Ellen, 39. Children: four.", "1881-04-03", "Pending Review", 3, "", ""))
con.commit()
con.close()

con, cur = connect_to_db('records.db')
cur.execute("""
        INSERT INTO records (documentID, documentName, filePath, transcription, documentDate, status, submittedBy, reviewerID, comments)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (15, "Suffrage Meeting Minutes", "documents/suffrage_meeting_minutes.pdf", "Resolved that the society shall petition Parliament and hold a public meeting in the town hall next month.", "1908-02-21", "Pending", 1, "", ""))
con.commit()
con.close()

con, cur = connect_to_db('records.db')
cur.execute("""
        INSERT INTO records (documentID, documentName, filePath, transcription, documentDate, status, submittedBy, reviewerID, comments)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (16, "Titanic Passenger Manifest Page", "documents/titanic_manifest_page.pdf", "Third class passengers embarked at Southampton, berths allocated on F deck.", "1912-04-10", "Pending Review", 2, "", ""))
con.commit()
con.close()

con, cur = connect_to_db('records.db')
cur.execute("""
        INSERT INTO records (documentID, documentName, filePath, transcription, documentDate, status, submittedBy, reviewerID, comments)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (17, "Trench Letter Home", "documents/trench_letter_home.pdf", "Dear Mother, we are well enough though the rain has not stopped for a week. Tell Father not to worry.", "1916-07-02", "Pending", 3, "", ""))
con.commit()
con.close()

con, cur = connect_to_db('records.db')
cur.execute("""
        INSERT INTO records (documentID, documentName, filePath, transcription, documentDate, status, submittedBy, reviewerID, comments)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (18, "Armistice Telegram", "documents/armistice_telegram.pdf", "Hostilities will cease at eleven hours today. Troops will stand fast on the line reached.", "1918-11-11", "Pending Review", 1, "", ""))
con.commit()
con.close()

con, cur = connect_to_db('records.db')
cur.execute("""
        INSERT INTO records (documentID, documentName, filePath, transcription, documentDate, status, submittedBy, reviewerID, comments)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (19, "Evacuation Notice", "documents/evacuation_notice.pdf", "Children of this school will assemble at the station at 8 a.m. with gas mask, change of clothing and food for the day.", "1939-09-01", "Pending", 2, "", ""))
con.commit()
con.close()

con, cur = connect_to_db('records.db')
cur.execute("""
        INSERT INTO records (documentID, documentName, filePath, transcription, documentDate, status, submittedBy, reviewerID, comments)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (20, "Ration Book Record", "documents/ration_book_record.pdf", "Weekly allowance: bacon 4oz, butter 2oz, sugar 8oz, tea 2oz, one fresh egg where available.", "1941-01-15", "Pending Review", 3, "", ""))
con.commit()
con.close()

con, cur = connect_to_db('records.db')
cur.execute("""
        INSERT INTO records (documentID, documentName, filePath, transcription, documentDate, status, submittedBy, reviewerID, comments)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (21, "VE Day Council Minutes", "documents/ve_day_council_minutes.pdf", "The council agreed to fund street celebrations and to ring the church bells at noon.", "1945-05-08", "Pending", 1, "", ""))
con.commit()
con.close()

con, cur = connect_to_db('records.db')
cur.execute("""
        INSERT INTO records (documentID, documentName, filePath, transcription, documentDate, status, submittedBy, reviewerID, comments)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (22, "NHS Founding Leaflet", "documents/nhs_founding_leaflet.pdf", "Your new National Health Service begins on the 5th July. Everyone can use it, rich or poor.", "1948-07-05", "Pending Review", 2, "", ""))
con.commit()
con.close()