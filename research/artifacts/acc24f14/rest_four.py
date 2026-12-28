"""C101. Separation between three and four readings under raw voltage error.

Use only exact rationals. The present is mandatory for the three-reading
lower bound. Four readings attain the full-history guarantee within 1e-10 mV.
"""
from rest_certificate import Q, certify, enclose, stationary


def triples():
    """Bound every pair of past lags 0 <= x <= y <= 2.3, plus the present."""
    # For y <= 2 the continuous lower bound already suffices.
    lo,hi = certify()
    rates = tuple(map(Q,('.084','.457','1.34')))
    split = Q('1.2')
    for i,(weights,roots) in enumerate([
        ((372347684,-288982796,324709520),('2.25005054','3.36688545')),
        ((376014618,-290982404,319042978),('2.20200772','3.37682597')),
        ((380192300,-293268938,312578762),('2.14774684','3.38740738')),
        ((339461626,-250069320,246298856),('2.09114055','3.23552946'))]):
        if sum(map(abs,weights))>10**9:
            raise ArithmeticError('mass budget')
        modes = [(Q(w,10**9),-k) for w,k in zip(weights,rates,strict=True)]
        extrema = stationary(modes,list(map(Q,roots)),Q('1e-7'))
        now = enclose(modes,Q(4),Q(4))
        future = enclose(modes,Q(5),Q(5))
        if Q('.5')+1000*(now[0]-future[1])<=6:
            raise ArithmeticError('insufficient alternative')
        # First three witnesses cover x <= 1.2 and a strip of y.
        # The fourth covers both lags in [1.2,2.3].
        lags = ([(Q(0),split),(2+Q(i,10),2+Q(i+1,10))] if i<3
                else [(split,Q('2.3'))])
        for left,right in lags:
            a,b = 4-right,4-left
            boxes = [(a,a),(b,b)]+[(u,v) for u,v in extrema if u<=b and v>=a]
            for u,v in boxes:
                if u==v==4:  # Exactly zero by definition.
                    continue
                lower,upper = enclose(modes,u,v)
                if lower<now[1] or upper>now[0]+Q('.001'):
                    raise ArithmeticError('unmasked readings')
    return lo,hi


# H, lags, increment coefficients (+,-,+), three active rates,
# two absolute masses, fourth residual extremum and requested bounds in mV.
CASES = [
    ('2.069',
     '.651818512453476068971652990613451014','1.66451554391802154149362050393692737',
     '2.40585121075012066056254443987842768','.394332385871255329894894603998815631',
     '.000305092100508833113097285767781757904',
     '.0839631684075198206856592185723048734','.457130495160492317037150856963017477',
     '1.33865805730715809810089238512457408',
     '.371135897313689704323505909813706836','.289700517817476464155359811000695451',
     '18.1824465563163217234050413665646257','5.9695946718','5.9695946719'),
    ('2.3',
     '.705200204592713995341008285019711051','1.83604078415485320980610566895429233',
     '3.13761182238767305647798232872157462','1.19661844714270875002538202745891586',
     '.405729998431707016050285980525323562',
     '.0730806422096288085086695493031371493','.386403789469903740003245945247745917',
     '1.01631352045066420819882677101173713',
     '.466077909189236685469274973462643883','.318575189161919632572247976446550707',
     '2.31501863632824459655647800733303348','5.6117642180','5.6117642181')]


def four(case):
    H,x,y,c,d,e,a,b,k,p,r,last,lo,hi = map(Q,case)
    if not 0<x<y<H<4 or min(c,d,e,p,r,1-p-r,1+c-d+e)<=0:
        raise ValueError('invalid design')
    err = [(1+c-d+e,-4),(-1,-5),(-c,x-4),(d,y-4),(-e,H-4)]
    boxes = stationary(err,[a,b,k,last])
    peak = max(abs(v) for u,w in boxes for v in enclose(err,u,w))
    upper = 1000*peak+Q('.5')+c+e
    modes = [(p,-a),(-r,-b),(1-p-r,-k)]
    boxes = stationary(modes,[4-y,4-x])+[(4-H,4-H),(Q(4),Q(4))]
    lows,highs = zip(*(enclose(modes,u,v) for u,v in boxes))
    now = enclose(modes,Q(4),Q(4))
    future = enclose(modes,Q(5),Q(5))
    eta,q = Q('1e-17'),Q('.001')
    if min(lows)-now[1]<-eta or max(highs)-now[0]>q+eta:
        raise ArithmeticError('history exposed')
    lower = Q('.5')-1000*eta+1000*q/(q+2*eta)*(now[0]-future[1])
    if not lo<lower<=upper<hi:
        raise ArithmeticError('four observations')
    return lower,upper


def prove():
    lo,hi = triples()
    if certify(Q('2.06894933'))[0]<=Q('5.9695947178'):
        raise ArithmeticError('interval endpoint')
    for case in CASES:
        if four(case)[1]>=lo:
            raise ArithmeticError('overlapping certificates')
    return lo,hi


if __name__=='__main__':
    prove()
    print('Best present plus two past readings, 2 to 2.3 s of history:')
    print('5.9695947178 < worst error in mV < 5.9695947179')
    for case in CASES:
        print(case[0],'s of history, full information and four readings:')
        print(case[-2],'< worst error in mV <',case[-1])
