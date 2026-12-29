import sys; sys.path.insert(0,'.')
import stage, light15
from PIL import Image
im=Image.new("RGB",(1920,1080))
for i,n in enumerate(("aldea_n@morning","camino@golden","campus@day","leon@sunset","rio15@noon","leon_in@overcast","campus@night","surcos@dawn","zanja@storm")):
    f=light15.wash(stage.BG[n](1.0).convert("RGB"),n.split("@")[1]); im.paste(f.resize((640,360)),(i%3*640,i//3*360))
im.save("qc/sky.jpg",quality=88)
