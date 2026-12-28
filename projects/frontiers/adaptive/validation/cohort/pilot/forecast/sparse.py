"""Minimum fixed and history-dependent observation counts for independent errors.

IDs may be any distinct positive integers. Internally slot eligibility is an
integer bitset with bit k representing a reading at k periods. All comparisons
use exact numbers and include the endpoints of each voltage interval.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations

from archive import GRID, T
from prefix import grid


def bits(mask):
    while mask:
        z = mask & -mask
        yield z.bit_length()-1
        mask -= z


def cover(options):
    """Exact minimum hitting set, with dominance removal and memoization."""
    # If A is a subset of B, hitting A already hits B.
    ordered = sorted(set(options),key=lambda x:(x.bit_count(),x))
    if not ordered:
        return ()
    if not ordered[0]:
        return None
    masks=[]
    for z in ordered:
        if all((z & old)!=old for old in masks):
            masks.append(z)
    # For each time, represent the pairs it separates, keeping the first
    # representative of each undominated coverage pattern.
    tracks={}
    for i,group in enumerate(masks):
        for k in bits(group):
            tracks[k] = tracks.get(k,0) | (1<<i)
    slots = {}
    for k,z in sorted(tracks.items(),key=lambda kv:(-kv[1].bit_count(),kv[0])):
        if all((z & old)!=z for old in slots):
            slots[z] = k
    choices=[tuple(z for z in slots if z & (1<<i)) for i in range(len(masks))]

    @lru_cache(None)
    def solve(todo):
        if not todo:
            return ()
        i = min(bits(todo),key=lambda j:len(choices[j]))
        return min((tuple(sorted((slots[z],*solve(todo & ~z)))) for z in choices[i]),
                   key=lambda seq:(len(seq),seq))
    return solve((1<<len(masks))-1)


def maximal(groups):
    out = []
    for group in sorted(set(groups),key=lambda s:(-len(s),s)):
        if not any(set(group)<=set(x) for x in out):
            out.append(group)
    return tuple(out)


class Game:
    """Worst-case prediction on a regular clock under pointwise uncertainty."""
    def __init__(self, curves, mode, e, warning=5460*T, target=60*T,
                 start=0, common=False, tick=GRID):
        self.e, self.warning, self.target, self.tick = e,warning,target,tick
        self.ids = tuple(sorted(curves))
        self.duration = {i:s[-1][0] for i,s in curves.items()}
        if (not curves or min(e,warning,start,target)<0 or tick<=0 or
                min(self.duration.values())<warning):
            raise ValueError('clock or radius')
        self.first = (start+tick-1)//tick
        self.deadline = {i:(d-warning)//tick for i,d in self.duration.items()}
        if common:
            self.deadline = dict.fromkeys(self.ids,min(self.deadline.values()))
        self.sampled = {i:grid(s,mode,tick) for i,s in curves.items()}
        self.ok = {}
        for i,j in combinations(self.ids,2):
            if abs(self.duration[i]-self.duration[j])>2*target:
                stop = min(self.deadline[i],self.deadline[j])
                u,v = self.sampled[i],self.sampled[j]
                self.ok[i,j] = sum(1<<k for k in range(self.first,stop+1)
                                   if abs(u[k]-v[k])>2*e)
        self.latest = lru_cache(None)(self._latest)

    def fixed(self):
        return cover(self.ok.values())

    def clear(self, ids):
        d = [self.duration[i] for i in ids]
        return max(d)-min(d)<=2*self.target

    def children(self, ids, slot):
        # Any nonempty surviving group also survives at the greatest
        # lower endpoint of its intervals. Discard contained groups.
        y = sorted((self.sampled[i][slot],i) for i in ids)
        groups=[]
        right=0
        for left,(x,_) in enumerate(y):
            old=right
            while right<len(y) and y[right][0]-x<=2*self.e:
                right+=1
            if right>old:
                groups.append(tuple(sorted(i for v,i in y[left:right])))
        return tuple(sorted(groups,key=lambda s:(-len(s),s)))

    def _latest(self, ids, remaining):
        """Last possible first slot, -1 on failure, sentinel if no test needed."""
        if self.clear(ids):
            return max(self.deadline.values())+1
        if remaining==0:
            return -1
        stop = min(self.deadline[i] for i in ids)
        usable = ((1<<(stop+1))-1) & ~((1<<self.first)-1)
        if remaining==1:
            for p in combinations(ids,2):
                if p in self.ok:
                    usable &= self.ok[p]
            return usable.bit_length()-1
        for k in range(stop,self.first-1,-1):
            children = self.children(ids,k)
            if ids in children:  # no information on at least one possible path
                continue
            if all(self.latest(c,remaining-1)>k for c in children):
                return k
        return -1

    def adaptive(self):
        plan = self.fixed()
        if plan is None:
            return None
        for depth in range(len(plan)+1):
            if self.latest(self.ids,depth)>=0:
                return depth
        raise ArithmeticError('a fixed plan is adaptive too')

    def paths(self,ids,remaining,after=-1):
        """Finite proof tree. Child IDs are conservative supersets of survivors."""
        if self.clear(ids):
            yield ids,remaining,None,()
            return
        k = self.latest(ids,remaining)
        if k<=after:
            raise ValueError('infeasible')
        children = self.children(ids,k)
        yield ids,remaining,k,children
        for child in children:
            yield from self.paths(child,remaining-1,k)

    def run(self, observe, depth):
        """Return (slots, IDs, midpoint) or decline on an impossible observation."""
        ids = self.ids
        used = []
        while not self.clear(ids):
            if depth<=0:
                raise ValueError('too few observations')
            k = self.latest(ids,depth)
            if k<0 or (used and k<=used[-1]):
                raise ValueError('no plan')
            value = observe(k)
            if type(value) not in (F,int):
                raise ValueError('use exact readings')
            used.append(k)
            ids = tuple(i for i in ids if abs(self.sampled[i][k]-value)<=self.e)
            if not ids:
                return tuple(used),(),None
            depth-=1
        values = [self.duration[i] for i in ids]
        return tuple(used),ids,F(min(values)+max(values),2)

    def independent_pairs(self):
        """One incompatible set of obligations giving a lower bound on fixed size."""
        if any(z==0 for z in self.ok.values()):
            return None
        # Search up to the size of a known optimal cover. The other-pair
        # index is advanced monotonically, so no order duplicates occur.
        seq = sorted(self.ok,key=lambda p:self.ok[p].bit_count())
        def pick(candidates,n):
            if n==0:
                return ()
            for k,p in enumerate(candidates):
                if len(candidates)-k<n:
                    break
                nxt = [q for q in candidates[k+1:] if not self.ok[p] & self.ok[q]]
                result = pick(nxt,n-1)
                if result is not None:
                    return (p,)+result
        for size in reversed(range(len(self.fixed())+1)):
            result = pick(seq,size)
            if result is not None:
                return result
