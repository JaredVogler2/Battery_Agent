"""Recalculate from pinned public source data or verify chemistry against saved summaries."""
from pathlib import Path
from argparse import ArgumentParser
import chart, substitution, chemistry, spectra, electro, source, ying, wash


def derive(write=False):
    m=source.read('profiles.csv')
    for name,rows in [
        ('energy_parts', electro.energy_parts(m)),
        ('swing', spectra.denominator(source.read('O1s.csv'))),
        ('electron_test', chemistry.electrons(m)),
        ('lithium_balance', chemistry.lithium(m)),
        ('sulfate', chemistry.prior()),
        ('sulfate_rounding', chemistry.rounding()),
        ('sulfate_inventory', chemistry.deliverable()),
        ('sulfate_limits', chemistry.alternative()),
        ('wash_bracket', wash.parts()),
        ('wash_effect', wash.effects()),
        ('wash_chemistry', wash.stoich()),
        ('wash_null', wash.passive()),
        ('wash_stress', wash.sensitivity()),
        ('wash_assay', wash.assay()),
        ('wash_solution', wash.solution()),
        ('substitution', substitution.center()),
        ('substitution_error', substitution.screen()),
        ('discriminator', chemistry.discriminator(m,wash.effects())),
        ('depth', chemistry.depth())]:
        source.save(name+'.csv',rows,write)
    chart.make(write)


def replay(folder,fetch=False,write=False):
    source.verify(folder,fetch)
    t=dict(source.tables(folder))
    cells=electro.dataset(t)
    g=dict(spectra.profiles(t))
    image=spectra.graphic(folder)
    data=dict(spectra.interfaces(t))
    for name,rows in [
        ('profiles', electro.metrics(cells)),
        ('windows', electro.windows(cells)),
        ('stress', electro.stress(cells)),
        ('cycles', electro.cycles(t,cells)),
        ('ledger', electro.ledger(t)),
        ('loading', electro.rates(t)),
        ('dose_rates', electro.dose_rates(t)),
        ('pulses', electro.pulses(t,cells)),
        ('clocks', electro.clocks(t)),
        ('O1s', spectra.components(g)),
        ('assignment', spectra.match(g,image)),
        ('perturbations', spectra.challenge(g,image)),
        ('raman', spectra.raman(t)),
        ('doublets', spectra.doublets(data)),
        ('ying_profiles', ying.controls(folder)),
        ('wash_check', wash.corroborate(folder)),
        ('graphic_axis', spectra.graphic_axis(folder,data)),
        ('alignment', spectra.alignment(data))]:
        source.save(name+'.csv',rows,write)
    derive(write)


if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('folder',type=Path,nargs='?')
    p.add_argument('--fetch',action='store_true')
    p.add_argument('--write',action='store_true')
    args=p.parse_args()
    if args.folder is None:
        if args.fetch or args.write:
            p.error('need a cache directory outside the repository')
        derive()
    else:
        replay(args.folder,args.fetch,args.write)
    print("Reproduced public-source results" if args.folder else "Reproduced results from saved summaries")
