"""Write a vacuum-free periodic CP2K input for the substitution controls."""
from crystal import expand, lattice, vector
import argparse

VAC = {'full': (), 'near': (27,28), 'far': (31,32),
       'plane': (19,23), 'other': (20,24), 'offset': (25,26)}
VALENCE = {'Li':3, 'O':6, 'Mn':15, 'W':14}


def kind(atom, doped):
    if doped and atom.index == 1:
        return 'W'
    if atom.element=='Mn':
        return 'MnA' if atom.sub>0 else 'MnB'
    return atom.element


def fmt(vec):
    return ' '.join(format(t,'.10f') for t in vec)


def render(vac='full', w=False, moment=None, cutoff=400, basis='SZV', u=True,
           inter=-1, eps='1.0E-6', max_iter=140, project='cell', fix=None,
           geo=0, restart=None):
    atoms = [a for a in expand(inter=inter) if a.index not in VAC[vac]]
    if moment is None:
        moment = 3 if w else 0
    if moment%2 != int(w):
        raise ValueError('invalid spin projection')
    axes=lattice()
    cell='\n'.join('      '+abc+' '+fmt(vec) for abc,vec in zip('ABC',axes))
    labels=[kind(a,w) for a in atoms]
    xyz=[vector(a.frac,axes) for a in atoms] if fix is None else fix
    if len(xyz)!=len(atoms):
        raise ValueError('wrong number of positions')
    pos='\n'.join(f'      {tag:3} '+fmt(r) for tag,r in zip(labels,xyz))
    kinds=''
    for name in dict.fromkeys(labels):
        el='Mn' if name.startswith('Mn') else name
        count=VALENCE[el]
        mag={'MnA':3,'MnB':-3}.get(name,0)
        kinds+=f'''    &KIND {name}
      ELEMENT {el}
      BASIS_SET {basis}-MOLOPT-SR-GTH-q{count}
      POTENTIAL GTH-PBE-q{count}
      MAGNETIZATION {mag}
'''
        if u and el in ('Mn','W'):
            kinds+=f'''      &DFT_PLUS_U
        L 2
        U_MINUS_J [eV] {3.9 if el=='Mn' else 4.0}
      &END DFT_PLUS_U
'''
        kinds+='    &END KIND\n'
    motion = '' if not geo else f'''&MOTION
  &GEO_OPT
    OPTIMIZER BFGS
    MAX_ITER {geo}
    MAX_FORCE 0.0008
    RMS_FORCE 0.0005
    MAX_DR 0.004
    RMS_DR 0.002
  &END GEO_OPT
&END MOTION
'''
    return f'''&GLOBAL
  PROJECT {project}
  RUN_TYPE {'GEO_OPT' if geo else 'ENERGY_FORCE'}
  PRINT_LEVEL LOW
&END GLOBAL
&FORCE_EVAL
  METHOD QUICKSTEP
  &DFT
    BASIS_SET_FILE_NAME BASIS_MOLOPT
    POTENTIAL_FILE_NAME GTH_POTENTIALS
    UKS
    MULTIPLICITY {moment+1}
    CHARGE 0
    PLUS_U_METHOD LOWDIN
    {'WFN_RESTART_FILE_NAME '+str(restart) if restart else ''}
    &MGRID
      CUTOFF {cutoff}
      REL_CUTOFF 50
      NGRIDS 4
    &END MGRID
    &QS
      METHOD GPW
      EPS_DEFAULT 1.0E-11
    &END QS
    &XC
      &XC_FUNCTIONAL PBE
      &END XC_FUNCTIONAL
    &END XC
    &SCF
      MAX_SCF {max_iter}
      EPS_SCF {eps}
      SCF_GUESS {'RESTART' if restart else 'ATOMIC'}
      &OT
        MINIMIZER DIIS
        PRECONDITIONER FULL_SINGLE_INVERSE
      &END OT
      &PRINT
        &RESTART
          BACKUP_COPIES 0
        &END RESTART
      &END PRINT
    &END SCF
    &PRINT
      &MULLIKEN ON
      &END MULLIKEN
      &LOWDIN ON
      &END LOWDIN
    &END PRINT
  &END DFT
  &SUBSYS
    &CELL
{cell}
    &END CELL
    &COORD
{pos}
    &END COORD
{kinds}  &END SUBSYS
  &PRINT
    &FORCES ON
    &END FORCES
  &END PRINT
&END FORCE_EVAL
{motion}'''


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('vac',choices=VAC)
    p.add_argument('--w',action='store_true')
    p.add_argument('--moment',type=int)
    p.add_argument('--cutoff',type=int,default=400)
    p.add_argument('--basis',choices=('SZV','DZVP'),default='SZV')
    p.add_argument('--no-u',dest='u',action='store_false')
    p.add_argument('--inter',type=int,choices=(1,-1),default=-1)
    p.add_argument('--eps',default='1.0E-6')
    p.add_argument('--max-iter',type=int,default=140)
    p.add_argument('--geo',type=int,default=0)
    p.add_argument('--restart')
    print(render(**vars(p.parse_args())),end='')
