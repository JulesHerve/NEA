from database import connect_to_db

con, cur = connect_to_db('backup.db')

cur.execute("DROP TABLE IF EXISTS users")
con.commit()
con.close()