"""Offline counterpart to the original Evidently report. Preserve the two original HTML reports."""

import json

from scipy.stats import chisquare, ks_2samp


def compare(reference, current, folder):
    if current.empty:
        raise ValueError("No predictions in this window")
    folder.mkdir(exist_ok=True)
    results = {}
    for col in ("text_length", "word_count", "confidence"):
        results[col] = float(ks_2samp(reference[col], current[col]).pvalue)
    expected = reference.queue.value_counts(normalize=True)
    observed = current.queue.value_counts()
    if set(observed.index) - set(expected.index):
        results["queue"] = 0.0
    else:
        results["queue"] = float(chisquare(observed.reindex(expected.index, fill_value=0),
                                            expected * len(current)).pvalue)
    count = sum(p < 0.05 for p in results.values())
    stats = {"source": "SciPy", "n_reference": len(reference), "n_current": len(current),
             "p_values": results, "drift_count": count, "alert": count >= 2}
    print(json.dumps(stats, indent=2))
    (folder / "drift.json").write_text(json.dumps(stats, indent=2))
    rows = "".join(f"<tr><td>{col}</td><td>{p:.5g}</td><td>{'Drift' if p < .05 else 'Stable'}</td></tr>"
                   for col, p in results.items())
    (folder / "drift.html").write_text(
        '<!doctype html><meta charset=utf-8><title>Local drift check</title>'
        '<style>body{font:18px system-ui;max-width:45rem;margin:5rem auto;color:#123e38}td,th{padding:14px;'
        'text-align:left;border-bottom:1px solid #cededc}table{width:100%}</style>'
        f'<p>TicketRouter / SciPy</p><h1>{count} of 4 features shifted</h1>'
        f'<p>{len(current)} predictions compared with {len(reference)} reference tickets.</p>'
        f'<table><tr><th>Feature</th><th>p-value</th><th>Result</th></tr>{rows}</table>'
        '<p>Two-sample KS for numeric features and chi-square for queues. Investigate at least two p-values below '
        '0.05. Check fresh labels before retraining.</p>', encoding="utf-8")
    return count
