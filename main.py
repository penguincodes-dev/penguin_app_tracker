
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
   
   Add an app     ->  add
   Other commands -> help
   """)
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
            INSERt INTO sessions (application_id, date, total_duration)
            VALUES (?,?, ?)
        """, (application_id, datetime.now().date().isoformat(), 0))
        connection.commit()
        print("Application successfully added")
    elif process == 'help':
        print("SOME COMMANDS")
        # in the future we will add 

def is_app_running(process):
    # subprocess.run([command, arg1, arg2])
    # capture_output = True, returns both normal and error output. 
    # text = True, makes the output a string rather then bytes
    result = subprocess.run(["pgrep", "-f", str(process)], capture_output=True, text=True)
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
def check_todays_date(app_id, app_date, running):
    if app_date != get_todays_date():
        cursor.execute(f"""
            UPDATE sessions
            SET date = ?, total_duration = 0
            WHERE id = {app_id}
        """)
        connection.commit()
        # resets the values if the day has changed but it still runs 
        if running:
            return {start_time: time.time(), was_running: False}

# get the time when an app has started
def get_start_time(running, was_running, start_time):
    if running and not was_running and start_time is None:
        return time.time()

# calculate the duration when the app has closed
def calculate_duration_app_closed(was_running, running, start_time, app_id, total_duration, remaining_time):
    if was_running and not running:
        end_time = time.time()
        duration =  end_time - start_time
        total_duration += duration
        cursor.execute(f"""
            UPDATE sessions
            SET date ?, total_duration
            WHERE id = {app_id}
        """, (get_todays_date(), total_duration))
        connection.commit()
        remaining_time -= total_duration
        iterator = 0
        return remaining_time, iterator

def periodic_check(iterator, running, start_time, total_time, app_id):
    if iterator == 15 and running:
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
        
        cursor.execute(f"""
            UPDATE sessions
            SET date ?, total_duration
            WHERE id = {app_id}
        """, (get_todays_date(), total_duration))
        connection.commit()
        remaining_time -= total_duration
        iterator = 0
        return remaining_time, iterator

def calculate_remaining_time(time_limit, remaining_time, start_time, total_time, running):
    if running:
        live_total = total_time + (time.time() - start_time)
        remaining_time = time_limit - live_total
        return remaining_time
    else:  
        remaining_time = time_limit - total_time
        start_time = None
        return remaining_time, start_time

def time_limit_reached(remaining_time, running):
    if remaining_time <= 0 and running:
        subprocess.run([
                "pkill",
                "-TERM",
                "-f",
                "net.minecraft.client.main.Main"
            ])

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
        FROM applications
    """).fetchall()

def monitor_applications():
    applications = get_applications()
    sessions = get_sessions()

    while True:


        was_running = running
        iterator += 1
        time.sleep(1) # wait every second



def main():
    continue

if __name__ == '__main__':
    welcome()
    