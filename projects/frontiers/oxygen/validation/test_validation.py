"""Independent F19 numerical, provenance and negative-result checks."""
from itertools import product
from math import pi
import os
from pathlib import Path
import unittest
from xml.etree import ElementTree as ET

import coating as c
import figure
import validation as v


class Geometry(unittest.TestCase):
    def test_density_and_spherical_mass(self):
        self.assertAlmostEqual(c.core_density(), 4.36349, places=5)
        for row in c.shells():
            r_nm = row["diameter_um"] * 500
            core = row["core_g_cm3"] * 4 * pi * r_nm**3 / 3
            shell = row["film_g_cm3"] * 4 * pi * ((r_nm + 10)**3 - r_nm**3) / 3
            self.assertAlmostEqual(row["required_for_10nm_pct"], 100 * shell / core)
            self.assertAlmostEqual(c.coating_mass(row["critical_d_um"], 10, row["film_g_cm3"],
                                                 row["core_g_cm3"]), row["dose_pct"] / 100)
            if row["diameter_um"] <= 1:
                self.assertLess(row["complete_t_nm"], 3)
        self.assertGreater(c.outer_thickness(8.5, .005), 10)
        self.assertLess(c.outer_thickness(9.6, .0016), 5)

    def test_area_and_donor_mass(self):
        self.assertAlmostEqual(c.max_area(.005, 10), .19098549, places=7)
        a = next(row for row in c.area_plan() if row["accessible_m2_g"] == 2.75)
        # Convert m² to cm², nm to cm and grams to percent independently.
        self.assertAlmostEqual(a["wt_pct_needed"], 100 * 2.75e4 * .60e-7 * 2.618)
        self.assertAlmostEqual(a["P_umol_g"] * 121.952 / 1e4, a["wt_pct_needed"])
        self.assertGreater(c.max_area(.005, .6), 3.18)
        self.assertLess(c.max_area(.005, .6), 3.20)

    def test_scale_and_chords(self):
        rows = list(c.projected(v.read("sem_pixels.csv")))
        self.assertEqual(len(rows), 14)
        self.assertAlmostEqual(rows[-5]["chord_um"], 78 / 159)
        self.assertLess(max(row["long_um"] for row in rows[-5:]), .57)
        self.assertGreater(min(row["short_um"] for row in rows[:-5]), 7.6)


class Validation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tables = v.tables()
        cls.p = cls.tables["pouch.csv"]

    def test_replay_and_plot(self):
        for name, rows in self.tables.items():
            self.assertEqual((v.HERE / name).read_text(), v.encode(rows), name)
        svg = figure.render(self.tables)
        self.assertEqual((v.HERE / "overview.svg").read_text(), svg)
        self.assertTrue(ET.fromstring(svg).tag.endswith("svg"))

    def test_marker_heights_and_charge_conventions(self):
        p = self.p
        self.assertEqual([r["cycle"] for r in p], list(range(1, 51)))
        for row in v.read("pouch_pixels.csv"):
            for key in ("q", "ce"):
                self.assertIn(row[key + "_bottom"] - row[key + "_top"], range(9, 15))
        self.assertGreater(p[0]["CE_lo"], 1)
        self.assertAlmostEqual(p[-1]["CE"], (1543.5 - 1204) / (1543.5 - 1179))
        self.assertAlmostEqual(p[-1]["Q_Ah"], (1543.5 - 1334.5) * 6 / 401)
        self.assertLess(p[-1]["max_Wh_kg_if_dis"], 255)
        for field in ("charge", "discharge"):
            q_in = sum(r["Q_Ah"] / (r["CE"] if field == "discharge" else 1) for r in p)
            q_out = sum(r["Q_Ah"] * (r["CE"] if field == "charge" else 1) for r in p)
            self.assertAlmostEqual(q_in - q_out, v.delta(p, field))

    def test_extrema_against_corner_enumeration(self):
        # Includes a CE above 1. A fixed endpoint of D is not always adverse.
        series = self.p[:3]
        q_choices = [(r["Q_lo_Ah"], r["Q_hi_Ah"]) for r in series]
        e_choices = [(r["CE_lo"], r["CE_hi"]) for r in series]
        for field in ("charge", "discharge", "lag"):
            values = []
            for q, e in product(product(*q_choices), product(*e_choices)):
                if field == "lag":
                    value = sum(q[j-1] / e[j] - q[j] for j in (1, 2))
                elif field == "charge":
                    value = sum(q) - sum(a * b for a, b in zip(q, e))
                else:
                    value = sum(a / b for a, b in zip(q, e)) - sum(q)
                values.append(value)
            for side, expected in [(-1, min(values)), (1, max(values))]:
                actual = (v.lag_delta(series[0], series[1:], side) if field == "lag"
                          else v.delta(series, field, side))
                self.assertAlmostEqual(actual, expected)

    def test_charge_budget_and_breakpoints(self):
        mmol_per_salt = .1 * 8.1 / 1.268
        self.assertAlmostEqual(v.salt_ah(4), 8 * mmol_per_salt * 26.8014811444 / 1000)
        self.assertAlmostEqual(v.salt_ah(21), .71907, places=5)
        for row in self.tables["salt_budget.csv"]:
            side = -1 if row["case"] == "lower" else 0
            excess = v.delta(self.p[40:], row["capacity"], side, row["CE_increase_percentage_points"]/100)
            self.assertAlmostEqual(excess, row["allowance_Ah"])
            self.assertAlmostEqual(v.salt_ah(row["electrons_per_salt"], row["required_EC_g_Ah"]),
                                   row["imbalance_Ah"])
        late = [r for r in self.tables["windows.csv"] if r["start"] == 41]
        self.assertGreater(min(r["lower_Ah"] for r in late), v.salt_ah(4))
        self.assertGreater(min(r["lower_Ah"] for r in late if r["center_px"] == 2), 1.13)
        self.assertLess(min(r["lower_Ah"] for r in late), v.salt_ah(21))
        self.assertGreater(min(r["min_fill_g_if_carbon_only"] for r in late if r["center_px"] == 2), 67.2)
        # A large CE bias explicitly breaks the stronger 21-electron conclusion.
        self.assertLess(v.delta(self.p[40:], "discharge", ce_offset=.03), v.salt_ah(21))

    def test_profile_integral_and_sensitivity(self):
        xyz = list(v.read("profile_pixels.csv"))
        center, *outer = self.tables["energy.csv"]
        self.assertEqual(len(xyz), 1956)
        mids = [5 - 3.5 * (r["discharge_mid"] - 210) / 1766.5 for r in xyz]
        q = [(r["x"] - 540) / 439 for r in xyz]
        q, volts = [0] + q + [1973/439], [4.5] + mids + [2]
        wh = sum((b-a) * (u+w) / 2 for a, b, u, w in zip(q, q[1:], volts, volts[1:]))
        self.assertAlmostEqual(center["energy_Wh_kg"], wh / .0575)
        self.assertAlmostEqual(center["mean_V"], wh / q[-1])
        self.assertLess(center["mean_V"], center["mid_V"])
        self.assertGreater(outer[-1]["mean_V"], 3.61)
        self.assertLess(outer[-2]["mean_V"], 3.61)
        self.assertGreater(outer[-2]["energy_Wh_kg"] * .95, self.p[-1]["max_Wh_kg_if_dis"])

    def test_matched_controls_and_retention(self):
        rows = self.tables["matched.csv"]
        for r in rows:
            if r["panel"] == "Chen_2d" and r["cycle"] >= 300:
                self.assertGreater(r["min_energy_gap_Wh_kg"], 180)
            elif r["panel"] == "Chen_3g" and r["cycle"] == 40:
                self.assertGreater(r["gap_lo"], 117)
                self.assertLess(r["min_energy_gap_Wh_kg"], 0)
                self.assertAlmostEqual(r["min_voltage_to_win_V"], 2.321, places=3)
            elif r["panel"].startswith("Li_") and r["cycle"] >= 300:
                self.assertGreater(r["test_lo"] / 1.005, r["control_hi"])
        for r in self.tables["retention.csv"]:
            contained = r["ratio_lo"] <= r["reported_pct"] <= r["ratio_hi"]
            self.assertEqual(contained, r["panel"] == "Li_9a")

    def test_floating_and_gas(self):
        holds = self.tables["holds.csv"]
        self.assertAlmostEqual(sum(r["gap_uAh"] for r in holds), 458.3681, places=4)
        for r in holds:
            self.assertGreater(r["gap_lo_uAh"], 90)
            self.assertAlmostEqual(r["gap_uAh"], 19 * (r["control_uA"] - r["CBP_uA"]))
        self.assertAlmostEqual(v.integrate([(0, 0), (1, 1), (3, 3)], .25, 2.4), (2.4**2-.25**2)/2)
        gas = self.tables["co2.csv"]
        for control, test in zip(gas[:4], gas[4:]):
            self.assertGreater(control["CO2_nmol"], 10 * test["CO2_nmol"])
            self.assertEqual(control["CO2_low"] > test["CO2_high"], control["mode"] == "hours")
        self.assertEqual(gas[4]["missing_columns"], 2)

    @unittest.skipUnless(os.getenv("F19_SOURCE"), "set F19_SOURCE to a SHA-checked cache for full extraction")
    def test_source_images(self):
        import extract
        for name, rows in extract.digitize(Path(os.environ["F19_SOURCE"])).items():
            self.assertEqual((v.HERE / name).read_text(), v.encode(rows), name)


if __name__ == "__main__":
    unittest.main()
