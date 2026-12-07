"""Check the playable effect and optionally decode both delivery files."""
import json
from pathlib import Path
import subprocess
import sys
import wave
from PIL import Image, ImageChops, ImageStat

root = Path(__file__).resolve().parents[1]
build = root / 'build'
media = root / 'media'
fx = json.loads((build / 'effects.json').read_text())['effects']['meteorfall']
timing = fx['timing']
assert fx['duration'] == timing['end'] == 3
assert timing['contact'] * 60 == 99 and round(timing['release'] * 60) == 104
assert fx['shake'][0]['at'] == timing['contact']
assert [s['meteorfall'] for s in fx['layers'] if s.get('role') == 'caster'] == ['mage']
for name, size in zip([fx['stage'], *fx['assets']], [(1672,941),(1254,1254),(1672,941)]):
    path = build / 'textures' / (name + '.png')
    with Image.open(path) as im:
        assert im.size == size, (name, im.size)
        if name.endswith('atlas'):
            assert im.mode == 'RGBA' and im.getchannel('A').getextrema() == (0,255)
        im.load()
with wave.open(str(root / fx['sound'])) as sound:
    assert (sound.getnchannels(), sound.getframerate(), sound.getnframes()) == (2,48000,144000)
qa = root / 'meteorfall/qa/canvas'
assert (qa / 'floor-0.00.png').read_bytes() == (qa / 'floor-3.00.png').read_bytes()
print('Verified the atlas layout, stereo cue, five-frame hold and clean ending.')
if '--media' not in sys.argv:
    sys.exit(0)

frames = build / 'meteorfall-hd-frames'
assert (media / 'meteorfall-peak.png').read_bytes() == (frames / '108.png').read_bytes()
for suffix, offset in [('',0),('-x',39)]:
    video = str(media / ('meteorfall'+suffix+'.mp4'))
    info = json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',video]))
    v,a = info['streams']
    assert (v['codec_name'],v['width'],v['height'],v['avg_frame_rate']) == ('h264',1920,1080,'60/1')
    assert int(v['nb_frames']) == 180+offset and a['codec_name']=='aac' and a['channels']==2
    assert all(abs(float(s['duration'])-(180+offset)/60)<.002 for s in (v,a))
    raw = subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',video,'-vf','scale=160:90','-pix_fmt','rgb24','-f','rawvideo','-'])
    stride = 160*90*3
    assert len(raw) == stride*(180+offset)
    checks = [(i+offset,i) for i in (0,33,75,98,99,104,108,135,166,179)]
    if offset:
        checks += [(0,108),(38,108)]
    for n,source in checks:
        actual = Image.frombytes('RGB',(160,90),raw[n*stride:(n+1)*stride])
        with Image.open(frames / f'{source:03d}.png') as image:
            expected = image.convert('RGB').resize((160,90),Image.Resampling.LANCZOS)
        error = ImageStat.Stat(ImageChops.difference(actual,expected)).mean
        assert max(error)<5,(n,error)
    audio = subprocess.check_output(['ffmpeg','-v','error','-i',video,'-ac','1','-ar','48000','-f','s16le','-'])
    samples = memoryview(audio).cast('h')
    peak = max(range(len(samples)),key=lambda i:abs(samples[i]))/48000
    assert timing['contact']-.005 < peak-offset/60 < timing['contact']+.12, peak
    print(Path(video).name, v['nb_frames'], 'frames, audio peak at',round(peak,3),'s')
