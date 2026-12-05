OSRS_AFK_Finder gets latest G.E. prices from [RuneScape wiki](https://prices.runescape.wiki/api/v1/osrs/latest) and calculates best profit/second. 

While mostly hand written, Google AI was used as an assistant to fix some Typo's and Syntax errors.

This script is intended as a useful project for when I am looking for something to afk on OSRS. It also serves as a way for me to practice more on Python.

TODO:
	1. Allow the use of a local Methods.Json instead of relying on pulling from GitHub everyrun.(For those that wish to add their own methods)
	2. Add Level requirements to Each Method.
	3. Add ability to add username to script through an argument and save the username for future runs.
	4. Compare Player levels to requirements to optionally filter out methods you cant currently do.
	5. Thread the Requests to speed up initialization of the script. 
	6. Change script to sort by profit/time rather than raw profit

### Command Line Interface

```bash
python Afk_finder.py
```
Example
```bash
python3 Afk_finder.py -a -e decant
```





#### Available Flags
```text
List of Available Categories
---------------------------------------------------------------------------------------------------------------------
Long Name     | Alias     | Alt Alias
---------------------------------------------------------------------------------------------------------------------
collecting    |   co      | Collect
crafting      |   cr      | craft
decanting     |    d      | decant
enchanting    |    e      | enchant
fletching     |    f      | fletch
herblore      |           | herb
making        |    m      | making
smithing      |    s      | smith
---------------------------------------------------------------------------------------------------------------------
Long argument | Short Alias | Description                                   | Usage
---------------------------------------------------------------------------------------------------------------------
-all          |     -a      | Displays every method sorted by Profit        | python Afk_finder.py -a
-include      |     -i      | Sorts out all methods not specifically listed | python Afk_finder.py -include <Category>
-exclude      |     -e      | Sorts out only methods specifically listed    | python Afk_finder.py -exclude <Category>
```

