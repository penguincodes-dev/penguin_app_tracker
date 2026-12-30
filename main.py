import subprocess, time, sqlite3
# subprocess = allows python to execute Linux commands 
from datetime import datetime

import os, sys, signal, fcntl

# keep the files next to main.py, no matter where you run it from
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "penguin_app_tracker.db")
PID_PATH = os.path.join(BASE_DIR, "monitor.pid")

def get_monitor_pid():
    # the running monitor holds a lock on the PID file
    with open(PID_PATH, "a+") as file:
        try:
            fcntl.flock(file, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return None
        except BlockingIOError:
            file.seek(0)
            return int(file.read() or 0)

def start_monitoring():
    if get_monitor_pid() is not None:
        print("Monitoring is already running!")
        return

    subprocess.Popen(
        [sys.executable, os.path.abspath(__file__), "monitor"],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True
    )
    print("Monitoring started.")

def stop_monitoring():
    pid = get_monitor_pid()
    if pid:
        os.kill(pid, signal.SIGTERM)
        print("Monitoring stopped.")
    else:
        print("Monitoring is not running.")

connection = sqlite3.connect(DB_PATH)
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

    print(rf"""
           / ⣰⡟⠋⠉⠉⠉⠋⠉⠉⠛⣳⡄
    ('>   /  ⢼  ⣤⠄     ⣼⡇
   //-\--X   ⢺⣏⠄⣨⡿⠂⣀⣀⡀⠄⢾⡇
   (\_/)     ⣹⡧⠄⠉⠄⠄⠉⠋⠙⠄⢾⡇
    ~ ~      ⠘⣷⣤⡤⣤⡤⣤⢤⣤⣤⠿⠃
   PENGUIN APP GUARD 
   Type 'help' to see all available commands.""")
    while True:
        try:
            process = input("> ")
            
            if process == 'add':
                app_name = input("What application do you want to monitor?\n> ")
                app_process = input("Enter its process identifier:\n> ")
                while True:
                    try:
                        app_time_limit = int(input("Enter daily time limit (minutes):\n> "))
                        break
                    except ValueError:
                        print("Use a whole number!")


                duplicate = is_app_registered(app_process)
                if not duplicate:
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
                else:
                    print("Application already registered!")
            elif process == "remove":
                if are_there_any_apps():
                    apps_available = cursor.execute("""
                        SELECT * FROM applications;
                    """).fetchall()

                    print("Available apps:\n") 
                    for app in apps_available:
                        print(app[0], ".", app[1])
                    print("Type '-' to escape")
                    app_name = input("What application do you want to remove?\n> ")

                    if app_name != "-":
                        result = cursor.execute("""
                            SELECT id FROM applications
                            WHERE name = ?;
                        """, (app_name,)).fetchone()
                        if result is not None:

                            cursor.execute("""
                                DELETE FROM sessions
                                WHERE application_id = ?;
                            """, (result[0],))

                            cursor.execute("""
                                DELETE FROM applications
                                WHERE id = ?;
                            """, (result[0],))
                            
                            connection.commit()
                            print("Application deleted successfully")
                        else:
                            print("Application nonexistent.")
                    else:
                        print("Nothing was removed")
                else:
                    print("You need at least one application to remove.")
            elif process == 'help':
                print("  Commands:")
                print("  add    - Add an application to monitor")
                print("  remove - Remove a monitored application")
                print("  start  - Start application monitoring")
                print("  stop   - Stop application monitoring")
                print("\n  Exiting application")
                print("  exit   - Exit Penguin App Guard")
                print("  Ctrl+C - Exit the menu (monitoring keeps running)")
                # in the future we will add 
            elif process == 'start':
                if are_there_any_apps():
                    start_monitoring()
            elif process == 'stop':
                stop_monitoring()
            elif process == 'exit':
                print()
                print("Exiting application...")
                break    
            else:
                print("  Invalid command.")
                print("  Type 'help' to see available commands.")
            
        except KeyboardInterrupt:
            print()
            print("Exiting application...")
            break

def is_app_registered(app_process):
    result = cursor.execute("""
        SELECT id
        FROM applications
        WHERE process_name = ?
    """, (app_process,)).fetchone()

    return result is not None

def are_there_any_apps():
    result = cursor.execute(""" 
        SELECT * FROM applications
    """)
    return result.fetchone() is not None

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
def check_todays_date(monitor_cursor, application_id, app_date):
    if app_date != get_todays_date():
        monitor_cursor.execute("""
            UPDATE sessions
            SET date = ?, total_duration = 0
            WHERE application_id = ?
        """, (get_todays_date(), application_id))
        monitor_cursor.connection.commit()
        return True
    return False

# get the time when an app has started
def get_start_time(running, was_running, start_time, date_changed):
    if (running and not was_running and start_time is None) or (running and was_running and start_time is None and date_changed):
        return time.time()
    else:
        return start_time
# calculate the duration when the app has closed
def calculate_duration_app_closed(monitor_cursor, was_running, running, start_time, application_id, total_time, remaining_time, time_limit, ):
    if was_running and not running:
        end_time = time.time()
        duration =  end_time - start_time
        total_time += duration
        monitor_cursor.execute("""
            UPDATE sessions
            SET date = ?, total_duration = ?
            WHERE application_id = ?
        """, (get_todays_date(), total_time, application_id))
        monitor_cursor.connection.commit()
        remaining_time = time_limit - total_time
        start_time = None
        return remaining_time, start_time, total_time
    return remaining_time, start_time, total_time

def update_running_duration(monitor_cursor, running, start_time, total_time, application_id, remaining_time, time_limit, date_changed):
    if running and date_changed:
        current_time = time.time()
        start_time = current_time
        total_time = 0
        monitor_cursor.execute("""
            UPDATE sessions
            SET date = ?, total_duration = ?
            WHERE application_id = ?
        """, (get_todays_date(), total_time, application_id))
        monitor_cursor.connection.commit()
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
        monitor_cursor.execute("""
            UPDATE sessions
            SET date = ?, total_duration = ?
            WHERE application_id = ?
        """, (get_todays_date(), total_time, application_id))
        monitor_cursor.connection.commit()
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

# when each over-limit app was first asked to close
term_sent = {}

def time_limit_reached(remaining_time, running, process):
    if remaining_time > 0 or not running:
        term_sent.pop(process, None)
        return
    first_try = term_sent.setdefault(process, time.time())
    # ask politely first, then force it: an app can ignore TERM but not KILL
    sig = "-KILL" if time.time() - first_try >= 2 else "-TERM"
    subprocess.run(["pkill", sig, "-x", process])

def get_application_session(monitor_cursor, application_id):
    session = monitor_cursor.execute("""
        SELECT id, application_id, date, total_duration
        FROM sessions
        WHERE application_id = ?
    """, (application_id,)).fetchone()
    if session == None:
        monitor_cursor.execute(""" 
        INSERT INTO sessions (application_id, date, total_duration)
        VALUES (?, ?, ?)
        """, (application_id, get_todays_date(), 0))
        monitor_cursor.connection.commit()
        return  monitor_cursor.execute("""
            SELECT id, application_id, date, total_duration
            FROM sessions
            WHERE application_id = ?
        """, (application_id,)).fetchone()
    return session

# fetch all the apps from the database 
def get_applications(monitor_cursor):
    return monitor_cursor.execute("""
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

    monitor_connection = sqlite3.connect(DB_PATH)
    monitor_connection.execute("PRAGMA foreign_keys = ON")
    monitor_cursor = monitor_connection.cursor()

    applications = get_applications(monitor_cursor)
    if not applications:
        print("   You need at least one application to start monitoring.")
        monitor_connection.close()
        return

    # keep this file open: closing it releases the lock
    pid_file = open(PID_PATH, "a+")
    try:
        fcntl.flock(pid_file, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        return
    pid_file.truncate(0)
    pid_file.write(str(os.getpid()))
    pid_file.flush()
    app_states = {}

    for application in applications:
        application_id = application[0]

        session = get_application_session(monitor_cursor, application_id)
        date = check_todays_date(monitor_cursor, application[0], session[2])
        

        app_states[application_id] = {
                "was_running": False,
                "start_time": None,
                "total_time": 0 if date else session[3]
            }
    try:
        while True:
            applications = get_applications(monitor_cursor)
            for application in applications:
                application_id = application[0]

                session = get_application_session(monitor_cursor, application[0])
                date_changed = check_todays_date(monitor_cursor, application[0], session[2])
                if application_id not in app_states:
                    app_states[application_id] = {
                        "was_running": False,
                        "start_time": None,
                        "total_time": 0 if date_changed else session[3]
                    }
                
                was_running = app_states[application[0]]["was_running"]
                start_time = None if date_changed else app_states[application[0]]["start_time"]
                total_time = 0 if date_changed else app_states[application[0]]["total_time"] 


                running = is_app_running(application[2])
                remaining_time = application[3] - total_time 


                start_time = get_start_time(running, was_running, start_time, date_changed)

                remaining_time, start_time, total_time = calculate_duration_app_closed(monitor_cursor, was_running, running, start_time, application[0], total_time, remaining_time, application[3])

                remaining_time, start_time, total_time = update_running_duration(monitor_cursor, running, start_time, total_time, application[0], remaining_time, application[3], date_changed)

                remaining_time, start_time = calculate_remaining_time(application[3], remaining_time, start_time, total_time, running)

                time_limit_reached(remaining_time, running, application[2])

                app_states[application[0]] = {
                    "was_running": running,
                    "start_time": start_time,
                    "total_time": total_time
                }
            
            time.sleep(0.25) # every 25 milliseconds    
    finally:
        pid_file.close()
def main():
    welcome()
    

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "monitor":
        monitor_applications()
    else:
        main()