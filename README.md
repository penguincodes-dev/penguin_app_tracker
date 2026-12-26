# penguin game tracker

A simple python project that tracks minecraft playtime on linux.

## features

- detects when minecraft is running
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
git clone https://github.com/penguincodes-dev/penguin_game_tracker.git
cd penguin_game_tracker
python main.py
```

## how it works

1. checks if minecraft is running using `pgrep`
2. tracks the time while the game is running
3. saves the total time in an sqlite database
4. checks if the current date has changed
5. closes minecraft when the daily limit is reached using `pkill`

## configuration

the time limit can be changed in `main.py`.

```python
time_limit = 3600 # 60 minutes
```

the value is in seconds.

## status

currently in development.

built with python and sqlite.