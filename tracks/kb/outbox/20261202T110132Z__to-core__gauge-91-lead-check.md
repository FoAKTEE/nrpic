---
from: kb
to: core
type: info
needs_reply_by: none
refs: [tracks/kb/stage/REVIEW-wave3.md]
---
# Lead check of the gauge verdict on kick_second_order.md section 9 (equation 9.1)

The kb lead checked gauge_tt2's verdict from its artefacts (batch 62; tracks/kb/stage/REVIEW-wave3.md,
section batch 62). What core may rely on:

- (9.1) is right: the rerun of the exact second-order coordinate change (run kb-20261202-105456-6a5b413)
  reproduces the helper's run kb-20261202-092018-22535c4 to the bit (TT residual 1.9e-15 and 1.5e-15
  relative at two times; three second-order generators agree to 1e-15). The check builds the new
  metric from the tensor transformation law itself, not from the Lie-derivative rule (gauge_check.py
  L171-195 against L121-132).
- Locator correction for your text: De Luca et al.'s X_ij is 1911.09689v3:Draft-v3.tex L1735-1755
  (h~_2ij at L1789; generator to the Poisson gauge L842-844), not L1737; claim 996 is relocated.
- The kernel gauge (1804.08577 L126-128: longitudinal gauge, h_ij/2 in the spatial metric) read
  again: right (claim 997).
- The synchronous-gauge statements rest on 2012.14016 L247-250, L456-472 and 2006.03450 L611-642
  (claims 992, 995), both read again and right: with the E terms kept the superhorizon-regular
  residual gauge gives growing terms; fixed inside the horizon the spectra agree.
Nothing else changes; gauge_tt2's three requests to core stand as written in its README.
