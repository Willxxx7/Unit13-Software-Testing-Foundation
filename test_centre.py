import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path
import subprocess, sys, os, threading, queue
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
REPORT = ROOT / 'results.xml'
BG='#eef2f7'
COLORS={'Passed':'#15803d','Failed':'#dc2626','Skipped':'#d97706','Errors':'#7c3aed'}
root=tk.Tk()
root.title('QuickShop | Software Testing Dashboard')
root.geometry('1100x720')
root.minsize(850,620)
root.configure(bg=BG)
try: root.state('zoomed')
except tk.TclError: pass
status=tk.StringVar(value='Ready')
info=tk.StringVar(value='')
counts={k:0 for k in COLORS}
jobs=queue.Queue()
busy=False
style=ttk.Style()
style.configure('Treeview',rowheight=28,font=('Segoe UI',10))
style.configure('Treeview.Heading',font=('Segoe UI',10,'bold'))
style.configure('TButton',font=('Segoe UI',11),padding=10)
header=tk.Frame(root,bg='#183b56')
header.pack(fill='x')
tk.Label(header,text='QuickShop  |  Test Centre',font=('Segoe UI',24,'bold'),bg='#183b56',fg='white').pack(anchor='w',padx=24,pady=(12,0))
tk.Label(header,text='Unit 13 Software Testing • Foundation Edition',bg='#183b56',fg='white',font=('Segoe UI',11)).pack(anchor='w',padx=24,pady=(0,12))
body=tk.Frame(root,bg=BG)
body.pack(fill='both',expand=True,padx=16,pady=12)
nav=tk.Frame(body,bg='white',width=240)
nav.pack(side='left',fill='y',padx=(0,12))
nav.pack_propagate(False)
main=tk.Frame(body,bg=BG)
main.pack(side='left',fill='both',expand=True)
tk.Label(nav,text='Testing workflow',bg='white',font=('Segoe UI',15,'bold')).pack(pady=15)
def action(label,cmd):
    b=ttk.Button(nav,text=label,command=cmd)
    b.pack(fill='x',padx=12,pady=5)
    return b
def launch():
    subprocess.Popen([sys.executable,str(ROOT/'student/quickshop_v1.py')],cwd=ROOT)
def run_tests():
    global busy
    busy=True
    selected = 'student/test_full_demo.py' if mode.get() == 'Full demonstration' else 'student/test_demo.py'
    run_button.config(state='disabled')
    export_button.config(state='disabled')
    refresh_button.config(state='disabled')
    status.set('Running automated tests...')
    def worker():
        try:
            REPORT.unlink(missing_ok=True)
            p=subprocess.run([sys.executable,'-m','pytest','-v',selected,'--junitxml=results.xml'],cwd=ROOT,capture_output=True,text=True,encoding='utf-8',errors='replace')
            (ROOT/'test-output.txt').write_text(p.stdout+p.stderr,encoding='utf-8')
            jobs.put(('test',f'pytest exit code {p.returncode}. Full log: test-output.txt'))
        except Exception as e: jobs.put(('test',str(e)))
    threading.Thread(target=worker,daemon=True).start()
def export():
    if not REPORT.exists():
        messagebox.showinfo('No results','Run automated tests first.')
        return
    export_button.config(state='disabled')
    run_button.config(state='disabled')
    status.set('Generating Excel report...')
    def worker():
        try:
            p=subprocess.run([sys.executable,str(ROOT/'export_results.py')],cwd=ROOT,capture_output=True,text=True)
            jobs.put(('export' if p.returncode==0 else 'error',p.stdout.strip() if p.returncode==0 else p.stderr or p.stdout))
        except Exception as e: jobs.put(('error',str(e)))
    threading.Thread(target=worker,daemon=True).start()
mode=tk.StringVar(value='Full demonstration')
ttk.Label(nav,text='Choose test suite').pack(pady=(5,0))
ttk.Combobox(nav,textvariable=mode,values=['Basic demonstration','Full demonstration'],state='readonly',width=21).pack(padx=10,pady=8)
action('1. Launch QuickShop',launch)
run_button=action('2. Run automated tests',run_tests)
export_button=action('3. Export and open Excel',export)
refresh_button=action('Refresh dashboard',lambda:refresh())
action('Open evidence folder',lambda:os.startfile(str(ROOT)))
def log():
    p=ROOT/'test-output.txt'
    if p.exists(): os.startfile(str(p))
    else: messagebox.showinfo('No log','Run automated tests first.')
action('View full test log',log)
tk.Label(nav,text='A high pass rate does not prove that software is bug-free.',wraplength=205,justify='left',bg='white',fg='#475569',font=('Segoe UI',11)).pack(padx=12,pady=20)
cards=tk.Frame(main,bg=BG)
cards.pack(fill='x')
values={}
for i,(name,color) in enumerate(COLORS.items()):
    cards.columnconfigure(i,weight=1,uniform='cards')
    card=tk.Frame(cards,bg='white',highlightbackground='#dbe3ed',highlightthickness=1)
    card.grid(row=0,column=i,sticky='nsew',padx=3)
    tk.Label(card,text=name,bg='white',fg='#475569',font=('Segoe UI',11)).pack(pady=(8,0))
    values[name]=tk.Label(card,text='—',bg='white',fg=color,font=('Segoe UI',28,'bold'))
    values[name].pack(pady=(0,8))
tk.Label(main,textvariable=info,bg=BG,fg='#334155',font=('Segoe UI',11)).pack(anchor='w',pady=8)
charts=tk.Frame(main,bg=BG)
charts.pack(fill='both',expand=True)
charts.columnconfigure((0,1),weight=1,uniform='charts')
charts.rowconfigure(0,weight=1)
pie=tk.Canvas(charts,bg='white',highlightthickness=0,height=220)
bar=tk.Canvas(charts,bg='white',highlightthickness=0,height=220)
pie.grid(row=0,column=0,sticky='nsew',padx=3)
bar.grid(row=0,column=1,sticky='nsew',padx=3)
def draw(event=None):
    for c in (pie,bar): c.delete('all')
    w,h=pie.winfo_width(),pie.winfo_height()
    pie.create_text(w/2,20,text='Test outcome distribution',font=('Segoe UI',12,'bold'))
    total=sum(counts.values())
    d=max(10,min(w-40,h-65,180))
    x,y=w/2,(h+15)/2
    if total:
        angle=90
        for name,n in counts.items():
            if not n: continue
            extent=360*n/total
            if n==total: pie.create_oval(x-d/2,y-d/2,x+d/2,y+d/2,fill=COLORS[name],outline='')
            else: pie.create_arc(x-d/2,y-d/2,x+d/2,y+d/2,start=angle,extent=extent,fill=COLORS[name],outline='white')
            angle+=extent
        pie.create_oval(x-d*.31,y-d*.31,x+d*.31,y+d*.31,fill='white',outline='')
        pie.create_text(x,y,text=f'{total} tests',font=('Segoe UI',14,'bold'))
    else: pie.create_text(x,y,text='No test results')
    w,h=bar.winfo_width(),bar.winfo_height()
    bar.create_text(w/2,20,text='Results by status',font=('Segoe UI',12,'bold'))
    base=h-35
    top=48
    step=max(1,(w-24)/4)
    peak=max(1,*counts.values())
    for i,(name,n) in enumerate(counts.items()):
        x=12+step*(i+.5)
        bh=max(0,base-top)*n/peak
        bar.create_rectangle(x-step*.27,base-bh,x+step*.27,base,fill=COLORS[name],outline='')
        bar.create_text(x,base-bh-10,text=str(n))
        bar.create_text(x,base+14,text=name,font=('Segoe UI',9))
pie.bind('<Configure>',draw)
bar.bind('<Configure>',draw)
tk.Label(main,text='Individual test results',bg=BG,font=('Segoe UI',14,'bold')).pack(anchor='w',pady=(12,5))
table_frame=tk.Frame(main)
table_frame.pack(fill='both',expand=True)
tree=ttk.Treeview(table_frame,columns=('name','status','duration'),show='headings',height=5)
for col,label,width in [('name','Test name',300),('status','Outcome',100),('duration','Duration (seconds)',130)]:
    tree.heading(col,text=label)
    tree.column(col,width=width,anchor='w')
scroll=ttk.Scrollbar(table_frame,orient='vertical',command=tree.yview)
tree.configure(yscrollcommand=scroll.set)
scroll.pack(side='right',fill='y')
tree.pack(fill='both',expand=True)
for name,color in COLORS.items(): tree.tag_configure(name,foreground=color)
tk.Label(root,textvariable=status,bg='#183b56',fg='white',anchor='w',padx=20,pady=8).pack(fill='x',side='bottom')
def refresh():
    for k in counts: counts[k]=0
    for item in tree.get_children(): tree.delete(item)
    try:
        report=ET.parse(REPORT).getroot()
        for c in report.iter('testcase'):
            key='Errors' if c.find('error') is not None else 'Failed' if c.find('failure') is not None else 'Skipped' if c.find('skipped') is not None else 'Passed'
            counts[key]+=1
            tree.insert('', 'end',values=(c.get('name'),key,c.get('time','—')),tags=(key,))
        executed=counts['Passed']+counts['Failed']+counts['Errors']
        rate=f"{100*counts['Passed']/executed:.1f}%" if executed else 'N/A'
        info.set(f"Total results: {sum(counts.values())}   |   Executed pass rate: {rate}")
        for k,v in values.items(): v.config(text=str(counts[k]))
    except (OSError,ET.ParseError):
        info.set('No readable report. Select Run automated tests.')
        for v in values.values(): v.config(text='—')
    draw()
def poll():
    global busy
    try:
        kind,msg=jobs.get_nowait()
        if kind=='test':
            busy=False
            refresh()
        elif kind=='export':
            try: os.startfile(msg)
            except OSError as e: messagebox.showerror('Cannot open Excel',str(e))
        else: messagebox.showerror('Export failed',msg)
        status.set(msg)
        for b in (run_button,export_button,refresh_button): b.config(state='normal')
    except queue.Empty: pass
    root.after(100,poll)
refresh()
poll()
root.mainloop()
