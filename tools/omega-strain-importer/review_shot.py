"""Pair a user-provided gameplay reference with a replay and its fit result."""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('reference', type=Path); parser.add_argument('render', type=Path)
parser.add_argument('output', type=Path)
parser.add_argument('--fit', type=Path); parser.add_argument('--gap', action='append', default=[])
a = parser.parse_args()
messages = []
if a.fit:
    fit = json.loads(a.fit.read_text()); before, after = (fit[k]['holdout'] for k in ('before','after'))
    result = 'accepted' if fit['accepted'] else 'REJECTED (keep seed camera)'
    messages.append(f"Camera: {result}; held-out median {before['median']:.2f} -> {after['median']:.2f} px ({after['count']} points)")
else: messages.append('Camera: no measured fit supplied')
messages.extend('Rendering gap: '+gap for gap in a.gap)
images = [ImageOps.contain(Image.open(f).convert('RGB'), (640,480)) for f in (a.reference,a.render)]
height = max(im.height for im in images)
canvas = Image.new('RGB', (1296,height+44+20*len(messages)), (26,29,34))
draw = ImageDraw.Draw(canvas)
for x, image, label in zip((4,652),images,('Reference','Replay')):
    draw.text((x,6),label,fill='white'); canvas.paste(image,(x+(640-image.width)//2,25))
for i,line in enumerate(messages): draw.text((6,height+32+i*20),line,fill='white')
canvas.save(a.output)
