#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Suíte do motor DEUS-Freeze RF v3.3 (causalidade, warmup, parcial, taper).

Cobre o que as suites de poll/gráficos mockavam sem testar: a matemática.
Offline: usa os CSVs de data/fred do pacote (snapshot) ou, na falta, pula.
Roda: python3 -m unittest test_deus_freeze_rf -v
"""
import os as _os, tempfile as _tf
_os.environ.setdefault("GOLDWIDGET_STATE_DIR",
                       _tf.mkdtemp(prefix="gw-test-state-"))
import os
import shutil
import unittest
import warnings

warnings.filterwarnings("ignore")

import gold_widget as gw
import deus_freeze_rf as M

_PKG_FRED = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "data", "fred")
_HAS_PKG = all(os.path.exists(os.path.join(_PKG_FRED, f))
               for f in ("vix.csv", "dgs10.csv", "nco.csv"))


def _copy_pkg():
    d = _tf.mkdtemp(prefix="deus-fred-")
    for f in os.listdir(_PKG_FRED):
        shutil.copyfile(os.path.join(_PKG_FRED, f), os.path.join(d, f))
    return d


class TestCausalidade(unittest.TestCase):
    def test_anchor_step_nao_vaza_futuro(self):
        import datetime as dt
        a = [("2020-01", 10), ("2020-04", 70)]
        s = M.anchor_series(a, dt.datetime(2020, 1, 1), dt.datetime(2020, 6, 1))
        self.assertEqual(s["2020-02"], 10)   # interpolação antiga daria 40+
        self.assertEqual(s["2020-03"], 10)
        self.assertEqual(s["2020-04"], 70)

    def test_expanding_norm_causal(self):
        raw = {f"20{y:02d}-{m:02d}": float(y * 12 + m)
               for y in range(10, 20) for m in range(1, 13)}
        full = M.expanding_norm(raw)
        trunc = M.expanding_norm({k: v for k, v in raw.items()
                                  if k <= "2015-06"})
        for k in trunc:
            self.assertAlmostEqual(full[k], trunc[k], places=9)

    def test_quarterly_lag_publicacao(self):
        import datetime as dt
        q = {"2009-10-01": 3.14}
        s0 = M.quarterly_ffill_monthly(q, dt.datetime(2009, 10, 1),
                                       dt.datetime(2010, 6, 1), lag_months=0)
        s4 = M.quarterly_ffill_monthly(q, dt.datetime(2009, 10, 1),
                                       dt.datetime(2010, 6, 1), lag_months=4)
        self.assertEqual(s0["2009-10"], 3.14)
        self.assertNotIn("2009-10", s4)
        self.assertEqual(s4["2010-02"], 3.14)

    def test_freeze_taper_sem_cliff_e_sinal_projecao(self):
        seq = ["2026-10", "2026-11", "2026-12", "2027-01", "2027-02",
               "2027-03", "2027-04", "2027-05", "2027-06", "2027-07"]
        vals = [M.freeze_level(m, M.FREEZE_PERIODS) for m in seq]
        for a, b in zip(vals, vals[1:]):
            self.assertLessEqual(abs(a - b), 0.11)
        self.assertFalse(M.freeze_is_projection("2026-10"))
        self.assertTrue(M.freeze_is_projection("2026-11"))


@unittest.skipUnless(_HAS_PKG, "snapshot data/fred incompleto")
class TestComputeFromDir(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = _copy_pkg()
        cls.r = M.compute_from_dir(cls.dir)

    def test_warmup_fora_da_leitura(self):
        self.assertGreaterEqual(self.r["months"][0], "2008-01")
        self.assertNotIn("2006-06", self.r["idx"])

    def test_mes_oficial_completo(self):
        last = self.r["months"][-1]
        self.assertGreaterEqual(self.r["counts"].get(last, 0),
                                M.COMPLETE_MIN_OBS)
        if self.r["partial_tail"]:
            self.assertNotIn(self.r["partial_tail"], self.r["idx"])

    def test_backtest_causal_7_de_7(self):
        idx, now = self.r["idx"], self.r["months"][-1]
        self.assertGreater(idx["2008-03"], 60)
        self.assertGreater(idx["2008-09"], 80)
        self.assertGreater(idx["2008-12"], 80)
        self.assertLess(idx["2020-02"], 60)
        self.assertGreater(idx["2020-03"], 60)
        self.assertLess(idx["2020-07"], 60)
        self.assertTrue(30 <= idx[now] < 60)

    def test_decomposicao_reconcilia(self):
        now = self.r["months"][-1]
        soma = (M.W_MKT * self.r["n_mkt"][now]
                + M.W_SLOOS * self.r["n_sloos"][now]
                + M.W_SOLV * self.r["n_solv"][now]
                + M.W_FREEZE * self.r["n_freeze"][now])
        self.assertAlmostEqual(soma, self.r["idx"][now], places=6)


class TestIntegracaoWidget(unittest.TestCase):
    def test_csv_ok_rejeita_html(self):
        bom = b"observation_date,VIXCLS\n" + b"2026-01-01,20.0\n" * 20
        html = b"<!DOCTYPE html><html>FRED error</html>\n" * 20
        self.assertTrue(gw._deus_csv_ok(bom, "VIXCLS"))
        self.assertFalse(gw._deus_csv_ok(html, "VIXCLS"))
        self.assertFalse(gw._deus_csv_ok(bom, "DRTSCILM"))

    @unittest.skipUnless(_HAS_PKG, "snapshot data/fred incompleto")
    def test_sem_opcionais_nao_levanta_systemexit(self):
        d = _copy_pkg()
        for f in ("oas.csv", "ted.csv"):
            p = os.path.join(d, f)
            if os.path.exists(p):
                os.remove(p)
        try:
            months, idx = gw._deus_compute(d)[:2]
        except SystemExit:
            self.fail("SystemExit escapou de _deus_compute (era o bug v3.2)")
        self.assertTrue(months and idx)

    @unittest.skipUnless(_HAS_PKG, "snapshot data/fred incompleto")
    def test_obrigatorio_faltando_vira_runtimeerror(self):
        d = _copy_pkg()
        os.remove(os.path.join(d, "vix.csv"))
        with self.assertRaises(RuntimeError):
            gw._deus_compute(d)

    @unittest.skipUnless(_HAS_PKG, "snapshot data/fred incompleto")
    def test_hist_deus_janela_em_meses(self):
        orig = gw._deus_ensure_fred
        gw._deus_ensure_fred = lambda: _copy_pkg()
        try:
            pts90, _ = gw._hist_deus(90)
            pts1, _ = gw._hist_deus(1)
            pts365, _ = gw._hist_deus(365)
        finally:
            gw._deus_ensure_fred = orig
        self.assertLessEqual(len(pts90), 4)          # ~3 meses, não 90
        self.assertEqual(len(pts1), 2)
        self.assertLessEqual(len(pts365), 13)        # ~12 meses
        self.assertGreaterEqual(pts365[0][0], "2008-01-01")  # sem warmup


if __name__ == "__main__":
    unittest.main(verbosity=2)
