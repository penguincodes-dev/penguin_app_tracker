
```
           / ⣰⡟⠋⠉⠉⠉⠋⠉⠉⠛⣳⡄
    ('>   /  ⢼  ⣤⠄     ⣼⡇
   //-\--X   ⢺⣏⠄⣨⡿⠂⣀⣀⡀⠄⢾⡇
   (\_/)     ⣹⡧⠄⠉⠄⠄⠉⠋⠙⠄⢾⡇
    ~ ~      ⠘⣷⣤⡤⣤⡤⣤⢤⣤⣤⠿⠃
```

# penguin app tracker

*"No more 'just another 5 minutes'."*

A Linux CLI application that tracks the usage of registered graphical applications and enforces daily time limits.

Users can register applications and set a daily usage limit for each one. The tracker monitors application usage and automatically closes an application when its daily time limit is reached. Usage limits reset at the beginning of each new day.
## Features

- Track registered graphical applications.
- Set individual daily time limits.
- Save usage data with SQLite.
- Reset limits daily.
- Automatically close applications when limits are reached.
- Add or remove applications while monitoring.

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