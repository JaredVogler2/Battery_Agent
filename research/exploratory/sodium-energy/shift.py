def original_labels(q,v,e,lag):
    """Sensitivity using 7e cycles 4 through 100 even without profile overlap."""
    data = []
    for j,name in enumerate(ARMS):
        averaged = {k:v[j][k+lag[j]] for k in WINDOW}
        published = {k:e[j][k+lag[j]] for k in WINDOW}
        capacities = {k:q[j][k] for k in WINDOW}
        boxes = display_boxes(averaged)
        result = compatibility(boxes)
        score = envelope(capacities,{k:capacities[k]*averaged[k] for k in WINDOW})
        test = envelope(capacities,published)
        data.append(dict(arm=name,voltage_misses=score['miss_indices'],
                         worst_excursion_pct=score['excursion_pct'],**result,
                         energy_lower_Wh_kg=test['direct']+test['missing_low'],
                         reported_Wh_kg=test['observed'],
                         energy_upper_Wh_kg=test['direct']+test['missing_high']))
    return data


def display_boxes(avg):
    return {k:tuple(D(2*round(v*100000)+d)/200000 for d in (-1,1)) for k,v in avg.items()}


