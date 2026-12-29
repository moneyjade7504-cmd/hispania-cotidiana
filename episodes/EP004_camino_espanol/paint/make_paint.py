"""EP004 painted backgrounds (engine.paint recipes)."""
import json, sys
from pathlib import Path
sys.path.insert(0, r'D:/claude/unfolded-history-studio-v2')
from engine.paint import paint
HERE = Path(__file__).resolve().parent
SKY = lambda top='#8FB0C8', bot='#E4E2D2', **k: dict(type='sky', top=top, bottom=bot, clouds=k.pop('clouds', 4), cloud_y=k.pop('cloud_y', [.05, .3]), **k)
R = {
 'alpes': [SKY('#7FA2C0', '#DCE4E8'), dict(type='mountains', y=.42, amp=.3, color='#8C99A6', haze=.45, snow=True, seed=3, blur=1.5),
           dict(type='mountains', y=.62, amp=.3, color='#6F7C86', haze=.15, snow=True, seed=7),
           dict(type='ground', y=.74, color='#E9EEF0', color2='#C8D2D8', slope=-.04, seed=3),
           dict(type='path', pts=[[-.05, .97], [.3, .93], [.65, .88], [1.05, .84]], width=.06, color='#B8AFA0'),
           dict(type='rocks', pts=[[.08, .8, .03], [.9, .78, .025], [.5, .99, .04], [.75, .97, .03]])],
 'alpes_paso': [SKY('#6E8BA6', '#D6DDE2', overcast=2, cloud='#B9C2C8'), dict(type='mountains', y=.45, amp=.32, color='#8C99A6', haze=.5, snow=True, seed=11, blur=2),
                dict(type='mountains', y=.98, amp=.62, color='#7A8790', haze=.05, snow=True, seed=5),
                dict(type='path', pts=[[-.05, 1.0], [.25, .88], [.5, .74], [.75, .6], [1.05, .45]], width=.05, color='#C9C2B4'),
                dict(type='rocks', pts=[[.12, .9, .03], [.62, .78, .025], [.88, .6, .02], [.35, .98, .04]])],
 'saboya': [SKY(), dict(type='mountains', y=.44, amp=.26, color='#8B9AA8', haze=.45, snow=True, seed=4, blur=1.5),
            dict(type='hills', y=.5, amp=.08, color='#5F7D52', haze=.2, trees=50, seed=2),
            dict(type='sea', y=.52, top='#7FA8BC', bottom='#5E8CA4', waves=5, sparkle=True),
            dict(type='hills', y=.78, amp=.06, color='#7A9A5A', trees=14, seed=8), dict(type='ground', y=.86, color='#8FA65E', seed=4),
            dict(type='path', pts=[[-.05, .95], [.5, .92], [1.05, .94]], width=.07, color='#C4AA78')],
 'condado': [SKY(), dict(type='hills', y=.5, amp=.12, color='#7E9078', haze=.4, trees=30, seed=12, blur=1.2),
             dict(type='hills', y=.66, amp=.1, color='#5E7A4E', haze=.1, trees=60, seed=3),
             dict(type='houses', pts=[[.62, .68, .04, .05], [.67, .69, .035, .045], [.72, .675, .045, .055], [.78, .69, .035, .04]], church=[.705, .66, .14], haze=.2),
             dict(type='ground', y=.74, color='#8FA65E', seed=5), dict(type='path', pts=[[-.05, .96], [.45, .91], [1.05, .93]], width=.07, color='#C4AA78'),
             dict(type='bushes', y0=.76, y1=.84, n=8, color='#4E6B3E')],
 'lorena': [SKY('#9AB4C4', '#E8E4D4', clouds=6), dict(type='hills', y=.6, amp=.04, color='#5E7A4E', haze=.35, trees=90, seed=9, blur=1),
            dict(type='ground', y=.64, color='#C8B26A', color2='#B49A52', seed=2), dict(type='furrows', y0=.66, vx=.55, n=22, color='#B49A52'),
            dict(type='path', pts=[[-.05, .96], [.5, .9], [1.05, .95]], width=.08, color='#C9B080')],
 'milan': [SKY('#9DB8CC', '#EDE6D2'), dict(type='mountains', y=.4, amp=.16, color='#A3AEB8', haze=.6, snow=True, seed=13, blur=2),
           dict(type='ground', y=.62, color='#9DAE68', color2='#8A9A58', seed=7),
           dict(type='city', x0=.5, x1=.98, y=.64, height=.1, domes=1, haze=.25, seed=3), dict(type='tower', x=.72, w=.02, y_top=.44, y_base=.64, roof='cone'),
           dict(type='path', pts=[[.55, .66], [.35, .8], [-.05, .97]], width=.07, color='#C9B080'), dict(type='cypress', pts=[[.2, .7, .12], [.26, .72, .1], [.9, .74, .12]])],
 'bruselas': [SKY('#A0B8C8', '#EEE6D2'), dict(type='houses', pts=[[x / 100, .66 + (x % 3) * .004, .045, .06 + (x % 4) * .01] for x in range(10, 92, 5)], church=[.52, .64, .3], seed=3),
              dict(type='ground', y=.68, color='#8FA65E', seed=3), dict(type='path', pts=[[.5, .69], [.42, .82], [.2, 1.02]], width=.1, color='#C4AA78')],
 'flandes': [SKY('#93AEC2', '#E4E0D0', clouds=6), dict(type='houses', pts=[[.15, .7, .06, .07], [.22, .71, .05, .06], [.28, .7, .06, .08], [.72, .7, .06, .07], [.79, .71, .05, .06]], church=[.5, .68, .3]),
             dict(type='ground', y=.72, color='#93A868', seed=4), dict(type='path', pts=[[-.05, .95], [.5, .88], [1.05, .95]], width=.08, color='#C4AA78')],
 'parada': [SKY(), dict(type='hills', y=.56, amp=.08, color='#6E8A5E', haze=.3, trees=40, seed=21, blur=1),
            dict(type='houses', pts=[[.05, .7, .1, .12], [.17, .71, .08, .1], [.74, .7, .1, .13], [.86, .705, .09, .11]], seed=8),
            dict(type='ground', y=.7, color='#9DAE68', seed=8), dict(type='path', pts=[[-.05, .92], [.5, .86], [1.05, .92]], width=.12, color='#C9B080')],
 'noche': [dict(type='sky', top='#141c2e', bottom='#3a3f52', clouds=0), dict(type='hills', y=.6, amp=.08, color='#1f2a26', trees=40, seed=4),
           dict(type='tents', x0=.05, x1=.95, y0=.62, y1=.74, n=9, colors=['#6a5a48', '#5a4a3a', '#7a6a52']),
           dict(type='ground', y=.74, color='#2e3628', color2='#252c20', seed=6)],
 'palacio': [dict(type='interior', color='#C2A57A', windows=3, floor=.74, tapestry=[.38, .62], tile='#8a6a4a', tile2='#5e4630', curtain=True)],
 'oficina': [dict(type='interior', color='#BCA684', windows=2, floor=.7, table=[.3, .7, .66], papers=6, tile='#7a5e44', tile2='#5c4532')],
 'iglesia': [SKY('#8DA4B6', '#E2DCCC'), dict(type='houses', pts=[[.05, .74, .09, .1], [.15, .745, .07, .09], [.8, .74, .09, .11], [.9, .745, .08, .09]], church=[.5, .74, .62], seed=5),
             dict(type='ground', y=.74, color='#B9A987', color2='#A8977A', texture=False, seed=2)],
 'mar_tormenta': [dict(type='sky', top='#2c3440', bottom='#6a7680', clouds=0, overcast=3, cloud='#4a525c', cloud_y=[0, .35], seed=3),
                  dict(type='sea', y=.48, top='#3c5868', bottom='#22394a', waves=14)],
 'mar': [SKY('#86AFCB', '#E6E2D0'), dict(type='sea', y=.5, top='#4F8DAA', bottom='#2F6A8A', waves=8, sparkle=True)],
 'valle': [SKY('#86A0B6', '#DCE0DC'), dict(type='mountains', y=.5, amp=.4, color='#6F8079', haze=.3, snow=True, seed=17),
           dict(type='hills', y=.72, amp=.1, color='#5F7D52', trees=50, seed=12), dict(type='ground', y=.8, color='#7A9A5A', seed=11),
           dict(type='path', pts=[[-.05, .95], [.5, .9], [1.05, .93]], width=.07, color='#B9A47A')],
 'guerra': [dict(type='sky', top='#5a5450', bottom='#b8a890', clouds=0, overcast=2, cloud='#7a706a', cloud_y=[0, .3]),
            dict(type='hills', y=.62, amp=.05, color='#4e5a42', haze=.3, trees=30, seed=2), dict(type='ground', y=.66, color='#8a8460', color2='#706a4c', seed=3)],
 'sendero': [SKY('#8FB4D0', '#EEEAD8'), dict(type='hills', y=.55, amp=.12, color='#6E8A5E', haze=.35, trees=40, seed=31, blur=1),
             dict(type='hills', y=.72, amp=.08, color='#5F7D52', trees=40, seed=33), dict(type='ground', y=.78, color='#8FA65E', seed=9),
             dict(type='path', pts=[[.48, .78], [.42, .86], [.2, 1.02]], width=.14, color='#C9B080')],
}
for n, items in R.items():
    spec = dict(seed=len(n), items=items); (HERE / f'{n}.json').write_text(json.dumps(spec, indent=1), encoding='utf-8')
    if len(sys.argv) < 2 or n in sys.argv[1:]:
        paint(spec).save(HERE / f'{n}.png'); print(n)
