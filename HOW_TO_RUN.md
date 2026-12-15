# QuickShop V3 — How to run and use the project

## 1. First-time setup (Windows)
Install Python 3, Git and VS Code. Open PowerShell in a suitable development folder, not your home folder as a Git repository.

```powershell
git clone https://github.com/Willxxx7/Unit13-Software-Testing-Foundation.git
cd Unit13-Software-Testing-Foundation
code .
```

If code is not recognised, open VS Code and choose File > Open Folder. Trust the workspace only if you recognise the source.

## 2. Already cloned?
Open the existing repository folder in VS Code. In its terminal:
```powershell
Get-Location
git status
git pull --ff-only origin main
```
Check the path ends in Unit13-Software-Testing-Foundation. If Git reports local changes or a conflict, ask your lecturer before proceeding. Do not reset or delete your work.

## 3. Install dependencies
```powershell
python --version
python -m pip install pytest openpyxl
python -m tkinter
```
Close the Tkinter test window. student/requirements.txt contains client requirements, not Python packages.

## 4. Launch V3
```powershell
python assignment_centre.py
```
Or double-click Start_Assignment_Centre.bat in File Explorer. You should see methodology tabs, outcome totals and a toolbar. A fresh installation has no test records.

## 5. Run the application and automated tests
Click Original runner, then Launch QuickShop. Explore the application. Choose Basic demonstration or Full demonstration and run automated tests. The full V1 demonstration is expected to produce 8 passes, 2 failures and 2 skips; verify on your own machine. Failed assertions are useful evidence.

Alternatively, from the repository root:
```powershell
python student/quickshop_v1.py
python -m pytest -v student/test_full_demo.py --junitxml=results.xml
```
Close the application before running the second command. The XML file is replaced on subsequent runs; preserve copies privately when needed.

## 6. Import automated evidence
Return to V3. Select Unit (or the appropriate methodology for your suite), click Import XML, select results.xml and enter the software version. Import each run only once. The import assigns every case to the selected methodology; do not classify mixed suites indiscriminately. Double-click records to complete requirement IDs, expected results and other missing evidence. A passed assertion does not automatically capture the actual value.

## 7. Create your own testing tables
Select Unit, Functional, System, Acceptance or Regression. Click Add test. Enter a unique test ID, requirement ID, title, steps, data, expected result, importance and version. Set status to Not run until executed. After testing, double-click the row to record actual results, status, date and evidence. Save record.

Example plan: FT-01, REQ-03, quantity validation, enter 0 and calculate, expected error, status Not run. Record what actually happens yourself.

Click Add methodology to create another tab, e.g. Usability or Performance. Use letters and spaces, maximum 25 characters. Dashboard totals update from stored records. Use appropriate methods for your product, not just extra tabs.

## 8. Defects and history
Click Add defect to record a defect ID, linked test ID, description, severity and status. Click Save snapshot and supply a version/run label. Snapshots are cumulative totals, not isolated run statistics. Use version labels and preserve original reports for regression comparisons.

## 9. Excel
Click Export Excel to generate a timestamped workbook with Dashboard, methodology sheets, Defects, History, Requirements and Improvements. Click Blank workbook for an empty template. Files are saved in local_evidence. Open in Excel to calculate formulas and display charts. Add your own requirements and improvements. Excel edits do not sync back into Python. Keep copies of original evidence.

## 10. Adapt for Assignment 2
Read student/requirements.txt or your assigned product specification. Write your own tests in student/test_my_cases.py, importing the appropriate application functions. Run:
```powershell
python -m pytest -v student/test_my_cases.py --junitxml=results.xml
```
Import as above. Plan and execute appropriate manual tests too. The five core tables are a classroom target, not a Pearson numerical minimum. Submit your own test evidence, defect records, graphical and written evaluation, recommendations and presentation evidence according to the issued brief.

## 11. Troubleshooting
- File not found: check Get-Location and Get-ChildItem.
- No module named pytest or openpyxl: repeat the pip installation with the same Python interpreter.
- No Tkinter window: try python -m tkinter; ask your lecturer about installing a Python distribution with Tk support.
- No results: run tests with --junitxml=results.xml and import into V3.
- Excel file locked: close Excel and export again.
- Failed test: read the assertion and compare against the requirement; do not change expected results merely to pass.
- Unexpected errors: copy the terminal traceback for your lecturer.

## 12. Keep your work safe
local_evidence/records.json stores your V3 records. Back up the folder privately with screenshots and exported reports. Do not publish personal or assessment evidence to the public repository. The original runner remains available using python test_centre.py.

V3 has been committed but Windows execution has not yet been independently verified. The guide describes the implemented workflow, not a verified live demonstration.
