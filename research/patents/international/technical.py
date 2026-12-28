def useful(low):
    # Preserve all title hits for EP/WO (for which only titles are indexed).
    if low[2:4] != b'us':
        return True
    terms = (b'batter', b'anode', b'cathode', b'positive electrode', b'negative electrode',
             b'electrolyt', b'lithium', b'electrochemical', b'electricity storage',
             b'energy storage', b'power storage', b'cell test', b'cell voltage',
             b'storage cell', b'electric accumulator', b'guard electrode', b'kelvin probe',
             b'contact resistance', b'vanadium oxide', b'vanadium pentoxide', b'silicide')
    probe = low.split(b'","',2)
    if len(probe)>1 and any(k in probe[1] for k in terms):
        return True
    if any(t in low for t in (b'positive electrode', b'negative electrode', b'cell voltage',
                b'secondary cell', b'lithium ion', b'lithium-ion', b'charge capacity',
                b'guard electrode', b'kelvin probe', b'capacity recovery', b'cell potential',
                b'vanadium oxide', b'vanadium pentoxide', b'electrochemical cell')):
        return True
    if b'electroly' in low and (b'electrod' in low or b'ion' in low):
        return True
    if b'batter' in low and any(w in low for w in (
            b'charge state',b'state of charge',b'charge amount',b'discharg',b'health',
            b'open circuit',b'open-circuit',b'cell test',b'self-heal',b'recover',b'relax',
            b'short circuit',b'degra',b'resistance measur',b'electrode',b'stack pressure',
            b'silicon oxide',b'magnesium',b'reservoir',b'thermorespon',b'capacity test')):
        return True
    return b'guard' in low and (b'conductance' in low or b'leakage' in low or b'resistance' in low)
