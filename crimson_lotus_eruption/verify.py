"""Verify the built lotus, optional exports and exact frame cues."""
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys
import wave

ROOT = Path(__file__).resolve().parents[1]
ID = 'crimson_lotus_eruption'
SLUG = ID.replace('_','-')


def main():
    spec = json.loads((ROOT/'build/effects.json').read_text())
    fx = spec['effects'][ID]
    assert fx['duration'] == 3
    assert [s['at'] for s in fx['shake']] == [1.5,1.65,1.8]
    counts = Counter()
    for layer in fx['layers']:
        texture = layer.get('image') or layer.get('particles')
        if texture:
            assert texture in spec['textures']
            assert (ROOT/'build/textures'/(texture+'.png')).is_file()
        if 'particles' in layer:
            e=layer['emitter']
            assert e['emit']>0
            assert layer['delay']+e['emit']+e['life']+e['life_var']+1/45 < 3
            continue
        keys=layer['keys']
        frames=[round(key['t']*60) for key in keys]
        assert frames==sorted(set(frames)), (texture,frames)
        if layer.get('role')!='caster':
            assert keys[-1]['a']==0 and frames[-1]<=180, (texture,frames[-1])
        if texture=='lotus_mark':
            assert frames[-1]==180
        group=layer.get('group')
        if group=='bud':
            by_frame=dict(zip(frames,keys))
            assert by_frame[71]['sy']>by_frame[87]['sy']==by_frame[90]['sy']
        if group in ('inner','middle','outer'):
            counts[group]+=1
            start={'inner':90,'middle':99,'outer':108}[group]
            by_frame=dict(zip(frames,keys))
            assert by_frame[start]['a']==0
            assert next(key for f,key in by_frame.items() if f>start)['a']>0
            assert layer['pivot']==[.5,.06] and layer['breakup']=='petal'
            assert by_frame[132]['wash']==0 and keys[-1]['wash']==1
            if group=='outer':
                assert max(keys,key=lambda key:key['sy'])==by_frame[117]
    assert counts==dict(inner=4,middle=5,outer=6)
    with wave.open(str(ROOT/fx['sound'])) as cue:
        assert cue.getframerate()==48000 and cue.getnframes()==144000
    print('Verified 15 hinged petals, the compression hold, three releases, peak, burnout and sound duration.')
    if '--media' in sys.argv:
        for suffix,seconds in [('',3),('-slow',6)]:
            path=ROOT/'media'/(SLUG+suffix+'.mp4')
            result=subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)])
            streams={s['codec_type']:s for s in json.loads(result)['streams']}
            video,audio=streams['video'],streams['audio']
            assert (video['width'],video['height'],video['avg_frame_rate'])==(1920,1080,'60/1')
            assert int(video['nb_frames'])==seconds*60
            assert float(video['duration'])==seconds and abs(float(audio['duration'])-seconds)<.03
            assert audio['codec_name']=='aac' and audio['sample_rate']=='48000'
            subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(path),'-f','null','-'],check=True)
            print('Decoded',path.name,video['nb_frames'],'frames')


if __name__=='__main__':
    main()
