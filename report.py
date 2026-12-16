from pathlib import Path
import json
from html import escape
import pymupdf as f

navy=(.06,.18,.25)
green=(0,.40,.35)
grey=(.29,.39,.44)
pale=(.92,.96,.95)

def build(data=None):
    doc=f.open()
    def label(x,y,s,size=10,font='helv',colour=grey):
        p.insert_text((x,y),s,fontsize=size,fontname=font,color=colour)
    def page(section,title):
        nonlocal p
        p=doc.new_page(width=595,height=842)
        n=len(doc)
        p.draw_rect((0,0,595,8),fill=green,color=None)
        label(43,43,'CMP020L016    /    DEEP LEARNING APPLICATIONS',9,'hebo',green)
        label(442,43,'A00106608   /   M03',9,'hebo')
        label(43,87,title,27,'tibo',navy)
        label(44,111,section,11,'hebo',green)
        p.draw_line((43,783),(552,783),color=grey,width=.6)
        label(43,804,'PROJECT 29    /    APPLICATION AND TESTING' + ('' if data else '     /     DRAFT  -  MODEL RUN PENDING'),8,'hebo')
        label(515,804,f'0{n} / 05',9,'hebo',green)
    def body(y,end,s,size=11.5):
        spare,scale=p.insert_htmlbox((43,y,552,end),s,css=f"""*{{font-family:sans-serif;color:#153344;font-size:{size}pt;line-height:1.35}}
        p{{margin:0 0 8pt}} b{{color:#006758}}""",scale_low=.79)
        assert spare>=0,(len(doc),y,s)
    def sub(y,s):
        label(43,y,s,15,'hebo',navy)
    def code(y,lines):
        p.draw_rect((43,y,552,y+len(lines)*15+21),fill=navy,color=None)
        for i,s in enumerate(lines):
            assert len(s)<85
            label(54,y+18+15*i,s,9.6,'cour',(1,1,1))
    def table(y,widths,rows,h=30):
        for i,row in enumerate(rows):
            top=y+i*h
            p.draw_rect((43,top,552,top+h),color=None,fill=navy if i==0 else pale if i%2 else (.97,.98,.98))
            x=43
            for w,s in zip(widths,row):
                spare,_=p.insert_htmlbox((x+5,top+4,x+w-3,top+h-1),escape(str(s)),css='*{font:10pt sans-serif;color:'+('#ffffff' if i==0 else '#133043')+'}',scale_low=.60)
                assert spare>=0,(s,w)
                x+=w
    def shot(name,y,end):
        path=(Path('evidence') if data else Path('.'))/(name+'.png')
        p.insert_image((43,y,552,end),filename=str(path))
    p=None
    page('01   /   Model selection and export','Question answering over a document')
    body(132,214,'A reader pastes a passage and asks a question. The application selects a short quotation or says it could not find an answer. Highlighting the words in context lets the reader check whether they support the answer.')
    sub(227,'Why configuration B?')
    body(239,323,'The supplied Milestone 02 run used 10,000 training questions from SQuAD 2.0. On 3,000 tuning questions, B reached 47.88 F1 at epoch two, ahead of A (44.59) and C (46.01). The table shows the separate 13,149-question validation-report split. Articles were kept apart across splits.')
    table(327,[186,66,66,98,93],[['Previous run','EM','F1','HasAns F1','NoAns F1'],['Always abstain','37.24','37.24','0.00','100.00'],['Keyword sentence','35.61','37.39','2.89','95.53'],['DistilBERT B','43.84','48.60','40.81','61.71']])
    body(459,535,'B gained 11.21 F1 points over the keyword method. It still missed many available answers. Its lower score on answerable questions explains why the interface asks readers to check the passage.')
    sub(552,'What leaves Colab')
    code(567,["model.save_pretrained(root)","tokenizer.save_pretrained(root)","(root/'policy.json').write_text(json.dumps(policy, indent=2))","(root/'reference.json').write_text(json.dumps(reference, indent=2))"])
    body(660,778,'The export includes safetensors weights, model configuration, the fast tokenizer and its vocabulary, the decoding settings and six CPU reference predictions. Start and end token positions supply the labels. Position zero means no answer, so the app needs no external class list. The fresh run uses the full threshold from tuning. The old printed value of −0.12 was rounded.',11)
    page('02   /   Request flow and decision rule','From a question to a quotation')
    for i,(name,detail) in enumerate([('Browser','Text + question'),('Flask route','Validate input'),('Inference','Build windows'),('DistilBERT','Score tokens')]):
        x=43+131*i
        p.draw_rect((x,140,x+115,204),color=None,fill=pale)
        label(x+8,165,name,12,'hebo',green)
        label(x+8,186,detail,10)
        if i<3:
            p.draw_line((x+116,172),(x+129,172),color=green)
            p.draw_polyline([(x+124,168),(x+129,172),(x+124,176)],color=green)
    body(221,285,'The response travels back through Flask. The browser displays the selected text, its position in the passage and a decision score. A refusal leaves the passage unmarked.')
    sub(300,'Where each operation runs')
    table(317,[154,355],[['Component','Responsibility'],['templates/index.html','Collects the passage and question. Escapes user text and highlights the selected character range.'],['app.py  /  POST /','Rejects missing or oversized inputs before prediction. Returns HTML or JSON and disables response caching.'],['inference.py','Loads local weights once on the CPU in evaluation mode. Maps context tokens back to character offsets.'],['bundle/','Keeps the tokenizer, weights and tuned threshold together so inference can run offline.']],44)
    sub(569,'When should the model abstain?')
    body(582,776,'<p>Each window holds up to 384 tokens, with 128 tokens of overlap. The decoder considers the 20 strongest starts and ends in the passage. It discards reversed spans and answers longer than 30 tokens.</p><p>Across windows, the margin <b>m</b> is the lowest start-plus-end score at [CLS] minus the highest valid span score. The model abstains when m exceeds the tuned threshold t. A tie keeps the span.</p><p>Decision confidence is <b>1 / (1 + exp(−|m − t|))</b>. It equals 0.5 at the boundary and rises on either side. A confident decision can still be wrong. If no span is valid, the app reports that confidence is unavailable.</p>',11)
    page('03   /   Browser interface','What the reader sees')
    shot('input',132,388)
    body(396,451,'<b>Figure 1.</b> A fictional ferry notice tests whether the system can identify the departure point. The expected quotation is “Pier Seven”.',10.5)
    if data:
        shot('result',457,603)
        body(612,680,'<b>Figure 2.</b> Response to the same question after loading the exported model. The decision '+('agrees with' if data['rows'][0]['correct'] else 'differs from')+' the expected answer. The score measures the strength of the choice between extracting and abstaining.')
    else:
        shot('invalid',450,695)
        body(705,778,'<b>Figure 2.</b> Flask returned HTTP 400 for an empty document. These captures show the rendered form and validation response. The trained-model screenshot is pending.',10.5)
    if data:body(686,776,'<b>Invalid input.</b> Submitting the question without a document returned HTTP 400 and displayed “Enter both a document and a question.” The form remained available for correction.')
    page('04   /   Notebook parity, unseen examples and latency','Testing the exported model')
    body(130,213,'The six fictional passages in cases.json were written separately from SQuAD. The first three double as parity checks. Each comparison uses the same text and question in the in-memory Colab model and the reloaded Flask route, both on CPU in float32.')
    rows=data['rows'] if data else []
    fmt=lambda x:format(x,'.3f')
    table(221,[145,98,87,78,101],[['Case','Expected','Notebook','Flask','Parity'],*[[name,gold,fmt(rows[i]['reference']) if data else 'Pending',fmt(rows[i]['confidence']) if data else 'Pending','Pass' if data and rows[i]['match'] else 'Pending'] for i,(name,gold) in enumerate([('1   Ferry departure','Pier Seven'),('2   Friday closing','18:45'),('3   Survey signer','Lina')])]])
    body(350,401,'A pass requires identical answer text and matching decision confidence to three decimal places. Agreement alone cannot establish correctness.',10.5)
    sub(422,'Does each prediction match the passage?')
    cases=json.loads(Path('cases.json').read_text())
    table(436,[151,100,179,79],[['Question topic','Expected','Flask prediction','Exact'],*[[str(i+1)+'   '+name,cases[i][2] or 'Abstain',(rows[i]['answer'] or 'Abstain') if data else 'Pending',('Yes' if rows[i]['correct'] else 'No') if data else 'Pending'] for i,name in enumerate(['Ferry pier','Closing time','Log signature','Workshop price','Prize winner','Tram capacity'])]],32)
    if data:
        count=sum(r['correct'] for r in rows)
        body(673,779,f'<b>{count}/6 exact decisions.</b> Price and capacity are absent. A guessed span on either is an error. The first timed ferry prediction took <b>{data["times"][0]:.2f} ms</b> after one warm-up. Median over ten calls was {data["median"]:.2f} ms on {escape(data["cpu"])}. Timing includes tokenisation, inference and decoding, excluding model loading and browser rendering.',10.5)
    else:
        body(674,779,'<b>CPU measurement pending.</b> The timer surrounds tokenisation, inference and decoding after one warm-up. It records one ferry prediction and the median of ten. The earlier GPU training time cannot establish laptop latency. The model weights were absent from the supplied notebooks.',10.5)
    page('05   /   Reproduction and limitations','Running the application locally')
    sub(150,'1    Train and download')
    body(165,273,'Open Train_and_export.ipynb in a fresh Colab GPU runtime and run all cells. It fine-tunes distilbert-base-uncased at a learning rate of 0.00005 for two epochs with batch size 32 and seed 42. It keeps the epoch with the highest tuning F1. Place bundle.zip beside app.py in a clean checkout.')
    sub(282,'2    Run in Windows PowerShell')
    lines=Path('README.md').read_text(encoding='utf8').split('```powershell\n')[1].split('\n```')[0].splitlines()
    code(300,lines)
    body(440,539,'Open <b>http://127.0.0.1:5050</b> and try a passage from cases.json. Stop the server with Ctrl+C. The verification script records the scores, timings, package versions and browser captures in evidence/. It stops report generation if the two implementations disagree.')
    sub(551,'3    Interpret the evidence')
    s=('The fresh export selected epoch '+str(data['policy']['epoch'])+' and scored '+fmt(data['policy']['metrics']['F1'])+' F1 on validation-report. ' if data else 'Six local tests passed with controlled inputs. They cover the form, blank fields, size limits, HTML escaping, span selection and window merging. They do not establish model accuracy. ')
    body(566,679,s+'The six examples check specific behaviours. A wider study would need more documents, more question types and a separate assessment of confidence calibration. The official SQuAD development split remains reserved.',11)
    sub(694,'Sources')
    body(705,777,'Project 29 proposal and supplied Milestone 02 notebook, sections 2–8. Rajpurkar et al. (2018), <i>Know What You Don’t Know</i>, arXiv 1806.03822. Sanh et al. (2019), <i>DistilBERT, a distilled version of BERT</i>, arXiv 1910.01108.',10)
    assert len(doc)==5
    doc.save('Milestone03.pdf' if data else 'Milestone03_Draft.pdf',garbage=4,deflate=True)
    doc.close()

if __name__=='__main__':
    build()
