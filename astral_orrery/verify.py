"""Check the live asset contract, sound, encoded frame zero and transition timing."""
import json
from pathlib import Path
import subprocess
import sys
import wave
from PIL import Image, ImageChops, ImageStat

root = Path(__file__).resolve().parents[1]
build = root / 'build'
spec = json.loads((build / 'effects.json').read_text())
fx = spec['effects']['astral_orrery']
assert fx['duration'] == 3
assert fx['timing'] == dict(lock=1.45, release=1.60, contact=1.73, fade=2.15, end=3)
assert {l['orrery'] for l in fx['layers']} == {'chart', 'instrument', 'mage'}
assert [l['orrery'] for l in fx['layers'] if l.get('role') == 'caster'] == ['mage']
for name in [fx['stage'], *fx['assets']]:
    assert name in spec['textures']
    with Image.open(build / 'textures' / (name+'.png')) as image:
        image.verify()
with wave.open(str(root / fx['sound'])) as cue:
    assert (cue.getnchannels(),cue.getframerate(),cue.getnframes()) == (2,48000,144000)
print('Verified textures, timing, caster and stereo cue.')
if '--media' not in sys.argv:
    sys.exit(0)

frames = build / 'astral-orrery-hd-frames'
media = root / 'media'
# This camera looks onto a dark court. A bright pixel along the top edge would
# indicate that a brass section or a blue glint escaped the composition.
for index in range(180):
    with Image.open(frames / f'{index:03d}.png') as image:
        edge = image.crop((0,0,image.width,4)).convert('RGB')
        assert max(high for low,high in edge.getextrema()) < 125, ('top edge',index)
def thumb(image):
    return image.convert('RGB').resize((160,90), Image.Resampling.LANCZOS)
def close(actual, index):
    with Image.open(frames / f'{index:03d}.png') as image:
        diff = ImageChops.difference(actual,thumb(image))
        assert max(ImageStat.Stat(diff).mean) < 6, (index, ImageStat.Stat(diff).mean)
for suffix,count in [('',180),('-x',219)]:
    path = media / ('astral-orrery'+suffix+'.mp4')
    streams = json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',path]))['streams']
    v,a = streams
    assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames'])) == (1920,1080,'60/1',count)
    assert a['codec_name']=='aac' and all(abs(float(s['duration'])-count/60)<.002 for s in streams)
    raw = subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',path,'-vf','scale=160:90','-pix_fmt','rgb24','-f','rawvideo','-'])
    step = 160*90*3
    assert len(raw)==step*count
    offset = count-180
    for n,index in ([(0,114),(38,114)] if offset else [])+[(offset+j,j) for j in (0,87,98,114,146,179)]:
        close(Image.frombytes('RGB',(160,90),raw[step*n:step*(n+1)]),index)
    print(path.name,count,'frames verified')
gif = media / 'astral-orrery-x.gif'
assert gif.stat().st_size < 15000000
with Image.open(gif) as im:
    assert im.size==(800,450) and im.info['loop']==0
    total=0
    for i in range(im.n_frames):
        im.seek(i)
        if total in (0,600,650,2550):
            close(thumb(im),0 if total==650 else 114)
        total+=im.info['duration']
    assert total==3650
print('Verified the looping GIF, including its opening cover.')
