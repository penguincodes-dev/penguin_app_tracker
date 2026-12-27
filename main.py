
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



def main():

    time_limit = 3600 # Select the time limit
    session = cursor.execute("""
        SELECT date, total_duration 
        FROM sessions
        WHERE id = 1
    """).fetchone()
    total_time = session[1]
    remaining_time = time_limit - total_time
        
    was_running = False
    start_time = None
    iterator = 0 
    while True:
        today = datetime.now().date().isoformat()
        running = is_minecraft_running()
        if session[0] != today:
            cursor.execute("""
                UPDATE sessions
                SET date = ?, total_duration = 0
                WHERE id = 1
            """, (today,))
            connection.commit()

            total_time = 0
            iterator = 0
            session = (today, 0)
            if running:
                start_time = time.time()
                was_running = False
        if running and not was_running and start_time is None: # checks if is running and it had started
            start_time = time.time()
            print("Minecraft started")
        if was_running and not running:
            end_time = time.time()
            duration = end_time - start_time 
            total_time += duration
            cursor.execute("""
                UPDATE sessions
                SET date = ?, total_duration = ?
                WHERE id = 1;
            """, (today, total_time,))
            connection.commit()
            remaining_time = time_limit - total_time
            
            iterator = 0
        if iterator == 15 and running:
            current_time = time.time()
            elapsed_time = current_time - start_time
            total_time+=elapsed_time
            start_time = current_time
            cursor.execute("""
                UPDATE sessions
                SET date = ?, total_duration = ?
                WHERE id = 1;
            """, (today, total_time))
            connection.commit()
            remaining_time = time_limit - total_time

            iterator = 0
        if running:
            live_total = total_time + (time.time() - start_time)
            remaining_time = time_limit - live_total
        else:
            remaining_time = time_limit - total_time
            start_time = None
        if remaining_time <= 0 and running:
            subprocess.run([
                "pkill",
                "-TERM",
                "-f",
                "net.minecraft.client.main.Main"
            ])


        was_running = running
        iterator += 1
        time.sleep(2)

if __name__ == '__main__':
    welcome()
    