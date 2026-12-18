"""Export the board chart, Excel review workbook and PDF / slide briefing."""
import pandas as pd
import matplotlib.pyplot as plt
from pptx import Presentation
from pptx.util import Pt
from pptx.dml.color import RGBColor
from reportlab.pdfgen.canvas import Canvas


def read(name):
    return pd.read_csv(f"results/{name}.csv")


def chart():
    frame = read("comparable").pivot(index="added_year",columns="kind",values="additions")
    fig, ax = plt.subplots(figsize=(12,4.2),facecolor="#141923")
    ax.set_facecolor("#141923")
    for y,(year,(movies,tv)) in enumerate(frame.iterrows()):
        ax.barh(y,movies,height=.55,color="#ff5e69")
        ax.barh(y,tv,left=movies,height=.55,color="#65d9c5")
        for pos,text in [(movies/2,f"{movies} movies"),(movies+tv/2,f"{tv} shows")]:
            ax.text(pos,y,text,ha="center",va="center",weight="bold",color="#10141d",size=13)
        ax.text(-50,y,str(year),color="white",va="center",ha="right",size=14)
        ax.text(movies+tv+30,y,f"{movies+tv:,}",color="white",va="center",size=15,weight="bold")
    ax.set(xlim=(-175,1680),ylim=(2.55,-.55))
    ax.axis("off")
    fig.subplots_adjust(left=.02,right=.98,bottom=.14,top=.78)
    fig.text(.045,.85,"TV shows accounted for 64% of the increase in 2021",color="white",size=22,weight="bold")
    fig.text(.045,.065,"Recorded additions   /   1 January to 25 September each year     •     Source: Shivam Bansal, Netflix Movies and TV Shows",color="#c3cdda",size=11)
    fig.savefig("docs/comparison.png",dpi=140)
    plt.close(fig)


def excel():
    with pd.ExcelWriter("docs/Portfolio.xlsx",engine="xlsxwriter") as writer:
        book = writer.book
        summary = book.add_worksheet("Review")
        summary.hide_gridlines(2)
        summary.set_column("A:F",18)
        heading = book.add_format({"bold":True,"font_color":"white","bg_color":"#141923","font_size":16,"valign":"vcenter"})
        summary.set_row(0,38)
        summary.merge_range("A1:F1","  Netflix  /  Comparable additions through 25 September",heading)
        for name in ["annual","comparable","geography","quality","benchmark","segments","mix_test","clusters","repairs"]:
            df = read(name)
            df.to_excel(writer,sheet_name=name,index=False)
            ws = writer.sheets[name]
            ws.freeze_panes(1,1)
            ws.autofilter(0,0,len(df),len(df.columns)-1)
            for j,col in enumerate(df):
                ws.set_column(j,j,max(16,min(70,max(len(col),df[col].astype(str).str.len().max())+4)))
        summary.write_row(2,0,["Year","Movies","TV shows","Additions","YoY change","TV share"])
        pct = book.add_format({"num_format":"0.0%"})
        for i,(year,m,tv) in enumerate([(2019,932,408),(2020,944,419),(2021,993,505)],4):
            summary.write(i-1,0,year)
            for j,(kind,v) in enumerate([("Movie",m),("TV Show",tv)],1):
                summary.write_formula(i-1,j,f'=SUMIFS(comparable!C2:C7,comparable!A2:A7,A{i},comparable!B2:B7,"{kind}")',None,v)
            summary.write_formula(f"D{i}",f"=SUM(B{i}:C{i})",None,m+tv)
            if i>4:
                summary.write_formula(f"E{i}",f"=D{i}/D{i-1}-1",pct,(m+tv)/prior-1)
            summary.write_formula(f"F{i}",f"=C{i}/D{i}",pct,tv/(m+tv))
            prior=m+tv
        plot=book.add_chart({"type":"column","subtype":"stacked"})
        for col,color in zip("BC",["#ea4258","#21aa9a"]):
            plot.add_series({"name":f"=Review!${col}$3","categories":"=Review!$A$4:$A$6","values":f"=Review!${col}$4:${col}$6","fill":{"color":color}})
        plot.set_size({"width":740,"height":320})
        plot.set_title({"name":"Recorded titles by format"})
        summary.insert_chart("A8",plot)
        summary.merge_range("A25:F25","Review TV discovery first. Validate audience demand before changing acquisition spend.")
        summary.merge_range("A27:F27","Source: Shivam Bansal, Netflix Movies and TV Shows. Full-year series ends in 2020.")


def brief():
    slides = [
        ("01   /   PORTFOLIO DECISION","Prioritise a TV discovery pilot","135 more titles","Jan–Sep 25 additions rose from 1,363 in 2020 to 1,498 in 2021.",
         "TV shows contributed 86 of the 135 extra titles. Movies contributed 49.",
         "Ask the product team to review search quality before changing the content budget."),
        ("02   /   PERIOD CONTROL","The cutoff changes the conclusion","9.9% growth","Using all of 2020 would imply a 20.3% decline against a partial 2021.",
         "Use 25 September as the cutoff for both years. Exclude ten undated records.",
         "The snapshot omits removals. It cannot establish net catalogue growth."),
        ("03   /   REGIONAL REVIEW","Count co-productions explicitly","871 collaborations","The US appears on 3,690 titles. Of these, 871 list at least one other country.",
         "Equal allocation gives the US 3,187.86 title equivalents. Use this for mix analysis.",
         "831 titles lack country metadata. Review these before setting regional targets."),
        ("04   /   DISCOVERY TEST","Synopsis matching beats random retrieval","43.4% genre overlap","Random retrieval scored 24.0%. The model suggested 8,555 distinct titles.",
         "Overlap measures shared tags. Viewer satisfaction still requires direct evidence.",
         "Review 100 seeds by format and language. Flag mismatches before a live test."),
        ("05   /   PILOT PLAN","Measure what viewers actually do","One decision gate","Product should randomise eligible accounts between current and proposed results.",
         "Track starts per exposed account and early exits. Estimate sample size from baseline.",
         "Expand only if starts improve and the agreed early-exit guardrail holds.")]
    deck=Presentation()
    deck.slide_width=Pt(960)
    deck.slide_height=Pt(540)
    pdf=Canvas("docs/Decision-brief.pdf",pagesize=(960,540))
    for label,title,metric,*lines in slides:
        slide=deck.slides.add_slide(deck.slide_layouts[6])
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb=RGBColor.from_string("141923")
        pdf.setFillColor("#141923")
        pdf.rect(0,0,960,540,fill=1,stroke=0)
        def line(text,y,size,color="FFFFFF",bold=False):
            box=slide.shapes.add_textbox(Pt(46),Pt(y),Pt(875),Pt(size+18))
            p=box.text_frame.paragraphs[0]
            p.text=text
            p.font.name="Arial"
            p.font.size=Pt(size)
            p.font.bold=bold
            p.font.color.rgb=RGBColor.from_string(color)
            pdf.setFillColor("#"+color)
            pdf.setFont("Helvetica-Bold" if bold else "Helvetica",size)
            assert pdf.stringWidth(text,"Helvetica-Bold" if bold else "Helvetica",size)<865
            pdf.drawString(53,530-y-size,text)
        line(label,35,14,"FF727E",True)
        line(title,94,33,bold=True)
        line(metric,164,45,"65D9C5",True)
        for i,s in enumerate(lines):
            line(s,268+i*51,18)
        line("INDEPENDENT CASE STUDY     /     Netflix Movies and TV Shows     /     Shivam Bansal     /     September 2021 snapshot",478,12,"BFCADB")
        pdf.showPage()
    pdf.save()
    deck.save("docs/Strategy.pptx")


if __name__=="__main__":
    chart()
    excel()
    brief()
