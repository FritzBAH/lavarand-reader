"""Measure the same fixed forecast under increasingly generous framing."""
from forecast import lock,visible
from verify import read
import json
from pathlib import Path

def measure():
    current=read('freeze')
    mask=lock(read('prior'),current,.5)(5)
    target=visible(read('target60'))
    return dict(pixels=int(mask.size),errors=int((mask!=target).sum()))

def agreement(stats,scale):
    return 100*(1-stats['errors']/(stats['pixels']*scale**2))

if __name__=='__main__':
    stats=measure()
    print(stats)
    for scale in (1,2,4,8,16):
        print(f'{scale}x: {agreement(stats,scale):.2f}%')
    Path('docs/benchmark.json').write_text(json.dumps(stats))
