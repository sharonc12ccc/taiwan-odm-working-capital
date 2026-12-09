"""Verify bundled data, independently transcribed filing checks and both bridges."""
import numpy as np
from pandas.testing import assert_frame_equal
from analysis import load_metrics, load_sources

m = load_metrics()
idx = ["company", "year", "period"]
actual = m.set_index(idx)
assert actual.index.is_unique
assert set(actual.index) == {(c, y, p) for c in ("2317","3231","2382")
                             for p, first in (("FY",2023),("9M",2024))
                             for y in range(first, first+3)}
fields = ["revenue","cogs","inventory","ar","ap","ocf","capex"]
assert m[fields].notna().all().all()
s = load_sources()
assert not s.duplicated(idx+["code"]).any()
rebuilt = s.groupby(idx+["metric"]).raw_twd_thousands.sum().unstack()
rebuilt.capex *= -1
assert_frame_equal(actual[fields].sort_index(),rebuilt[fields].sort_index(),check_dtype=False,check_names=False)
# Consolidated primary statements, 4000 / AAAA / B02700. Parentheses are outflows.
checks = [
    ("2317",2025,"FY",8103104763,226852474,173763139),
    ("2317",2026,"9M",7661061739,-125723025,161725656),
    ("3231",2025,"FY",2186522636,-105809663,39615311),
    ("3231",2026,"9M",2890836071,-158497681,39295941),
    ("2382",2025,"FY",2123689447,-10364961,14757328),
    ("2382",2026,"9M",2961358288,68030533,32242634),
]
for c,y,p,*expected in checks:
    assert list(actual.loc[(c,y,p),["revenue","ocf","capex"]]) == expected
assert (m.days == np.where(m.period=="FY",365,273)+(m.year==2024)).all()
base = ((m.period=="FY") & (m.year==2023)) | ((m.period=="9M") & (m.year==2024))
diff = ["revenue_yoy","margin_change_pp",*m.filter(like="delta_").columns]
assert m.loc[base,diff].isna().all().all() and m.loc[~base,diff].notna().all().all()
np.testing.assert_allclose(m.delta_ccc,m.delta_dio+m.delta_dso-m.delta_dpo,atol=1e-10)
np.testing.assert_allclose(m.delta_fcf,m.delta_ocf-m.delta_capex,atol=0,rtol=0)
print(f"PASS: 18 unique records, {len(s)} filing lines, 6 filing spot checks, 12 CCC/FCF bridges.")
