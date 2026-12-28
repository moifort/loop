"""Close-ups of a skin, from an enlarged crop. usage: skin3.py <name> <out.png> <picture.png>"""
import sys,base64,json,time,subprocess
k,out,src=sys.argv[1:4]
FIXE="""This is a blurry enlarged crop of a home robot concept rendering: the middle of its S-shaped tube, with two ball joints. Redraw it as a crisp photorealistic close-up product photo: same camera, same framing, same shapes and positions, matte porcelain-white shell, thin flush inlaid matte orange #ff5a1f line along the inner edge of the curve, very light grey-white seamless studio background, large soft lights, fine detail. No text, no logo. """
V={
'hexa':"The panels inset in the side of the tube are thin powder-coated white sheet steel, perforated with a perfectly regular honeycomb of small hexagonal holes with thin even walls, like a perforated furniture panel, with rounded panel ends and a narrow plain border. Every hole is a true crisp hexagon with visible sheet thickness. Behind the holes, in soft shadow, a flat ribbon of matte orange cables, not glowing. The ball joints are matte porcelain white.",
'rond':"The panels inset in the side of the tube are thin powder-coated white sheet steel, perforated with a perfectly regular staggered grid of small round holes, exactly like the perforated metal panels of classic Swiss modular steel furniture, with rounded panel ends and a narrow plain border. Every hole is crisp with visible sheet thickness. Behind the holes, in soft shadow, a flat ribbon of matte orange cables, not glowing. The ball joints are polished chrome steel balls.",
}
cle=[l.split('=',1)[1].strip().strip('"\'') for l in open('/Users/thibaut/Code/.openai.env') if 'OPENAI_API_KEY=' in l][0]
t=time.time();r=subprocess.run(['curl','-s','--max-time','500','-K','-','https://api.openai.com/v1/images/edits','-F','model=gpt-image-2.6-flare','-F','size=1536x1024','-F','quality=high','-F',f'image[]=@{src}','--form-string','prompt='+FIXE+V[k]],input=f'header = "Authorization: Bearer {cle}"\n'.encode(),capture_output=True)
j=json.loads(r.stdout or b'{}')
if 'data' not in j:print(k,r.returncode,json.dumps(j)[:600]);sys.exit(1)
open(out,'wb').write(base64.b64decode(j['data'][0]['b64_json']));print(k,'ok',round(time.time()-t),'s')
