"""Assemble masked screenshots into contact sheets for visual comparison."""
import subprocess as sp
from pathlib import Path
import sys

out = Path(sys.argv[1])
font = str(Path(__file__).resolve().parents[2]/'payload/fonts/Platinum/FiraSans/FiraSans-Bold.ttf')
screens = [('standard','1280 × 800  ·  1×'),('narrow','800 × 600  ·  1×'),
           ('double','1920 × 1200  ·  2×')]
for name, scenes in [('scenes', ['overlap','menu','dialog','strip']),
                     ('details', ['active','shaded','long-name','hidden'])]:
    cmd = ['magick','montage','-font',font,'-pointsize','16',
           '-fill','#202036','-background','#eeeeef']
    for scene in scenes:
        for directory,size in screens:
            cmd.extend(['-label',f'{scene.title()}    /    {size}',str(out/directory/(scene+'.png'))])
    sp.run(cmd+['-depth','8','-tile','3x','-geometry','512x320+10+10', str(out/(name+'.png'))],check=True)
