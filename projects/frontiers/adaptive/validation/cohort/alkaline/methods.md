# Reading voltage against energy

[Study](README.md) · [Optional extractor](read.py) · [Bounds](balance.py) · [Checks](test_alkaline.py)

The numerical source is [Narayanaswamy et al., Fig. 9](https://eprints.lancs.ac.uk/id/eprint/79841/1/HH084_2016_TODAES_On_Battery_Recovery_Effect_in_Wireless_Sensor_Nodes.pdf), manuscript p. 15. Read Table II beside it independently. Use the plotted endpoints for the primary estimates. The endpoint and envelope files are our numerical summaries. The article, raw files and plotted paths are external.

## Geometry and uncertainty

The extractor checks the pinned PDF digest and uses PyMuPDF 1.26.6. In zero-based drawing order on page index 14, the bottom x-axis ticks at drawing indices 117 and 125 are at 0 and 1.6 Wh. The vertical axes 30, 80 and 135 run from 1.6 to 0.9 V. Trace groupings begin at 145 with stride 23. Each panel has seven black paths, seven blue, seven green and two red. Check color and monotone energy before combining them. Include vertices of vertical quads. Some curves recover upward at nearly unchanged energy at the end. Check the minimum voltage, retain the last reported energy and record both voltages.

Take 5 mWh bins, assigning both ends of every intersecting segment to each bin and rounding lower mV down and upper mV up. This covers the drawn lines even when the strokes include the idle part of a pulse. The longest step is 7.44 mWh rounded up. No exact voltage is inferred between original samples. The working assumption is that each loaded voltage lies within the visible span or the expanded envelope at that energy. Unseen fast oscillations or line simplification could violate this.

The three geometry cases aggregate these bins to widths of 5, 10 or 20 mWh. In the primary stress, expand each 5 mWh energy interval by ±1 mWh to choose all possibly relevant source bins. Widen the resulting voltage range by ±5 mV and allow the endpoint to move ±1 mWh. The broader stress uses 10 mWh bins and ±3 mWh, ±10 mV. In the table case take the union hull of the primary energy endpoints and the printed Table II values plus or minus half the last printed digit in Wh. This is a sensitivity to endpoint precision alone. For any bin extending beyond the plotted trace include the range 0.9–1.7 V as a stress convention. Voltage and energy scales could be wrong together. No allowances here are confidence bounds.

## Calculations

Let $V_-(E),V_+(E)$ be these voltage envelopes in V and $E_-,E_+$ the possible total energies in mWh. Charge in mAh obeys

$$
 \int_0^{E_-}\frac{dE}{V_+(E)}
 \le Q\le
 \int_0^{E_+}\frac{dE}{V_-(E)}.
$$

No charge is added during a pure voltage rebound at fixed energy. For the steady curve, write $E_c(q)$ for energy delivered through charge $q$, held at its terminal value thereafter. A conservative upper bound $E_c^+(q)$ uses high voltage up to the highest allowed endpoint. Its lower counterpart uses low voltage to the lowest allowed endpoint. Integrate piecewise and invert within the first bin reaching the desired charge. The steady energy supplied after the pulse curve's total charge $Q_p$ is

$$
 E_c-E_c(Q_p)\ge\max(0,E_c^- - E_c^+(Q_p^+)).
$$

Here the endpoint symbols without arguments are total energies. Divide the right side by the **largest** positive difference $E_c^+ - E_p^-$ when even the smallest difference is positive. This lower bound does not require correlations of unknown plot displacements. The last two columns of [tail.csv](tail.csv) bound $E_c(Q_p)-E_p$ including saturation. The mean-voltage columns use separate energy and total-charge bounds. Interval extrema need not be jointly attainable.

Steady end ages follow directly from energy divided by power. During periodic loading use $P=40/(1+r)$ mW for an idle-to-on ratio $r$ and subtract at most one idle period for a final partial cycle. A trace finishing strictly earlier yet higher in energy or charge than another requires at least half the difference in absolute departure from a common monotone trajectory. With independent symmetric *fractional* changes to the observed charges $q_1>q_2$, the inequality can be erased at $(q_1-q_2)/(q_1+q_2)$. We use the smallest earlier and largest later value. This is a sensitivity on reconstructed amounts, independent of elapsed time precision. [inversions.csv](inversions.csv) contains pairs where at least one variable gives a strict exclusion.

## Replay

~~~sh
python3 -B test_alkaline.py
python3 -B balance.py
python3 -B chart.py
ALKALINE_PDF=/path/to/manuscript.pdf python3 -B test_alkaline.py
~~~

Only the optional last command requires PyMuPDF. The [extractor](read.py) records the source SHA-256 and URL. Use read.py with the PDF path to check plotted summaries or include --write to regenerate. The calculation and chart scripts also accept --write. All reported decimals use ordinary floating point with much larger explicit reading allowances.
