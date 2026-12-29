from fix11h import sub
sub('scenery.py', ('"warmout", "candle", "night"):', '"warmout", "warmin", "candle", "night"):'), ('    elif mood == "warm":\n', '    elif mood in ("warm", "warmin"):\n'), ('        base.alpha_composite(_herbs_frame(seed))\n', '        if mood == "warm": base.alpha_composite(_herbs_frame(seed))   # cottages only; palaces use warmin\n'))
sub('build11.py', ('"warmout" if mood == "warm" and getattr(fn, "key", "") != "interior" else mood', '("warmin" if getattr(fn, "key", "") == "interior" else "warmout") if mood == "warm" else mood'))
sub('shots11_src.py', ('call(660, 296, 960, 220, "morrión"', 'call(690, 296, 970, 400, "morrión"'), ('lab(960, 230, "3 palmos detrás"', 'lab(480, 330, "3 palmos detrás"'))
sub('formation.py', ('                lw *= 1.25\n', '                lw *= 1.9\n'))
