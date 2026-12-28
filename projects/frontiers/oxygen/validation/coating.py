"""F19. Transfer a measured area or a geometric scenario to a coating mass requirement."""
from math import sqrt

AVOGADRO = 6.02214076e23
BERLINITE = 2.618  # g/cm3, crystalline AlPO4 reference, not an assay of the films


def core_density():
    """Zhang SI Tables 1-2, nominal O2 and three formula units per hexagonal cell."""
    mass = 1.21 * 6.94 + 0.28 * 58.6934 + 0.49 * 54.938 + 0.02 * 91.224 + 2 * 15.999
    volume_a3 = sqrt(3) / 2 * 2.8297**2 * 14.0885
    return 3 * mass / (AVOGADRO * volume_a3 * 1e-24)


def projected(rows):
    """Visual chord sensitivity uses +/-5 px per edge, whole-object spans +/-10 px."""
    for row in rows:
        dx = row["chord_end"] - row["chord_start"]
        scale = row["scale_end"] - row["scale_start"]
        length = row["scale_um"]
        edge = 5 if row["method"] == "visual" else 10
        yield dict(panel=row["panel"], row=row["chord_y"], chord_um=length * dx / scale,
                   short_um=length * (dx - 2 * edge) / (scale + 2),
                   long_um=length * (dx + 2 * edge) / (scale - 2))


def coating_mass(diameter_um, thickness_nm, film=BERLINITE, core=None):
    """g of dense shell/g of smooth solid spherical core for complete coverage."""
    rho = core_density() if core is None else core
    return film / rho * ((1 + .002 * thickness_nm / diameter_um)**3 - 1)


def outer_thickness(diameter_um, dose, film=BERLINITE, core=None):
    rho = core_density() if core is None else core
    return 500 * diameter_um * ((1 + dose * rho / film)**(1 / 3) - 1)


def max_area(dose, t_nm, film=BERLINITE, coverage=1.0):
    """m²/g, no overlapping shell volumes, no diffusion of coating into the core."""
    return dose / (.001 * t_nm * coverage * film)


def shells():
    for core, film in ((core_density(), BERLINITE), (5.0, 1.6)):
        for dose in (.0016, .005):
            critical = 10 / outer_thickness(1, dose, film, core)
            for d in (.30, .50, 1.0, 8.5, 9.6):
                area = 6 / (core * d)
                required = coating_mass(d, 10, film, core)
                yield dict(core_g_cm3=core, film_g_cm3=film, dose_pct=dose * 100, diameter_um=d,
                           smooth_area_m2_g=area, complete_t_nm=outer_thickness(d, dose, film, core),
                           required_for_10nm_pct=100 * required, fraction_10nm_max=min(1, dose / required),
                           critical_d_um=critical, area_limit_10nm_m2_g=max_area(dose, 10, film),
                           area_limit_0p6nm_m2_g=max_area(dose, .6, film))


def area_plan():
    """0.60 nm planar-equivalent targets. Directly measured accessible area would replace scenarios."""
    for area in (.15, .25, 1.0, 2.0, 2.75, 3.2, 4.0):
        needed = area * BERLINITE * .6 * .001
        yield dict(accessible_m2_g=area, wt_pct_needed=100 * needed,
                   P_umol_g=1e6 * needed / 121.952,
                   equivalent_t_at_0p16_nm=.0016 / (.001 * area * BERLINITE),
                   equivalent_t_at_0p50_nm=.005 / (.001 * area * BERLINITE),
                   fraction_of_0p50_feed=needed / .005)
