from pathlib import Path
import xml.etree.ElementTree as ET
from openpyxl import Workbook
from openpyxl.chart import PieChart, Reference
from openpyxl.styles import Font, PatternFill
ROOT=Path(__file__).resolve().parent
wb=Workbook()
dash=wb.active
dash.title='Dashboard'
ws=wb.create_sheet('Automated results')
ws.append(['Test name','Class','Status','Duration (s)','Expected result','Actual result','Evidence'])
for c in ET.parse(ROOT/'results.xml').getroot().iter('testcase'):
    status='Pass'
    detail='Assertion passed; actual value not captured'
    for tag,label in [('error','Error'),('failure','Fail'),('skipped','Skipped')]:
        node=c.find(tag)
        if node is not None:
            status=label
            detail=node.get('message','') or node.text or label
            break
    ws.append([c.get('name'),c.get('classname'),status,float(c.get('time','0')),'See test specification',detail,'results.xml'])
    for cell in ws[ws.max_row]:
        if isinstance(cell.value,str): cell.data_type='s'
dash.append(['Outcome','Count'])
for s in ['Pass','Fail','Skipped','Error']:
    dash.append([s,f'=COUNTIF(\'Automated results\'!C2:C{max(2,ws.max_row)},A{dash.max_row+1})'])
dash.append(['Total','=SUM(B2:B5)'])
dash.append(['Executed pass rate','=IFERROR(B2/(B2+B3+B5),0)'])
dash['B7'].number_format='0.0%'
chart=PieChart()
chart.title='Test outcomes'
chart.add_data(Reference(dash,min_col=2,min_row=1,max_row=5),titles_from_data=True)
chart.set_categories(Reference(dash,min_col=1,min_row=2,max_row=5))
dash.add_chart(chart,'D2')
for sheet in [dash,ws]:
    sheet.freeze_panes='A2'
    for cell in sheet[1]:
        cell.font=Font(bold=True,color='FFFFFF')
        cell.fill=PatternFill('solid',fgColor='183B56')
    for col in sheet.columns:
        sheet.column_dimensions[col[0].column_letter].width=min(65,max(18,max(len(str(c.value or '')) for c in col)+2))
ws.auto_filter.ref=ws.dimensions
out=ROOT/'Automated_Results.xlsx'
if out.exists():
    from datetime import datetime
    out=ROOT/('Automated_Results_'+datetime.now().strftime('%Y%m%d_%H%M%S_%f')+'.xlsx')
wb.save(out)
print(out)
