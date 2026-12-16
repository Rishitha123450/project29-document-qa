from flask import Flask,request,render_template
from time import perf_counter
from inference import load

def create(predict):
    app=Flask(__name__)
    app.config['MAX_CONTENT_LENGTH']=256000
    @app.errorhandler(413)
    def large(_):
        return 'Please send a shorter document.',413
    @app.after_request
    def private(response):
        response.headers['Cache-Control']='no-store'
        return response
    @app.route('/',methods=['GET','POST'])
    def home():
        text=request.form.get('document','')
        q=request.form.get('question','').strip()
        error=result=None
        if request.method=='POST':
            if not text.strip() or not q:
                error='Enter both a document and a question.'
            elif len(text)>12000 or len(q)>500:
                error='Use at most 12,000 document characters and 500 question characters.'
            else:
                try:
                    start=perf_counter()
                    result=predict(text,q)
                    result['ms']=(perf_counter()-start)*1000
                except ValueError as exc:
                    error=str(exc)
        data=dict(document=text,question=q,error=error,result=result)
        return (data if request.args.get('format')=='json' else render_template('index.html',**data)),400 if error else 200
    return app

if __name__=='__main__':
    create(load()).run(host='127.0.0.1',port=5050,debug=False)