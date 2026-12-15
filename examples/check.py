import csv,sqlite3,pathlib
db=sqlite3.connect(':memory:')
db.execute('create table events(eid int,uid int,day int,channel text,event text,cents int)')
with pathlib.Path(__file__).with_name('events.csv').open() as f:
 r=csv.reader(f);next(r);db.executemany('insert into events values(?,?,?,?,?,?)',r)
print(db.execute("select count(distinct eid),count(distinct case when day between 2 and 6 then uid end) from events where event='view'").fetchone())
