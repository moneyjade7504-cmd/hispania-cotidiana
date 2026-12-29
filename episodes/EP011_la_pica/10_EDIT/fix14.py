from fix11h import sub
sub('pica.py', ('    if face: rx = max(rx, 0.02 + fwd)\n', '    if face: rx = max(rx, 0.02 + fwd)\n    elif up and a != "bote" and view in ("front34", "back34"): rx = 0.19   # upright shaft stands clear of the face\n'))
