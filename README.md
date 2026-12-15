# Start here — [How to run QuickShop V3](HOW_TO_RUN.md)

New students: follow the step-by-step guide above for installation, launching, test tables, XML import and Excel export.

# Unit 13 Software Testing — Foundation Edition

Beginner-friendly BTEC Level 3 practical laboratory using QuickShop, Python, Tkinter and Excel.

## Getting started
Open the student folder in VS Code. Run `python quickshop_v1.py`. Read `requirements.txt` for client requirements (not pip dependencies). Install pytest with `python -m pip install pytest` and run `python -m pytest -q test_demo.py`.

## Assessment
Use the Excel workbook and PowerPoint supplied by your lecturer. See student/Practical_Guide.txt. Plan and execute unit, functional, system, acceptance and regression tests. Record defects and present findings. The corrected version and lecturer answers are withheld until appropriate. Five tables are a classroom target, not an official Pearson minimum.


## V3 Assignment evidence centre
Install `python -m pip install pytest openpyxl`, then run `python assignment_centre.py` or Start_Assignment_Centre.bat. Select a methodology tab, Add test, and double-click a row to update it. Add methodology creates another tab. Use Original runner to execute pytest, then Import XML and choose results.xml in the appropriate tab. Import each run only once; imported cases need requirement IDs and expected results completed manually. Use unique IDs, version labels, and Save snapshot for history. Export Excel creates a new workbook; Blank workbook creates an empty template. Excel edits do not sync back into Python. Local evidence is ignored by Git; back it up privately. The original runner remains unchanged. V3 GUI has not yet been tested on Windows.
