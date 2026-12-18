"""Optional load after mysql.sql has created an empty portfolio schema."""
import getpass
import csv
import mysql.connector

db = mysql.connector.connect(host=input("Host: "), user=input("User: "),
                             password=getpass.getpass(), database="netflix_portfolio")
try:
    cur = db.cursor()
    for table in ["titles","countries","genres","actors","directors"]:
        with open(f"results/{table}.csv",encoding="utf8",newline="") as stream:
            rows = csv.reader(stream)
            params = ",".join(["%s"]*len(next(rows)))
            cur.executemany(f"INSERT INTO {table} VALUES ({params})",
                            [[v or None for v in row] for row in rows])
    db.commit()
finally:
    db.close()
