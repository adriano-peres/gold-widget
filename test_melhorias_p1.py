#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Testes das melhorias P0/P1/P2 (2026-12-08):
rotação do log, poll paralelo com deadline, helper de seção,
código morto removido, changelog fora do docstring e locks."""
import os
import shutil
import tempfile
import threading
import time
import unittest
from datetime import datetime, timezone
from unittest.mock import MagicMock, patch

import os as _os, tempfile as _tf
_os.environ.setdefault("GOLDWIDGET_STATE_DIR",
                       _tf.mkdtemp(prefix="gw-test-state-"))
import gold_widget as gw


def _today():
    return datetime.now(timezone.utc).date().isoformat()


def _mk_widget():
    w = gw.GoldWidget.__new__(gw.GoldWidget)
    w.last = {}
    w._hist_log = {}
    w.baseline = {"day": _today(), "paxg_open": 4000.0,
                  "paxg_week_open": 3900.0, "fx_day_pct": 0.5,
                  "fx_week_pct": 1.0}
    w.root = MagicMock()
    w.root.after = lambda ms, fn, *a: None
    w.stop = threading.Event()
    return w


_FETCHERS = ("fetch_copper", "fetch_cu_shfe", "fetch_us_fuel", "fetch_cds_br",
             "fetch_nvda_cds", "fetch_yield_br", "fetch_us_yield",
             "fetch_ho_future", "fetch_urals", "fetch_brent", "fetch_sc",
             "fetch_murban", "fetch_urea_me", "fetch_urea_br", "fetch_sulfur",
             "fetch_crb", "fetch_deus", "fetch_usdtbrl")


def _base_patches(overrides=None):
    """Patchers: spot/FX ok, save desligado, fetchers instantâneos."""
    patches = []

    def fx_patch(last):
        last["fx"] = {"usdbrl": 5.0, "ts": time.time()}
    patches.append(patch.object(gw, "collect_china", side_effect=fx_patch))
    patches.append(patch.object(
        gw, "try_fetch",
        return_value=({"price": 4100.0, "bid": 4099.0, "ask": 4101.0}, None)))
    patches.append(patch.object(gw, "save_cache"))
    patches.append(patch.object(gw, "save_hist_log"))
    patches.append(patch.object(gw, "fetch_goldprice_org",
                                side_effect=RuntimeError("off")))
    overrides = overrides or {}
    for name in _FETCHERS:
        fake = overrides.get(name)
        if fake is None:
            if name in ("fetch_usdtbrl",):
                fake = lambda: {"rate": 5.3, "ts": time.time()}
            elif name == "fetch_deus":
                fake = lambda: {"value": 12.0, "ts": time.time()}
            elif name in ("fetch_yield_br", "fetch_us_yield"):
                fake = lambda _sel=None: {}
            elif name in ("fetch_cu_shfe", "fetch_sc", "fetch_sulfur"):
                fake = lambda _fx=None: {"price": 2.0, "ts": time.time()}
            else:
                fake = lambda: {"price": 1.0, "ts": time.time()}
        patches.append(patch.object(gw, name, side_effect=fake))
    return patches


class _Ctx:
    def __init__(self, patches):
        self.patches = patches

    def __enter__(self):
        for p in self.patches:
            p.start()
        return self

    def __exit__(self, *a):
        for p in self.patches:
            p.stop()


class TestRotacaoLog(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="gwlog-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        gw._RETRY.clear()
        gw._SRC_RETRY.clear()

    def test_rotaciona_mantendo_1_e_2(self):
        log_file = os.path.join(self.tmp, "widget.log")
        with patch.object(gw, "STATE_DIR", self.tmp), \
                patch.object(gw, "LOG_FILE", log_file), \
                patch.object(gw, "LOG_MAX_BYTES", 200):
            with open(log_file, "w") as f:
                f.write("x" * 250)
            gw.log("primeiro")
            self.assertTrue(os.path.exists(log_file + ".1"))
            self.assertGreaterEqual(os.path.getsize(log_file + ".1"), 250)
            with open(log_file) as f:
                self.assertIn("primeiro", f.read())
            with open(log_file, "a") as f:        # cresce por append (como em produção)
                f.write("y" * 250)
            gw.log("segundo")
            self.assertTrue(os.path.exists(log_file + ".1"))
            with open(log_file + ".1") as f:      # backup mais novo: tem "primeiro"
                self.assertIn("primeiro", f.read())
            with open(log_file, "a") as f:
                f.write("z" * 250)
            gw.log("terceiro")
            self.assertTrue(os.path.exists(log_file + ".2"))
            with open(log_file + ".2") as f:      # backup antigo: "primeiro"
                self.assertIn("primeiro", f.read())
            with open(log_file + ".1") as f:      # backup novo: "segundo"
                self.assertIn("segundo", f.read())


class TestPollParalelo(unittest.TestCase):
    def setUp(self):
        gw._RETRY.clear()
        gw._SRC_RETRY.clear()

    def test_secoes_rodam_em_paralelo(self):
        barreira = threading.Barrier(2, timeout=10)

        def com_barreira(valor):
            def fake(*a, **k):
                barreira.wait()   # só passa se as duas buscas coexistirem
                return {"price": valor, "ts": time.time()}
            return fake

        w = _mk_widget()
        with _Ctx(_base_patches({"fetch_copper": com_barreira(7.0),
                                 "fetch_brent": com_barreira(9.0)})):
            w._poll_once_impl()
        self.assertEqual(w.last["copper"]["price"], 7.0)
        self.assertEqual(w.last["brent"]["price"], 9.0)

    def test_deadline_nao_trava_o_ciclo(self):
        def lenta(*a, **k):
            time.sleep(3.0)
            return {"price": 3.0, "ts": time.time()}

        w = _mk_widget()
        logs = []
        with _Ctx(_base_patches({"fetch_copper": lenta})), \
                patch.object(gw, "POLL_DEADLINE", 0.3), \
                patch.object(gw, "log", side_effect=lambda m: logs.append(m)):
            t0 = time.time()
            w._poll_once_impl()
            dt = time.time() - t0
        self.assertLess(dt, 2.0)
        self.assertTrue(any("deadline" in m for m in logs), logs)
        self.assertEqual(w.last["brent"]["price"], 1.0)

    def test_falha_isolada_mantem_cache_e_cooldown(self):
        def quebra(*a, **k):
            raise RuntimeError("fonte morta")

        w = _mk_widget()
        w.last["copper"] = {"price": 5.0, "ts": time.time() - 10000}
        with _Ctx(_base_patches({"fetch_copper": quebra})):
            w._poll_once_impl()
        self.assertEqual(w.last["copper"]["price"], 5.0)
        self.assertIn("copper", gw._RETRY)


class TestPollSimpleSection(unittest.TestCase):
    def setUp(self):
        gw._RETRY.clear()
        gw._SRC_RETRY.clear()

    def test_poda_vencido_sem_busca(self):
        last = {"k": {"price": 1.0, "ts": time.time() - 99999}}
        gw._poll_simple_section(
            last, "k", "k", 10 ** 9, 100, "rótulo", "venceu",
            lambda: {"price": 2.0, "ts": time.time()})
        self.assertNotIn("k", last)

    def test_busca_ok_substitui(self):
        last = {}
        gw._poll_simple_section(
            last, "k", "k", 60, 1000, "rótulo", "venceu",
            lambda: {"price": 2.0, "ts": time.time()})
        self.assertEqual(last["k"]["price"], 2.0)
        self.assertNotIn("k", gw._RETRY)


class TestFaxina(unittest.TestCase):
    def test_sem_codigo_morto_gc_nem_stubs(self):
        self.assertFalse(hasattr(gw, "fetch_gc_future"))
        self.assertFalse(hasattr(gw, "fetch_gc_yahoo_q1"))
        self.assertFalse(hasattr(gw.GoldWidget, "_render_fut"))
        self.assertFalse(hasattr(gw.GoldWidget, "_render_china"))

    def test_changelog_fora_do_docstring(self):
        self.assertLess(len(gw.__doc__ or ""), 600)
        caminho = os.path.join(os.path.dirname(os.path.abspath(gw.__file__)),
                               "CHANGELOG.md")
        self.assertTrue(os.path.exists(caminho))
        with open(caminho, encoding="utf-8") as f:
            texto = f.read()
        self.assertIn("v8.7", texto)
        self.assertIn("v5.2", texto)


class TestConcorrenciaCooldown(unittest.TestCase):
    def setUp(self):
        gw._RETRY.clear()
        gw._SRC_RETRY.clear()

    def test_martelada_de_threads_sem_erro(self):
        erros = []

        def martela(n):
            try:
                for _ in range(200):
                    gw._due("x", None, 60)
                    gw._cooldown("x", 60, "429")
                    gw._cooldown_clear("x")
                    gw._src_due("y")
                    gw._src_cooldown("y", 60)
                    gw._src_clear("y")
            except Exception as e:      # pragma: no cover
                erros.append(e)

        threads = [threading.Thread(target=martela, args=(i,))
                   for i in range(8)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=30)
        self.assertEqual(erros, [])


class TestSaveCacheRoundtrip(unittest.TestCase):
    def test_salva_e_rele(self):
        tmp = tempfile.mkdtemp(prefix="gwcache-")
        self.addCleanup(shutil.rmtree, tmp, True)
        cache = os.path.join(tmp, "last_price.json")
        dados = {"usd_price": 4100.0, "br_yield": {"curve": {"2030": {"yield": 13.5}}}}
        with patch.object(gw, "STATE_DIR", tmp), \
                patch.object(gw, "CACHE_FILE", cache):
            gw.save_cache(dados)
            self.assertEqual(gw.load_cache(), dados)


if __name__ == "__main__":
    unittest.main(verbosity=2)
