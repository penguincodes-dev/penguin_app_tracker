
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

Users can register applications and set a daily usage limit for each one. The tracker monitors their running time and prevents an application from being launched again once its daily limit has been reached. Access is restored when the next day begins or when the application is removed from the tracking list.
 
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