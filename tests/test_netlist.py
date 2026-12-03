"""Unit tests for shared.layout.netlist parsers."""

from __future__ import annotations

import tempfile
import unittest
import uuid
from pathlib import Path

from shared.layout.netlist import parse_netlist, parse_schematic_unit1_uuids, parse_sexpr

REPO_ROOT = Path(__file__).resolve().parents[1]


class TestParseSexpr(unittest.TestCase):
    def test_nested_lists_and_escaped_strings(self) -> None:
        raw = '(export (version "E") (note "line1\\n\\"quoted\\"\\\\end"))'
        parsed = parse_sexpr(raw)
        self.assertEqual(parsed[0], "export")
        self.assertEqual(parsed[1], ["version", "E"])
        self.assertEqual(parsed[2], ["note", 'line1\n"quoted"\\end'])

    def test_minimal_synthetic_netlist(self) -> None:
        net_text = """(export (version "E")
          (components
            (comp (ref "R1") (value "10k") (footprint "Resistor_SMD:R_0603")
              (fields (field (name "LCSC") "C25804"))
              (tstamp "11111111-1111-1111-1111-111111111111"))
            (comp (ref "TP1") (value "SIG") (footprint "TestPoint:TP_1mm")
              (property (name "dnp") (value "yes"))
              (tstamp "22222222-2222-2222-2222-222222222222"))
          )
          (nets
            (net (code "1") (name "GND")
              (node (ref "R1") (pin "2"))
              (node (ref "TP1") (pin "1")))
          )
        )"""
        with tempfile.TemporaryDirectory() as tmp:
            net_path = Path(tmp) / "test.net"
            net_path.write_text(net_text, encoding="utf-8")
            comps, nets = parse_netlist(net_path, dnp_prefixes=("TP",))

        self.assertEqual(set(comps.keys()), {"R1", "TP1"})
        self.assertEqual(comps["R1"]["value"], "10k")
        self.assertEqual(comps["R1"]["fields"]["LCSC"], "C25804")
        self.assertFalse(comps["R1"]["dnp"])
        self.assertTrue(comps["TP1"]["dnp"])
        self.assertEqual(len(nets), 1)
        self.assertEqual(nets[0]["name"], "GND")
        self.assertEqual(nets[0]["nodes"], [("R1", "2"), ("TP1", "1")])

    def test_missing_sections_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bad_path = Path(tmp) / "bad.net"
            bad_path.write_text('(export (version "E"))', encoding="utf-8")
            with self.assertRaises(ValueError):
                parse_netlist(bad_path)

    def test_kick_drum_real_netlist_and_schematic_uuids(self) -> None:
        net_path = REPO_ROOT / "modules" / "kick-drum" / "kicad" / "kick_drum.net"
        sch_path = REPO_ROOT / "modules" / "kick-drum" / "kicad" / "kick_drum.kicad_sch"

        comps, nets = parse_netlist(net_path, dnp_prefixes=("TP",))
        self.assertGreater(len(comps), 80)
        self.assertIn("U1", comps)
        self.assertTrue(comps["TP1"]["dnp"])
        self.assertTrue(any(n["name"] == "GND" for n in nets))

        uuids = parse_schematic_unit1_uuids(sch_path)
        self.assertIn("U1", uuids)
        uuid.UUID(uuids["U1"])


if __name__ == "__main__":
    unittest.main()
