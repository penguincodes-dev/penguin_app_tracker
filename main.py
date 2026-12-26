
import subprocess, time, sqlite3
# subprocess = allows python to execute Linux commands 
from datetime import datetime

connection = sqlite3.connect("penguin_game_guard.db")

cursor = connection.cursor()

cursor.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY,
            date TEXT,
            total_duration INTEGER
        )
    """)

cursor.execute("""
    INSERT OR IGNORE INTO sessions (date, total_duration, id)
    VALUES (?, ?, 1)
""", (datetime.now().date().isoformat(), 0)
)
connection.commit()


def is_minecraft_running():
    # subprocess.run([command, arg1, arg2])
    # capture_output = True, returns both normal and error output. 
    # text = True, makes the output a string rather then bytes
    result = subprocess.run(["pgrep", "-af", 'net.minecraft.client.main.Main'], capture_output=True, text=True)
    return result.returncode == 0
    # result.returncode return  0 - process found; 1 - process not found; Other - error
    # result.stdout (normal output); result.stderr (error output) 

def main():

    time_limit = 5400
    remaining_time = time_limit
    session = cursor.execute("""
        SELECT date, total_duration 
        FROM sessions
        WHERE id = 1
    """).fetchone()
    total_time = session[1]
        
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
        if running and not was_running and start_time is None: # checks if is running and it had started
            start_time = time.time()
            print("Minecraft started")
        if was_running and not running:
            end_time = time.time()
            duration = end_time - start_time 
            total_time += duration
            remaining_time -= total_time
            cursor.execute("""
                UPDATE sessions
                SET date = ?, total_duration = ?
                WHERE id = 1;
            """, (today, total_time,))
            connection.commit()
            
            iterator = 0
        if iterator == 30 and running:
            current_time = time.time()
            elapsed_time = current_time - start_time
            total_time+=elapsed_time
            remaining_time -= total_time
            start_time = current_time
            cursor.execute("""
                UPDATE sessions
                SET date = ?, total_duration = ?
                WHERE id = 1;
            """, (today, total_time))
            connection.commit()

            iterator = 0

        if remaining_time == 0:
            print("")

        was_running = running
        iterator += 1
        time.sleep(2)

if __name__ == '__main__':
    main()