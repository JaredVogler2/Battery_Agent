"""Transparent lexical rules for triage. No prediction of relevance or legal status."""
import re

MAP = str.maketrans("₀₁₂₃₄₅₆₇₈₉‐‑–−-", "0123456789     ")


def normalized(s):
    return " ".join(s.translate(MAP).lower().split())


def has(t, *words):
    return any(w in t for w in words)


def rules(title, claims):
    """Independent rules, document level. Matches can span different claims."""
    t = normalized(title or "")
    s = t + " " + normalized(claims or "")
    battery = has(s, "batter", "storage cell", "secondary cell", "electrochemical cell",
                  "lithium ion", "cell voltage", "power storage", "energy storage",
                  "electric accumulator", "anode", "cathod", "positive electrode",
                  "negative electrode", "electrolyte")
    # F16. Look for adjacent mechanisms even if sensors or cell currents differ.
    if battery and has(s, "self discharg", "selfdischarg", "internal short", "micro short",
                       "soft short", "minute short", "microshort", "leakage current",
                       "short circuit resistance"):
        if has(s, "coulomb", "ampere hour", "charge amount", "discharge amount", "electricity quantity",
               "current integral", "capacity difference", "capacity loss", "charge capacity",
               "accumulated current", "current integration", "integrated current"):
            yield "F16.balance"
        if has(s, "relaxation", "rest period", "standing time", "rest time", "constant voltage",
               "taper current", "pulse current", "voltage gradient", "voltage change rate"):
            yield "F16.voltage"
        if has(t, "micro short", "microshort", "self discharg", "internal short", "soft short"):
            yield "F16.title"
    # F17. Allow subscripts stripped by publishers or separated by whitespace.
    if battery and has(s, "silicon", "silicid", "lixsi", "li21si", "li15si", "li17si", "sio",
                       "li si", "li 21", "li 15", "li 17", "prelith", "pre lith"):
        pre = has(s, "prelith", "pre lith", "predop", "pre dop", "precharg", "pre charg",
                  "preinsert", "pre insert", "lithiated silicon", "lithium silicide",
                  "lithium silicon", "silicon lithium", "li si alloy", "li x si")
        alloy = bool(re.search(r"\bli *(?:15|17|21|22) *si *(?:4|5)\b", s))
        if alloy or has(t, "lithium silicide", "lithium silicon alloy", "silicon lithium alloy"):
            yield "F17.silicide"
        if pre or alloy:
            if has(s, "capacity ratio", "n/p", "negative to positive", "lithiation capacity",
                   "initial irreversible capacity", "reversible capacity", "remaining capacity",
                   "irreversible capacity loss", "half cell", "halfcell", "initial efficiency"):
                yield "F17.inventory"
            if (has(s, "first layer", "overlayer", "coating layer", "layer on", "surface layer",
                    "buffer layer", "interlayer", "gradient", "two layer", "bilayer", "second layer")
                    and has(s, "all solid", "solid electrolyte", "solid state")
                    and has(s, "silicon", "silicide", "lixsi", "si alloy")):
                yield "F17.layer"
            if has(s, "local capacity", "area ratio", "areal capacity", "portion of the anode",
                   "portion of the negative electrode", "different regions", "per unit area"):
                yield "F17.spatial"
        if has(t, "prelith", "pre lith", "predop", "pre dop") and has(t, "silicon", "method", "apparatus"):
            yield "F17.title"
    # F18. Probe electrolyte switching, isotope methods & the chemistry.
    if battery:
        if has(s, "magnesium ion", "magnesium battery", "magnesium secondary", "magnesium metal",
               "magnesium anode", "calcium ion", "calcium battery", "magnesium chloride",
               "magnesium halide", "multivalent ion", "divalent ion", "mgcl", "mg cl"):
            if has(s, "intercalat", "insert", "layered structure", "titanium disulfide",
                   "vanadium oxide", "pillared", "chevrel") and has(s, "electrolyt", "battery"):
                yield "F18.host"
        if has(s, "electrolyt", "intercalat", "batter") and has(s, "tracer", "isotop"):
            if has(s, "diffusion", "mass spectrom", "exchange", "isotopically labeled", "ion transport",
                   "secondary ion mass", "isotope ratio", "isotopic ratio"):
                yield "F18.tracer"
        if has(s, "electrolyte reservoir", "electrolyte tank", "electrolyte storage",
               "reservoir of electrolyte", "second electrolyte", "fluid reservoir"):
            if has(s, "test cell", "switching valve", "calibration", "test fixture", "operando",
                   "sample chamber", "isotope", "selectively connect", "replacing the electrolyte",
                   "measuring cell", "monitoring cell", "flow switching"):
                yield "F18.switch"
        if has(t, "magnesium", "calcium", "multivalent") and has(t, "batter", "electrochemical cell"):
            yield "F18.title"
    # F19. Keep a chemistry route and a coverage / particle size route.
    if battery and has(s, "cathode", "positive electrode", "lithium rich", "lithium excess",
                       "layered oxide", "lithium zirconate"):
        phosphate = has(s, "phosphate", "phosphoric", "alpo4", "alpo 4", "po4", "po 4", "phosphorus")
        rich = has(s, "li rich", "lithium rich", "lithium excess", "excess lithium", "li excess",
                   "oxygen redox", "manganese rich", "li2mno3", "li 2 mno 3", "anion redox")
        zr = has(s, "zircon", " zr", "lizr", "li2zro")
        coat = has(s, "coating", "coated", "surface layer", "surface treatment", "shell")
        if rich and (zr or phosphate or coat):
            yield "F19.rich"
        if phosphate and zr and coat and has(s, "specific surface area", "primary particle",
                                             "secondary particle", "surface area per", "bet surface"):
            yield "F19.surface"
        if has(s, "lithium zirconate", "li2zro3", "li 2 zro 3", "li 2 zr o 3"):
            yield "F19.zirconate"
        if (has(s, "bis(oxalato)borate", "bis(oxalate)borate", "libob", "li bob")
                and has(s, "oxalato)phosph", "lifod", "lidfop", "difluorobis", "oxalatophosph")):
            yield "F19.salts"
    # F20. Look for measurement and material alternatives separately.
    if battery:
        if has(s, "recovery", "recoverable", "relaxation", "rest period", "rest time",
               "resting time", "idle time", "relax time") and has(s, "discharge"):
            if has(s, "different discharge", "second discharge rate", "second discharge current",
                   "second discharging current", "diffusion model", "available charge",
                   "recovered capacity", "recoverable capacity", "capacity recovery", "recovery effect",
                   "kinetic battery", "recovery characteristic", "recovery time"):
                yield "F20.rate"
        if has(s, "electrolyt", "separator") and has(s, "thermo responsive", "thermoresponsive",
            "thermosensitive", "temperature responsive", "thermo reversible", "thermoreversible",
            "lower critical solution", "upper critical solution", "reversible shutdown",
            "reversible thermal", "thermal shutdown", "thermal shut down"):
            yield "F20.thermal"
        if has(s, "end time", "target time", "same time point", "common time", "reference time",
               "fixed time", "predetermined time point") and has(s, "discharge capacity", "discharge rate",
               "remaining discharge", "available capacity") and has(s, "test", "estimat", "determin") and (
                has(s, "first current", "second rate", "second current", "different current",
                    "multiple current", "recovery time", "recoverable", "relaxation")):
            yield "F20.clock"
    # Follow-up after the first pass. Also include adjacent techniques below.
    if battery:
        if ("silicon" in s or "lithiation" in s) and has(s, "crystalline silicon", "si(111)",
                "si (111)", "silicon (111)", "si 111", "silicon crystal", "silicon peak",
                "amorphous silicon", "silicon phase", "silicon crystallite"):
            if has(s, "xrd", "x ray", "diffraction", "nmr", "raman", "magnetic resonance"):
                yield "F17.structure"
        if has(s, "silicon", "silicide") and has(s, "metallic lithium", "lithium metal",
                "lithium precipitation", "lithium deposition", "plated lithium", "lithium plating"):
            if has(s, "charge capacity", "half cell", "negative electrode capacity", "n/p",
                  "specific capacity", "areal capacity", "alloying capacity", "capacity ratio",
                  "deposition amount"):
                yield "F17.metal"
        if has(s, "internal short", "self discharg", "leakage current", "micro short"):
            if has(s, "integrating", "integral", "accumulated", "cumulative", "ampere hours",
                   "voltage time product", "coulomb", "time integration", "conductance", "shunt"):
                yield "F16.integral"
        if has(s, "available capacity", "discharge capacity", "capacity estimation") and has(
                s, "stopping time", "end time", "cutoff time", "cut off time", "completion time",
                "same time", "ending time", "discharge test") and has(s, "current value",
                "rest time", "discharging current", "discharge current", "current rate"):
            yield "F20.endpoint"
        if has(s, "residual electrolyte", "trapped electrolyte", "electrolyte residue",
                "residual salt", "remaining electrolyte") and has(s, "ion concentration", "quantif",
                "detecting", "measuring", "measurement", "chemical analysis"):
            yield "F18.residue"
        if has(s, "aluminum phosphate", "aluminium phosphate", "alpo4", "alpo 4") and has(
                s, "cathode", "positive electrode") and has(s, "particle size", "specific surface",
                "primary particles", "secondary particles", "aggregate"):
            yield "F19.alpo"
    # Power processing and diagnostic scheduling. The corpus gate still applies.
    if battery and has(s, "converter", "booster", "boost circuit", "voltage regulator",
                       "battery interface", "dc/dc", "dc dc", "power processing"):
        if has(s, "partial power", "differential power", "processed power", "fractional power",
               "partial energy", "voltage injection", "injected voltage", "series compensation",
               "supplemental voltage", "voltage supplementation", "additive voltage"):
            yield "F19.partial"
        if has(s, "bypass", "by pass", "pass through", "passthrough", "direct path") and (
                has(s, "boost", "step up", "stepup", "minimum input", "undervoltage")) and (
                has(s, "connected in series", "in series with", "series connected", "threshold voltage",
                    "voltage threshold", "minimum voltage", "reference voltage")):
            yield "F19.bypass"
        if has(s, "discharge energy", "discharged energy", "usable energy", "energy throughput",
               "available energy", "watt hour", "watt-hour", "delivered energy") and has(
                s, "efficiency", "integration", "integrating", "integral", "cumulative", "accumulat"):
            yield "F19.meter"
    if battery and has(s, "battery test", "test current", "current pulse", "discharge test",
                       "capacity measur", "discharge capacity", "pulse discharge", "discharge amount",
                       "measuring the capacity", "state of health") and has(s, "time interval",
                       "test time", "period of time", "start time", "delay time", "time period",
                       "rest time", "waiting time", "time point", "test duration"):
        if has(s, "adapt", "bisection", "binary search", "adjusting the duration", "iteratively",
               "convergence", "adjusting the time", "minimum error", "changing the duration",
               "adjusting the test", "previous measurement", "adjust the time", "measurement error",
               "adjusting the discharge current", "adjust the discharge current"):
            yield "F20.timing"
        if has(s, "diagnostic", "capacity", "degrad", "measur") and has(s, "rest period",
               "recovery", "relaxation", "rest time", "recovery time") and has(s,
               "duration of the", "first period", "second period", "multiple periods",
               "discharge duration", "first time", "predetermined duration"):
            yield "F20.test"
    if battery:
        # Subsequent study extensions. The first two gates still apply.
        if has(s, "x ray diffraction", "xray diffraction", "xrd", "synchrotron",
               "neutron diffraction", "diffraction peak", "lattice parameter") and (
                has(s, "in situ", "operando", "change in", "charged state", "discharged state")
                and has(s, "state of charge", "depth of discharge", "measuring", "charging process",
                        "rate of change", "analyzing", "test cell", "detecting", "determining")):
            yield "F18.diffraction"
        if has(s, "magnesium", "mgcl", "mg cl", "mg2+") and has(
                s, "titanium disulfide", "titanium disulphide", "tis2", "ti s 2",
                "magnesium chloride ion", "magnesium halide ion", "magnesium complex cation"):
            yield "F18.tis"
        if has(s, "lithium silicide", "lithium silicon", "lithium silicate", "lithiated silicon",
               "prelithiated silicon", "pre lithiated silicon", "prelithiated si", "silicon lithium",
               "li15si4", "li 15 si 4") and has(
                s, "surface of", "shell", "layer", "thickness", "coating", "film", "weight ratio"):
            yield "F17.shell"
        if has(s, "self discharge", "internal short", "leakage resistance", "soft short",
                "short circuit resistance") and has(s, "upper limit", "lower limit", "maximum value",
                "upper bound", "lower bound", "minimum value", "sliding window", "time window"):
            yield "F16.window"
        if has(s, "test system", "battery test", "test apparatus", "discharge test",
               "testing a battery", "battery diagnostic", "battery evaluation", "test device",
               "capacity test", "measuring capacity", "charge capacity", "measurement system",
               "degradation test") and has(s, "start time", "stop time", "test time", "testing time",
               "time stamp", "timestamp", "elapsed time", "time of discharge", "discharge time",
               "end time", "termination time") and has(s, "discharge rate", "discharge current",
               "discharging current", "test current", "current rate", "rest period", "recovery period"):
            yield "F20.timer"
        if has(s, "bisection", "binary search", "experiment design", "design of experiment",
               "optimal test", "test scheduling", "iterative search", "active learning",
               "error bound", "worst case", "minimax", "adaptive testing") and has(
                s, "capacity", "discharge", "charge amount", "state of health", "current test",
                "battery test", "recovery"):
            yield "F20.search"
