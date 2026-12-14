import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path
import subprocess, sys, os, threading
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
REPORT = ROOT / 'results.xml'
root = tk.Tk()
root.title('QuickShop Test Centre')
root.geometry('650x480')
summary = tk.StringVar()
status = tk.StringVar(value='Ready')
def refresh():
    try:
        cases = ET.parse(REPORT).getroot().iter('testcase')
        counts = dict(Passed=0, Failed=0, Skipped=0, Errors=0)
        for c in cases:
            key = 'Errors' if c.find('error') is not None else 'Failed' if c.find('failure') is not None else 'Skipped' if c.find('skipped') is not None else 'Passed'
            counts[key] += 1
        summary.set('   |   '.join(f'{k}: {v}' for k,v in counts.items()))
    except (OSError, ET.ParseError):
        summary.set('No readable test report yet. Run automated tests.')
def run_tests():
    button.config(state='disabled')
    status.set('Running tests...')
    def worker():
        try:
            REPORT.unlink(missing_ok=True)
            p = subprocess.run([sys.executable,'-m','pytest','-v','student/test_demo.py','--junitxml=results.xml'],cwd=ROOT,capture_output=True,text=True)
            (ROOT/'test-output.txt').write_text(p.stdout+p.stderr,encoding='utf-8')
            msg = f'pytest exit code: {p.returncode}. See test-output.txt.'
        except Exception as e:
            msg = str(e)
        root.after(0,lambda: finish(msg))
    threading.Thread(target=worker,daemon=True).start()
def finish(msg):
    status.set(msg)
    refresh()
    button.config(state='normal')
def export():
    p = subprocess.run([sys.executable,str(ROOT/'export_results.py')],cwd=ROOT,capture_output=True,text=True)
    if p.returncode:
        messagebox.showerror('Export failed',p.stderr or p.stdout)
    else:
        status.set(p.stdout.strip())
        os.startfile(p.stdout.strip())
ttk.Label(root,text='QuickShop Test Centre',font=('Arial',24,'bold')).pack(pady=18)
ttk.Label(root,textvariable=summary,font=('Arial',12)).pack(pady=12)
ttk.Button(root,text='Launch QuickShop',command=lambda:subprocess.Popen([sys.executable,str(ROOT/'student/quickshop_v1.py')],cwd=ROOT)).pack(fill='x',padx=70,pady=5)
button=ttk.Button(root,text='Run automated tests',command=run_tests)
button.pack(fill='x',padx=70,pady=5)
ttk.Button(root,text='Refresh dashboard',command=refresh).pack(fill='x',padx=70,pady=5)
ttk.Button(root,text='Export and open Excel results',command=export).pack(fill='x',padx=70,pady=5)
ttk.Button(root,text='Open evidence folder',command=lambda:os.startfile(str(ROOT))).pack(fill='x',padx=70,pady=5)
ttk.Label(root,textvariable=status,wraplength=580).pack(pady=20)
refresh()
root.mainloop()
