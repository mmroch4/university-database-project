#! /usr/bin/python3
if __name__ == '__main__':
  import sys
  from src.app import app
  from src.database import db
  if len(sys.argv) != 2:
    print("Expected table name as argument")
    sys.exit(1)
  with app.app_context():
    data = db.execute('SELECT * FROM ' + sys.argv[1]).fetchall()
    print("%d results ..." % len(data))
    for d in data:
      print([ (c,d[c]) for c in d.keys()])
