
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
    result = subprocess.run(["pgrep", "-f", 'net.minecraft.client.main.Main'], capture_output=True, text=True)
    if result.returncode == 0:
        return True, int(result.stdout.strip())
    return False, None
    # result.returncode return  0 - process found; 1 - process not found; Other - error
    # result.stdout (normal output); result.stderr (error output) 

def main():

    time_limit = 3600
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
            if running[0]:
                start_time = time.time()
        if running[0] and not was_running and start_time is None: # checks if is running and it had started
            start_time = time.time()
            print("Minecraft started")
        if was_running and not running[0]:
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
        if iterator == 15 and running[0]:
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
        if running[0]:
            live_total = total_time + (time.time() - start_time)
            remaining_time = time_limit - live_total
        else:
            remaining_time = time_limit - total_time
            start_time = None
        if remaining_time <= 0 and running[0]:
            subprocess.run([
                "pkill",
                "-TERM",
                "-f",
                "net.minecraft.client.main.Main"
            ])


        was_running = running[0]
        iterator += 1
        time.sleep(2)

if __name__ == '__main__':
    main()