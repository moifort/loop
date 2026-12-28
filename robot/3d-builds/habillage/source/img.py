"""One call to the picture model. usage: from img import edite; edite(prompt, out, pictures...)"""
import base64,json,subprocess,time
cle=[l.split('=',1)[1].strip().strip('"\'') for l in open('/Users/thibaut/Code/.openai.env') if 'OPENAI_API_KEY=' in l][0]
def edite(prompt,out,*src):
    t=time.time();im=[x for s in src for x in('-F',f'image[]=@{s}')]
    for essai in range(3):
        r=subprocess.run(['curl','-s','--max-time','300','-K','-','https://api.openai.com/v1/images/edits','-F','model=gpt-image-2.6-flare','-F','size=1536x1024','-F','quality=high',*im,'--form-string','prompt='+prompt],input=f'header = "Authorization: Bearer {cle}"\n'.encode(),capture_output=True)
        try:j=json.loads(r.stdout or b'{}')
        except ValueError:j={}
        if 'data' in j:open(out,'wb').write(base64.b64decode(j['data'][0]['b64_json']));print(out,'ok',round(time.time()-t),'s',flush=True);return True
        time.sleep(4*(essai+1))
    print(out,'FAILED',r.returncode,json.dumps(j)[:300],flush=True);return False
