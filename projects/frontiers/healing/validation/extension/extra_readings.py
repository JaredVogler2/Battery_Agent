"""Small conditional checks on late output and signal timing."""


def nmr(pdf):
    import fitz
    import numpy as np
    from PIL import Image
    from io import BytesIO
    yield ("figure", "charge_C", "band", "x_lo", "x_hi_excluded", "y0",
           "pixels_per_1e11", "plated_row", "ring_top_plus5", "electrolyte_row",
           "disordered_row")
    with fitz.open(pdf) as f:
        for n, rate, origin, delta, a, b in [
                (99, 1, 402, 91, 353, 418), (102, 3, 417, 92.5, 347, 416)]:
            image = Image.open(BytesIO(f.extract_image(n)["image"]))
            pixels = np.asarray(image.convert("RGB"), dtype=int)[900:1500, :750]
            r,g,z = pixels.transpose(2,0,1)
            grey = (np.ptp(pixels, axis=2) < 18) & (r > 25) & (r < 180)
            blue = (z > r+60) & (z > g+50)
            green = (g > r+20) & (g > z+20) & (g < 120) & (r < 75)
            for label, x1, x2 in [("CV", 226, 239), ("early_OCV", a+7, a+17),
                                  ("late_OCV", b-17, b-7), ("post", 530, 555)]:
                def center(mask, ya, yb):
                    return float(np.median(np.where(mask[ya:yb,x1:x2])[0])+ya)
                # Alternate reading of upper edge + approximate marker radius.
                tops = [np.flatnonzero(grey[345:origin-10, x]) for x in range(x1, x2)]
                edge = float(np.median([v[0]+345 for v in tops if len(v)])+5)
                yield ("S11c" if rate == 1 else "S12c", rate, label, x1, x2, origin, delta,
                       center(grey,345,origin-10), edge, center(blue,180,310),
                       center(green,75,270) if label != "post" else "")


def late(ji):
    import numpy as np
    yield ("x", "row", "capacity_mAh_cm2")
    r, g, b = ji[800:1290, :820].transpose(2,0,1)
    red = (r > g+50) & (r > b+50)
    for x in (79, 182, 390, 710, 725, 730):
        y = float(np.median(np.where(red[195:318, x-2:x+3])[0])+195)
        yield (x, y, (414-y)*6/276)
