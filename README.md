
```

           / ⣰⡟⠋⠉⠉⠉⠋⠉⠉⠛⣳⡄
    ('>   /  ⢼  ⣤⠄     ⣼⡇
   //-\--X   ⢺⣏⠄⣨⡿⠂⣀⣀⡀⠄⢾⡇
   (\_/)     ⣹⡧⠄⠉⠄⠄⠉⠋⠙⠄⢾⡇
    ~ ~      ⠘⣷⣤⡤⣤⡤⣤⢤⣤⣤⠿⠃
    
```

# penguin app tracker

A simple python project that tracks apps runtime on linux.

## features
(some features don't work at this current state)
- detects when app is running
- tracks total playtime
- saves data using sqlite
- resets the timer when a new day starts
- closes minecraft when the time limit is reached
- prevents playing again after reaching the daily limit

## requirements

- python 3
- linux
- pgrep / pkill

## setup

```bash
git clone https://github.com/penguincodes-dev/penguin_app_tracker.git
cd penguin_app_tracker
python main.py
```

## how it works

1. checks if app is running using `pgrep`
2. tracks the time while the app is running
3. saves the total time in an sqlite database
4. checks if the current date has changed
5. closes the app when the daily limit is reached using `pkill`


## status

currently in development.
(may not work at this state)
built with python and sqlite.