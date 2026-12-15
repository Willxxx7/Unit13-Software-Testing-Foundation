"""V3 evidence centre. Existing QuickShop runner remains available."""
import csv, json, datetime, pathlib, subprocess, sys, tkinter as tk
from tkinter import ttk, simpledialog, messagebox, filedialog
from xml.etree import ElementTree as ET
from collections import Counter
from openpyxl import Workbook
from openpyxl.chart import BarChart, PieChart, Reference
from openpyxl.styles import Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import CellIsRule
from openpyxl.worksheet.table import Table, TableStyleInfo

ROOT = pathlib.Path(__file__).resolve().parent
STORE = ROOT / "local_evidence"
STORE.mkdir(exist_ok=True)
FILE = STORE / "records.json"
CORE = ["Unit", "Functional", "System", "Acceptance", "Regression"]
FIELDS = ["ID","Requirement","Title","Steps","Data","Expected","Actual","Status","Importance","Version","Evidence","Date"]
STATUSES = ["Pass","Fail","Skipped","Error","Not run"]
state = json.loads(FILE.read_text(encoding="utf-8")) if FILE.exists() else {"methods":CORE.copy(),"rows":[],"defects":[],"history":[]}
def save():
    tmp = FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(state,indent=2),encoding="utf-8")
    tmp.replace(FILE)
def counts(method=None):
    return Counter(r["Status"] for r in state["rows"] if method is None or r["Method"]==method)
def export(blank=False):
    wb=Workbook()
    d=wb.active
    d.title="Dashboard"
    d.append(["Method",*STATUSES])
    for i,m in enumerate(state["methods"],2):
        ws=wb.create_sheet(m)
        ws.append(FIELDS)
        rows=[] if blank else [r for r in state["rows"] if r["Method"]==m]
        for r in rows: ws.append([r.get(k,"") for k in FIELDS])
        for _ in range(30): ws.append([""]*len(FIELDS))
        tab=Table(displayName=f"Tests{i}",ref=f"A1:L{ws.max_row}")
        tab.tableStyleInfo=TableStyleInfo(name="TableStyleMedium2",showRowStripes=True)
        ws.add_table(tab)
        dv=DataValidation(type="list",formula1='"Pass,Fail,Skipped,Error,Not run"')
        ws.add_data_validation(dv); dv.add("H2:H10000")
        for status,color in [("Pass","C6EFCE"),("Fail","FFC7CE"),("Skipped","FFEB9C"),("Error","E4D5FF")]:
            ws.conditional_formatting.add("H2:H10000",CellIsRule(operator="equal",formula=[f'"{status}"'],fill=PatternFill("solid",fgColor=color)))
        d.append([m,*[f'=COUNTIFS(\'{m}\'!A2:A10000,"<>",\'{m}\'!H2:H10000,"{s}")' for s in STATUSES]])
    end=d.max_row
    d.append(["Total",*[f"=SUM({c}2:{c}{end})" for c in "BCDEF"]])
    d.append(["Executed pass rate",f"=IFERROR(B{end+1}/SUM(B{end+1}:C{end+1},E{end+1}),0)"])
    d.cell(end+2,2).number_format="0.0%"
    chart=BarChart(); chart.title="Outcomes by methodology"; chart.grouping="stacked"; chart.overlap=100
    chart.add_data(Reference(d,min_col=2,max_col=6,min_row=1,max_row=end),titles_from_data=True)
    chart.set_categories(Reference(d,min_col=1,min_row=2,max_row=end)); d.add_chart(chart,"H2")
    pie=PieChart(); pie.title="Overall outcomes"; pie.add_data(Reference(d,min_col=2,max_col=6,min_row=end+1,max_row=end+1),from_rows=True); pie.set_categories(Reference(d,min_col=2,max_col=6,min_row=1,max_row=1)); d.add_chart(pie,"H18")
    for name,headers,key in [("Defects",["ID","Test ID","Description","Severity","Status"],"defects"),("History",["Date","Version",*STATUSES],"history"),("Requirements",["ID","Requirement"],None),("Improvements",["Finding","Proposed test","Reason"],None)]:
        ws=wb.create_sheet(name); ws.append(headers)
        if key and not blank:
            for r in state[key]: ws.append([r.get(k,"") for k in headers])
    for ws in wb:
        ws.freeze_panes="B2"
        for cell in ws[1]: cell.fill=PatternFill("solid",fgColor="17364D"); cell.font=Font(color="FFFFFF",bold=True)
        for col in ws.columns: ws.column_dimensions[col[0].column_letter].width=23
    path=STORE / ("Blank_" if blank else "Evidence_")
    path=path.with_name(path.name+datetime.datetime.now().strftime("%Y%m%d_%H%M%S_%f")+".xlsx")
    wb.save(path); return path
def import_xml(path,method,version):
    for i,case in enumerate(ET.parse(path).iter("testcase"),1):
        status=next((s for tag,s in [("error","Error"),("failure","Fail"),("skipped","Skipped")] if case.find(tag) is not None),"Pass")
        detail=next((case.find(t).get("message","") for t in ["error","failure","skipped"] if case.find(t) is not None),"Assertion passed; actual value not captured")
        row=dict.fromkeys(FIELDS,"")
        row.update(Method=method,ID=f"AUTO-{datetime.datetime.now():%Y%m%d%H%M%S%f}-{i}",Title=case.get("name",""),Actual=detail,Status=status,Version=version,Evidence=str(path),Date=datetime.date.today().isoformat())
        state["rows"].append(row)
    save()
def main():
    root=tk.Tk(); root.title("QuickShop V3 | Assignment evidence centre"); root.geometry("1250x760")
    toolbar=ttk.Frame(root,padding=8); toolbar.pack(fill="x")
    summary=ttk.Label(root,font=("Arial",18,"bold")); summary.pack(pady=8)
    canvas=tk.Canvas(root,height=170,bg="white"); canvas.pack(fill="x")
    tabs=ttk.Notebook(root); tabs.pack(fill="both",expand=True)
    def refresh():
        c=counts(); summary.config(text="  |  ".join(f"{s}: {c[s]}" for s in STATUSES))
        canvas.delete("all")
        maxn=max([1]+[sum(counts(m).values()) for m in state["methods"]])
        for i,m in enumerate(state["methods"]):
            x=15+i*max(100,1100//len(state["methods"])); y=130
            for s,color in zip(STATUSES,["#16834a","#dc2626","#d9a400","#805ad5","#999999"]):
                h=100*counts(m)[s]/maxn; canvas.create_rectangle(x,y-h,x+65,y,fill=color,outline=""); y-=h
            canvas.create_text(x+32,145,text=m,font=("Arial",9))
        for tab in tabs.tabs(): tabs.forget(tab)
        for m in state["methods"]+["Defects","History"]:
            frame=ttk.Frame(tabs); tabs.add(frame,text=m)
            fields=FIELDS if m in state["methods"] else (["ID","Test ID","Description","Severity","Status"] if m=="Defects" else ["Date","Version",*STATUSES])
            tree=ttk.Treeview(frame,columns=fields,show="headings")
            for k in fields: tree.heading(k,text=k); tree.column(k,width=120,stretch=False)
            scroll=ttk.Scrollbar(frame,orient="horizontal",command=tree.xview); tree.configure(xscrollcommand=scroll.set); scroll.pack(side="bottom",fill="x")
            tree.pack(fill="both",expand=True)
            rows=[r for r in state["rows"] if r["Method"]==m] if m in state["methods"] else state[m.lower()]
            for i,r in enumerate(rows): tree.insert("","end",iid=str(i),values=[r.get(k,"") for k in fields])
            def edit(event,rows=rows,fields=fields,tree=tree):
                if not tree.selection(): return
                r=rows[int(tree.selection()[0])]
                if "Method" not in r: return
                dialog(r["Method"],r)
            tree.bind("<Double-1>",edit)
    def dialog(method,existing=None):
        win=tk.Toplevel(root); win.title("Test record — "+method); entries={}
        for i,k in enumerate(FIELDS):
            ttk.Label(win,text=k).grid(row=i,column=0,sticky="w",padx=8,pady=3)
            e=ttk.Combobox(win,values=STATUSES,state="readonly",width=65) if k=="Status" else ttk.Entry(win,width=68)
            e.grid(row=i,column=1,padx=8,pady=3); entries[k]=e
            value=(existing or {}).get(k,"Not run" if k=="Status" else "")
            if k=="Status": e.set(value)
            else: e.insert(0,value)
        def commit():
            r={k:e.get().strip() for k,e in entries.items()}
            if not r["ID"] or not r["Requirement"] or not r["Expected"]: messagebox.showerror("Missing","ID, requirement and expected result required",parent=win); return
            if any(a is not existing and a["ID"]==r["ID"] for a in state["rows"]): messagebox.showerror("Duplicate","Use a unique ID",parent=win); return
            r["Method"]=method
            if existing is not None: existing.update(r)
            else: state["rows"].append(r)
            save(); win.destroy(); refresh()
        ttk.Button(win,text="Save record",command=commit).grid(row=len(FIELDS),column=1,pady=8)
    def selected():
        return tabs.tab(tabs.select(),"text")
    def add():
        m=selected()
        if m in state["methods"]: dialog(m)
    def method():
        m=simpledialog.askstring("New methodology","Name (letters and spaces, max 25)")
        if m and len(m)<=25 and all(c.isalpha() or c==" " for c in m) and m.casefold() not in [x.casefold() for x in state["methods"]+["Dashboard","Defects","History","Requirements","Improvements"]]:
            state["methods"].append(m); save(); refresh()
    def load():
        m=selected()
        if m not in state["methods"]: return
        p=filedialog.askopenfilename(filetypes=[("JUnit XML","*.xml")])
        if p:
            v=simpledialog.askstring("Version","Software version")
            if v:
                try: import_xml(p,m,v); refresh()
                except Exception as e: messagebox.showerror("Import failed",str(e))
    def defect():
        r={}
        for k in ["ID","Test ID","Description","Severity","Status"]:
            v=simpledialog.askstring("Defect",k)
            if v is None:return
            r[k]=v
        state["defects"].append(r); save(); refresh()
    def snapshot():
        v=simpledialog.askstring("History","Version / run label")
        if v: state["history"].append({"Date":datetime.datetime.now().isoformat(timespec="seconds"),"Version":v,**{s:counts()[s] for s in STATUSES}}); save(); refresh()
    def output(blank=False):
        try: messagebox.showinfo("Saved",str(export(blank)))
        except Exception as e: messagebox.showerror("Export failed",str(e))
    for label,cmd in [("Original runner",lambda:subprocess.Popen([sys.executable,str(ROOT/"test_centre.py")],cwd=ROOT)),("Add test",add),("Add methodology",method),("Import XML",load),("Add defect",defect),("Save snapshot",snapshot),("Export Excel",output),("Blank workbook",lambda:output(True))]:
        ttk.Button(toolbar,text=label,command=cmd).pack(side="left",padx=3)
    refresh(); root.mainloop()
if __name__=="__main__": main()
