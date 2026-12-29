from civil import Pen
import espada20 as E
pen = Pen(); pen.poly([(-20,-20),(1940,-20),(1940,1100),(-20,1100)], fill=(226,210,176), outline=None)
for i,k in enumerate(("hispana","xifos","gala","lacio","falcata","imperial","punal","roja")): E.espada2(pen, 260+(i%2)*900, 110+(i//2)*190, 8, k)
E.espada2(pen, 260, 880, 8, "gala", bend=.95); E.vaina2(pen, 1160, 900, 9)
r=pen.result().convert("RGB"); r.save("qc/esp.jpg")
