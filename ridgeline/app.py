import os, uuid
from flask import Flask, request, jsonify, send_from_directory
import requests
from dotenv import load_dotenv
load_dotenv()
app=Flask(__name__,static_folder=None)
app.config['MAX_CONTENT_LENGTH']=205*1024*1024
BASE='https://api.twelvelabs.io/v1.3'
jobs={}
def api(method,path,**kw):
    key=os.getenv('TWELVELABS_API_KEY')
    if not key: raise ValueError('Configure TWELVELABS_API_KEY in .env first.')
    r=requests.request(method,BASE+path,headers={'x-api-key':key},timeout=(15,300),**kw)
    if not r.ok: raise ValueError(f'TwelveLabs HTTP {r.status_code}: {r.text[:400]}')
    return r.json()
@app.errorhandler(ValueError)
@app.errorhandler(requests.RequestException)
def error(e): return jsonify(error=str(e)),400
@app.errorhandler(413)
def too_large(e): return jsonify(error='File exceeds upload limit.'),413
@app.get('/')
def home(): return send_from_directory('.', 'index.html')
@app.get('/api/config')
def config(): return jsonify(live=bool(os.getenv('TWELVELABS_API_KEY')))
@app.post('/api/upload')
def upload():
    f=request.files.get('video')
    if not f or not f.filename.lower().endswith(('.mp4','.mov')): raise ValueError('Choose an MP4 or MOV file.')
    f.stream.seek(0,2); size=f.stream.tell(); f.stream.seek(0)
    if size>200_000_000: raise ValueError('Direct upload limit is 200 MB. Split footage into smaller clips.')
    asset=api('POST','/assets',data={'method':'direct'},files={'file':(f.filename,f.stream,f.mimetype)})['_id']
    index=api('POST','/indexes',json={'index_name':'ridgeline-'+uuid.uuid4().hex[:16],'models':[{'model_name':'marengo3.0','model_options':['visual']}]})['_id']
    job=uuid.uuid4().hex; jobs[job]={'asset':asset,'index':index,'indexed':None,'status':'processing'}
    return jsonify(job=job)
@app.get('/api/status/<job>')
def status(job):
    j=jobs.get(job)
    if not j: raise ValueError('Unknown job; restart upload.')
    if not j['indexed']:
        s=api('GET','/assets/'+j['asset'])['status']
        if s=='ready':
            j['indexed']=api('POST','/indexes/'+j['index']+'/indexed-assets',json={'asset_id':j['asset']})['_id']; s='indexing'
    else: s=api('GET','/indexes/'+j['index']+'/indexed-assets/'+j['indexed'])['status']
    j['status']=s
    return jsonify(status=s)
@app.post('/api/search/<job>')
def search(job):
    j=jobs.get(job)
    if not j or j['status']!='ready': raise ValueError('Footage is not ready.')
    queries=request.get_json()['queries']; results=[]; errors=[]
    for q in queries[:10]:
        try:
            data=api('POST','/search',files={k:(None,str(v)) for k,v in {'index_id':j['index'],'query_text':q['query'][:1200],'search_options':'visual','group_by':'clip','page_limit':10}.items()})
            for hit in data.get('data',[]):
                results.append(dict(category=q['category'],query=q['query'],start=hit['start'],end=hit['end'],rank=hit.get('rank'),status='Unreviewed',notes=''))
        except (ValueError,requests.RequestException) as e: errors.append(q['category']+': '+str(e))
    return jsonify(results=sorted(results,key=lambda x:(x['rank'] or 999,x['start'])),errors=errors)
if __name__=='__main__': app.run(host='127.0.0.1',port=8000,debug=False)
