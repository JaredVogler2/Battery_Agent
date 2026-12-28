"""C96. Rational upper and lower witnesses for the continuous history example.

No optimization or transcendental floating-point calculations are needed.
All times are in seconds and all sample errors are in mV.
"""
from fractions import Fraction as Q

X,Y = Q('.651809846611229596783126370122'),Q('1.664480018939540323048896127858')
C,D = Q('2.405207100342010023421581599756'),Q('.393710457443743608517795075901')
RATES = tuple(map(Q,('.0839675289970159959097609404',
                     '.4571578847208165293860983599',
                     '1.3387716185145101310598545668')))
P,R = Q('.371096292880933133127864957951'),Q('.289686477860193891064634947020')
WEIGHTS = P,-R,1-P-R
RADIUS = Q('1e-20')


def exp_bounds(x):
    """Enclose exp(-x) by the alternating tail at orders 100 and 101."""
    if not 0<=x<=96:
        raise ValueError(x)
    if x>8:
        # For the fourth residual extremum of C101. Round outwards
        # before taking a positive integer power to limit integer sizes.
        a,b = exp_bounds(x/12)
        scale = 10**60
        return Q(a*scale//1,scale)**12,Q(-((-b*scale)//1),scale)**12
    # Sum the finite polynomial over the common denominator n! b^n.
    a,b = x.numerator,x.denominator
    num = den = power = 1
    for j in range(1,102):
        power *= -a
        if j==101:
            upper = Q(num,den)
        num = num*j*b+power
        den *= j*b
    return Q(num,den),upper


def enclose(terms,left,right):
    """Bounds for a real exponential sum at every point in [left,right]."""
    lo,hi = Q(),Q()
    for weight,exponent in terms:
        a = exp_bounds(-exponent*left)
        b = exp_bounds(-exponent*right)
        endpoints = [weight*v for v in a+b]
        lo += min(endpoints)
        hi += max(endpoints)
    return lo,hi


def stationary(terms,roots,radius=RADIUS):
    """Cover every stationary point by sign-changing intervals.

    n distinct real exponentials have at most n-1 zeros by induction:
    divide by one exponential, differentiate and apply Rolle's theorem.
    """
    diff = [(w*t,t) for w,t in terms if w*t]
    if len({t for w,t in diff})!=len(diff) or len(diff)!=len(roots)+1:
        raise ValueError('wrong number of brackets')
    boxes = []
    for r in roots:
        a,b = r-radius,r+radius
        left = enclose(diff,a,a)
        right = enclose(diff,b,b)
        if (a<=0 or (boxes and a<=boxes[-1][1]) or
                not (left[1]<0<right[0] or right[1]<0<left[0])):
            raise ArithmeticError('root not isolated')
        boxes.append((a,b))
    return boxes


def certify(H=Q(2)):
    """Upper bound for a three-reading predictor, lower for arbitrary prediction."""
    if not Y<=H<=Q('2.06894933'):
        raise ValueError('history outside certified window')
    err = [(1+C-D,-4),(-1,-5),(-C,X-4),(D,Y-4)]
    boxes = stationary(err,RATES)
    # At k=0 and in the limit k->infinity the residual vanishes.
    peak = max(abs(x) for a,b in boxes for x in enclose(err,a,b))
    upper = 1000*peak+Q('.5')*(abs(1+C-D)+C+D)

    # H(z) = sum_j w_j [exp(-k_j*(4-z))-exp(-4*k_j)].
    # First isolate roots of its derivative in z using signs of sums
    # evaluated in the variable t=4-z.
    modes = [(w,-k) for w,k in zip(WEIGHTS,RATES,strict=True)]
    bounds = stationary(modes,[4-Y,4-X])+[(4-H,4-H),(Q(4),Q(4))]
    lows,highs = zip(*(enclose(modes,a,b) for a,b in bounds))
    now = enclose(modes,Q(4),Q(4))
    future = enclose(modes,Q(5),Q(5))
    eta = Q('1e-17')
    q = Q('.001')
    if min(lows)-now[1]<-eta or max(highs)-now[0]>q+eta:
        raise ArithmeticError('prior readings are distinguishable')
    if sum(map(abs,WEIGHTS))!=1:
        raise ArithmeticError('invalid mode budget')
    # Rescale and shift the unknown baseline so that all observations
    # can be zero for this history and its negative.
    scale = q/(q+2*eta)
    lower = Q('.5')-1000*eta+1000*scale*(now[0]-future[1])
    if not Q('5.9695947178')<lower<=upper<Q('5.9695947179'):
        raise ArithmeticError('could not certify requested interval')
    return lower,upper



def certify_pair():
    """Prove the best present-and-one-past performance for the same example."""
    s = Q('.345953256990254672734756728047')
    c = Q('2.345854784595234887021926915117')
    a,b = Q('.11007283665851168338037207274'),Q('.684090450093575316428374269901')
    p = Q('.432774691896048899096859992445')
    err = [(1+c,-4),(-1,-5),(-c,s-4)]
    boxes = stationary(err,[a,b])
    upper = 1000*max(abs(v) for x,y in boxes for v in enclose(err,x,y))+Q('.5')+c
    modes = [(p,-a),(p-1,-b)]
    now = enclose(modes,Q(4),Q(4))
    future = enclose(modes,Q(5),Q(5))
    boxes = stationary(modes,[4-s])+[(Q(0),Q(0)),(Q(4),Q(4))]
    maximum = max(enclose(modes,x,y)[1] for x,y in boxes)-now[0]
    q,eta = Q('.001'),Q('1e-17')
    if maximum>q+eta:
        raise ArithmeticError('witness violates one-reading constraint')
    # If the past increment is negative at the one selected lag, reduce
    # the magnitude of the negative mode to make it exactly zero. This
    # increases the target difference and respects the mass cap.
    lower = Q('.5')+1000*q/(q+eta)*(now[0]-future[1])
    if not Q('11.3306114667')<lower<=upper<Q('11.3306114668'):
        raise ArithmeticError('pair interval')
    return lower,upper


if __name__=='__main__':
    certify_pair()
    print('Certified 11.3306114667 < best pair error in mV < 11.3306114668.')
    certify()
    print('Certified 5.9695947178 < minimax error in mV < 5.9695947179.')
