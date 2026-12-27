
import subprocess, time, sqlite3
# subprocess = allows python to execute Linux commands 
from datetime import datetime

connection = sqlite3.connect("penguin_game_guard.db")
connection.execute("PRAGMA foreign_keys = ON")
cursor = connection.cursor()


#  Creating the applications database

cursor.execute("""
    CREATE TABLE IF NOT EXISTS applications (
        id INTEGER PRIMARY KEY,
        name TEXT,
        process_name TEXT,
        time_limit INTEGER
    )""")

#  Creating the session database

cursor.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY,
            application_id INTEGER,
            date TEXT,
            total_duration INTEGER,
            FOREIGN KEY (application_id) REFERENCES applications(id)
        )
    """)
connection.commit()


def welcome():

    print(f"""
           / ⣰⡟⠋⠉⠉⠉⠋⠉⠉⠛⣳⡄
    ('>   /  ⢼  ⣤⠄     ⣼⡇
   //-\--X   ⢺⣏⠄⣨⡿⠂⣀⣀⡀⠄⢾⡇
   (\_/)     ⣹⡧⠄⠉⠄⠄⠉⠋⠙⠄⢾⡇
    ~ ~      ⠘⣷⣤⡤⣤⡤⣤⢤⣤⣤⠿⠃
    
   PENGUIN APP GUARD
   
   Add an app       ->   add
   Other commands   ->  help
   Start monitoring -> start
   """)
    while True:
        process = input("> ")
        
        if process == 'add':
            app_name = input("What application do you want to monitor?\n> ")
            app_process = input("Enter its process identifier:\n> ")
            app_time_limit = int(input("Enter daily rime limit (minutes):\n> "))

            cursor.execute("""
                INSERT INTO applications (name, process_name, time_limit)
                VALUES (?, ?, ?)
            """, (app_name, app_process, app_time_limit*60))
            application_id = cursor.lastrowid
            cursor.execute("""
                INSERT INTO sessions (application_id, date, total_duration)
                VALUES (?,?, ?)
            """, (application_id, datetime.now().date().isoformat(), 0))
            connection.commit()
            print("Application successfully added")
        elif process == 'help':
            print("SOME COMMANDS")
            # in the future we will add 
        elif process == 'start':
            monitor_applications()

def is_app_running(process):
    # subprocess.run([command, arg1, arg2])
    # capture_output = True, returns both normal and error output. 
    # text = True, makes the output a string rather then bytes
    result = subprocess.run(["pgrep", "-x", str(process)], capture_output=True, text=True)
    if result.returncode == 0:
        return True
    elif result.returncode == 1:
        return False
    else:
        raise RuntimeError(f"pgrep failed: {result.stderr}")
    # result.returncode return  0 - process found; 1 - process not found; Other - error
    # result.stdout (normal output); result.stderr (error output) 

# get todays date
def get_todays_date():
    return datetime.now().date().isoformat()

# check if the date from the database is the same as the current date
def check_todays_date(application_id, app_date):
    if app_date != get_todays_date():
        cursor.execute("""
            UPDATE sessions
            SET date = ?, total_duration = 0
            WHERE application_id = ?
        """, (get_todays_date(), application_id))
        connection.commit()
        return True
    return False

# get the time when an app has started
def get_start_time(running, was_running, start_time, date_changed):
    if (running and not was_running and start_time is None) or (running and was_running and start_time is None and date_changed):
        return time.time()
    else:
        return start_time
# calculate the duration when the app has closed
def calculate_duration_app_closed(was_running, running, start_time, application_id, total_time, remaining_time, time_limit, ):
    if was_running and not running:
        end_time = time.time()
        duration =  end_time - start_time
        total_time += duration
        cursor.execute("""
            UPDATE sessions
            SET date = ?, total_duration = ?
            WHERE application_id = ?
        """, (get_todays_date(), total_time, application_id))
        connection.commit()
        remaining_time = time_limit - total_time
        start_time = None
        return remaining_time, start_time, total_time
    return remaining_time, start_time, total_time

def update_running_duration(running, start_time, total_time, application_id, remaining_time, time_limit, date_changed):
    if running and date_changed:
        current_time = time.time()
        start_time = current_time
        total_time = 0
        cursor.execute("""
            UPDATE sessions
            SET date = ?, total_duration = ?
            WHERE application_id = ?
        """, (get_todays_date(), total_time, application_id))
        connection.commit() 
        remaining_time = time_limit - total_time
        return remaining_time, start_time, total_time
    elif not running and date_changed:
        return remaining_time, None, 0
    elif running and not date_changed:
        current_time = time.time()
        elapsed_time = current_time - start_time
        total_time += elapsed_time
        start_time = current_time 
        
        # so we assign the start_time to the previous time checked  
        # EXEMPLIFICATION:
        #  start_time is 0 (means midnight) 
        #  15 seconds pass. elapsed_time 15 - 0 = 15
        #  update the total time
        #  start time becomes 15
        #  15 s.p. elapsed_time = 30-15 = 15
        #  update the total time
        #  start time becomes 30 
        #  this process on repeat
        #  ------------------------------------------------
        #   so total time is 30 seconds if we wouldn't have 
        #   done that we would have gotten 45 seconds
        #  ------------------------------------------------
        cursor.execute("""
            UPDATE sessions
            SET date = ?, total_duration = ?
            WHERE application_id = ?
        """, (get_todays_date(), total_time, application_id))
        connection.commit() 
        remaining_time = time_limit - total_time
        return remaining_time, start_time, total_time
    return remaining_time, start_time, total_time

def calculate_remaining_time(time_limit, remaining_time, start_time, total_time, running):
    if running:
        live_total = total_time + (time.time() - start_time)
        remaining_time = time_limit - live_total
        return remaining_time, start_time
    else:  
        remaining_time = time_limit - total_time
        start_time = None
        return remaining_time, start_time

def time_limit_reached(remaining_time, running, process):
    if remaining_time <= 0 and running:
        subprocess.run([
                "pkill",
                "-TERM",
                "-x",
                process
            ])

def get_application_session(application_id):
    session = cursor.execute("""
        SELECT id, application_id, date, total_duration
        FROM sessions
        WHERE application_id = ?
    """, (application_id,)).fetchone()
    if session == None:
        cursor.execute(""" 
        INSERT INTO sessions (application_id, date, total_duration)
        VALUES (?, ?, ?)
        """, (application_id, get_todays_date(), 0))
        connection.commit()
        return  cursor.execute("""
            SELECT id, application_id, date, total_duration
            FROM sessions
            WHERE application_id = ?
        """, (application_id,)).fetchone()
    return session

# fetch all the apps from the database 
def get_applications():
    return cursor.execute("""
        SELECT id, name, process_name, time_limit
        FROM applications
    """).fetchall()

# fetch all sessions from the database 
def get_sessions():
    return cursor.execute("""
        SELECT id, application_id, date, total_duration    
        FROM sessions
    """).fetchall()

def monitor_applications():
    applications = get_applications()

    app_states = {}

    for application in applications:
        application_id = application[0]

        session = get_application_session(application_id)
        date = check_todays_date(application[0], session[2])
        session = get_application_session(application_id)

        app_states[application_id] = {
                "was_running": False,
                "start_time": None,
                "total_time": 0 if date else session[3]
            }

    while True:
        for application in applications:
            session = get_application_session(application[0])
            date_changed = check_todays_date(application[0], session[2])
            
            was_running = app_states[application[0]]["was_running"]
            start_time = None if date_changed else app_states[application[0]]["start_time"]
            total_time = 0 if date_changed else app_states[application[0]]["total_time"] 

            running = is_app_running(application[2])
            remaining_time = application[3] - total_time 


            start_time = get_start_time(running, was_running, start_time, date_changed)

            remaining_time, start_time, total_time = calculate_duration_app_closed(was_running, running, start_time, application[0], total_time, remaining_time, application[3])

            remaining_time, start_time, total_time = update_running_duration(running, start_time, total_time, application[0], remaining_time, application[3], date_changed)

            remaining_time, start_time = calculate_remaining_time(application[3], remaining_time, start_time, total_time, running)

            time_limit_reached(remaining_time, running, application[2])

        
            app_states[application[0]] = {
                "was_running": running,
                "start_time": start_time,
                "total_time": total_time
            }
        time.sleep(1) # wait every second    
    
def main():
    welcome()

if __name__ == '__main__':
    main()
    
