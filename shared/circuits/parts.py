"""Verified JLCPCB/LCSC and KiCad 10 part builders for Konstruct-8 modules."""

from typing import NamedTuple

from skidl import Net, Part


class CatalogSpec(NamedTuple):
    """LCSC catalog metadata for a standard component value."""

    lcsc: str
    mpn: str
    manufacturer: str
    jlcpcb_class: str
    notes: str = ""


R_0603_CATALOG: dict[str, CatalogSpec] = {
    "47R": CatalogSpec("C23182", "0603WAF470JT5E", "UNI-ROYAL", "Basic"),
    "100R": CatalogSpec("C22775", "0603WAF1000T5E", "UNI-ROYAL", "Basic"),
    "220R": CatalogSpec("C22962", "0603WAF2200T5E", "UNI-ROYAL", "Basic"),
    "330R": CatalogSpec("C23138", "0603WAF3300T5E", "UNI-ROYAL", "Basic"),
    "470R": CatalogSpec("C23179", "0603WAF4700T5E", "UNI-ROYAL", "Basic"),
    "560R": CatalogSpec("C23204", "0603WAF5600T5E", "UNI-ROYAL", "Basic"),
    "680R": CatalogSpec("C23228", "0603WAF6800T5E", "UNI-ROYAL", "Basic"),
    "1k": CatalogSpec("C21190", "0603WAF1001T5E", "UNI-ROYAL", "Basic"),
    "2k": CatalogSpec("C22975", "0603WAF2001T5E", "UNI-ROYAL", "Basic"),
    "2.2k": CatalogSpec("C4190", "0603WAF2201T5E", "UNI-ROYAL", "Basic"),
    "3.3k": CatalogSpec("C22978", "0603WAF3301T5E", "UNI-ROYAL", "Basic"),
    "4.7k": CatalogSpec("C23162", "0603WAF4701T5E", "UNI-ROYAL", "Basic"),
    "10k": CatalogSpec("C25804", "0603WAF1002T5E", "UNI-ROYAL", "Basic"),
    "14k": CatalogSpec("C22803", "0603WAF1402T5E", "UNI-ROYAL", "Extended"),
    "15k": CatalogSpec("C22809", "0603WAF1502T5E", "UNI-ROYAL", "Basic"),
    "18k": CatalogSpec("C25810", "0603WAF1802T5E", "UNI-ROYAL", "Basic"),
    "20k": CatalogSpec("C4184", "0603WAF2002T5E", "UNI-ROYAL", "Basic"),
    "22k": CatalogSpec("C31850", "0603WAF2202T5E", "UNI-ROYAL", "Basic"),
    "27k": CatalogSpec("C22967", "0603WAF2702T5E", "UNI-ROYAL", "Basic"),
    "33k": CatalogSpec("C4216", "0603WAF3302T5E", "UNI-ROYAL", "Basic"),
    "39k": CatalogSpec("C23153", "0603WAF3902T5E", "UNI-ROYAL", "Basic"),
    "47k": CatalogSpec("C25819", "0603WAF4702T5E", "UNI-ROYAL", "Basic"),
    "51k": CatalogSpec("C23196", "0603WAF5102T5E", "UNI-ROYAL", "Basic"),
    "56k": CatalogSpec("C23206", "0603WAF5602T5E", "UNI-ROYAL", "Basic"),
    "68k": CatalogSpec("C23231", "0603WAF6802T5E", "UNI-ROYAL", "Basic"),
    "82k": CatalogSpec("C23254", "0603WAF8202T5E", "UNI-ROYAL", "Basic"),
    "100k": CatalogSpec("C25803", "0603WAF1003T5E", "UNI-ROYAL", "Basic"),
    "120k": CatalogSpec("C25808", "0603WAF1203T5E", "UNI-ROYAL", "Basic"),
    "200k": CatalogSpec("C25811", "0603WAF2003T5E", "UNI-ROYAL", "Basic"),
    "330k": CatalogSpec("C23137", "0603WAF3303T5E", "UNI-ROYAL", "Basic"),
    "470k": CatalogSpec("C23178", "0603WAF4703T5E", "UNI-ROYAL", "Basic"),
    "820k": CatalogSpec(
        "C141684",
        "RC0603FR-07820KL",
        "YAGEO",
        "Extended",
        "Alt: 0603WAF8203T5E (C23252)",
    ),
    "910k": CatalogSpec("C23263", "0603WAF9103T5E", "UNI-ROYAL", "Extended"),
    "1M": CatalogSpec("C22935", "0603WAF1004T5E", "UNI-ROYAL", "Basic"),
}

R_1206_CATALOG: dict[str, CatalogSpec] = {
    "10R": CatalogSpec("C17903", "1206W4F100JT5E", "UNI-ROYAL", "Basic", "0.25W sacrificial fuse"),
}

R_1206_05W_CATALOG: dict[str, CatalogSpec] = {
    "10R": CatalogSpec(
        "C874067",
        "SR1206JR-7W10RL",
        "YAGEO",
        "Extended",
        "0.5W surge-rated rail filter; Alt: HP06W2F100JT5E (C2759213)",
    ),
}

C_0603_X7R_CATALOG: dict[str, CatalogSpec] = {
    "10nF": CatalogSpec("C57112", "0603B103K500NT", "FH(Guangdong Fenghua)", "Basic"),
    "100nF": CatalogSpec("C14663", "CC0603KRX7R9BB104", "YAGEO", "Basic"),
}

C_0805_X7R_CATALOG: dict[str, CatalogSpec] = {
    "100nF": CatalogSpec("C49678", "CC0805KRX7R9BB104", "YAGEO", "Basic"),
    "330nF": CatalogSpec("C107132", "CC0805KKX7R9BB334", "YAGEO", "Extended"),
    "1uF": CatalogSpec("C91185", "CC0805KKX7R9BB105", "YAGEO", "Extended"),
}

C_0805_C0G_CATALOG: dict[str, CatalogSpec] = {
    "22pF": CatalogSpec("C105623", "CC0805JRNPO9BN220", "YAGEO", "Extended"),
    "100pF": CatalogSpec("C62768", "CC0805JRNPO9BN101", "YAGEO", "Extended"),
    "220pF": CatalogSpec("C107112", "CC0805JRNPO9BN221", "YAGEO", "Extended"),
    "330pF": CatalogSpec("C107116", "CC0805JRNPO9BN331", "YAGEO", "Extended"),
    "470pF": CatalogSpec("C62771", "CC0805JRNPO9BN471", "YAGEO", "Extended"),
    "1nF": CatalogSpec("C1791", "CL21C102JBCNNNC", "Samsung Electro-Mechanics", "Extended"),
    "2.2nF": CatalogSpec("C28260", "CL21C222JBFNNNE", "Samsung Electro-Mechanics", "Basic"),
    "3.3nF": CatalogSpec("C113816", "CC0805JKNPO9BN332", "YAGEO", "Extended"),
    "5.6nF": CatalogSpec("C576945", "CC0805JKNPO9BN562", "YAGEO", "Extended"),
    "10nF": CatalogSpec("C237168", "0805N103J500CT", "Walsin", "Extended"),
    "15nF": CatalogSpec("C97907", "GRM2195C1H153JA01D", "Murata", "Extended"),
}

C_1206_C0G_CATALOG: dict[str, CatalogSpec] = {
    "33nF": CatalogSpec("C97930", "GRM3195C1H333JA01D", "muRata", "Extended"),
    "100nF": CatalogSpec(
        "C170182",
        "1206N104J500CT",
        "Walsin Tech Corp",
        "Extended",
        "50V 5% C0G/NP0; Alt: CC1206JKNPO9BN104 (C577121)",
    ),
}

C_1206_X7R_CATALOG: dict[str, CatalogSpec] = {
    "470nF": CatalogSpec(
        "C97963",
        "GRM31MR71H474KA01L",
        "muRata",
        "Extended",
        "Alt: 1206B474K500NT (C1871)",
    ),
    "1uF": CatalogSpec(
        "C1848",
        "CL31B105KBHNNNE",
        "Samsung Electro-Mechanics",
        "Basic",
        "50V 10% X7R; ~1-3% DC-bias drop at +/-5.6V",
    ),
}

TRIMMER_3X3_CATALOG: dict[str, CatalogSpec] = {
    "50k": CatalogSpec(
        "C48997890",
        "JER33X-1-54",
        "JIERR",
        "Extended",
        "3x3 mm SMD cermet trimmer; TC33X-compatible pad layout",
    ),
    "100k": CatalogSpec(
        "C719186",
        "TC33X-2-104E",
        "BOURNS",
        "Extended",
        "3x3 mm SMD cermet trimmer; Bourns TC33X",
    ),
}

POT_9MM_TAYDA_CATALOG: dict[str, tuple[str, str]] = {
    "B1k": ("RD901F-40-15R1-B1K", "A-1841"),
    "B5k": ("RD901F-40-15R1-B5K", "A-1859"),
    "B10k": ("RD901F-40-15R1-B10K", "A-1847"),
    "B50k": ("RD901F-40-15R1-B50K", "A-1858"),
    "B100k": ("RD901F-40-15R1-B100K-00D", "A-1848"),
    "A100k": ("RD901F-40-15R1-A100K", "A-1855"),
    "B250k": ("RD901F-40-15R1-B250K", "A-1843"),
    "A500k": ("RD901F-40-15R1-A500K", "A-1661"),
    "B1M": ("RD901F-40-15R1-B1M", "A-1882"),
}

POT_9MM_TRIMMER_TAYDA_CATALOG: dict[str, tuple[str, str]] = {
    "A100k": ("RV9012NO-PA25B7.0-A100K-000-W3.0", "A-7784"),
    "B100k": ("RV9012NO-PA25B7.0-B100K-000-W3.0", "A-7791"),
}


def _apply_catalog(part: Part, spec: CatalogSpec, *, silkscreen: str = "") -> Part:
    """Populate standard BOM and layout fields in `part.fields`."""
    part.fields["LCSC"] = spec.lcsc
    part.fields["MPN"] = spec.mpn
    part.fields["Manufacturer"] = spec.manufacturer
    part.fields["JLCPCB_Class"] = spec.jlcpcb_class
    if silkscreen:
        part.fields["Silkscreen"] = silkscreen
    if spec.notes:
        part.fields["Notes"] = spec.notes
    return part


def _make_resistor(
    catalog: dict[str, CatalogSpec],
    footprint: str,
    value: str,
    *,
    ref: str,
    tag: str = "",
) -> Part:
    """Instantiate an SMD thick-film resistor from a verified catalog."""
    if value not in catalog:
        raise KeyError(f"Unverified resistor value {value!r} for {footprint}")
    part = Part("Device", "R", value=value, ref=ref, footprint=footprint, tag=tag or ref)
    return _apply_catalog(part, catalog[value])


def r_0603(value: str, *, ref: str, tag: str = "") -> Part:
    """Instantiate a 0603 1% thick-film SMD resistor."""
    return _make_resistor(R_0603_CATALOG, "Resistor_SMD:R_0603_1608Metric", value, ref=ref, tag=tag)


def r_1206(value: str, *, ref: str, tag: str = "") -> Part:
    """Instantiate a 1206 0.25W 1% thick-film SMD resistor."""
    return _make_resistor(R_1206_CATALOG, "Resistor_SMD:R_1206_3216Metric", value, ref=ref, tag=tag)


def r_1206_05w(value: str, *, ref: str, tag: str = "") -> Part:
    """Instantiate a 1206 0.5W surge-rated thick-film SMD resistor."""
    return _make_resistor(
        R_1206_05W_CATALOG, "Resistor_SMD:R_1206_3216Metric", value, ref=ref, tag=tag
    )


def c_0603_x7r(value: str = "100nF", *, ref: str, tag: str = "") -> Part:
    """Instantiate a 0603 50V X7R decoupling capacitor."""
    if value not in C_0603_X7R_CATALOG:
        raise KeyError(f"Unverified 0603 X7R value {value!r}")
    part = Part(
        "Device",
        "C",
        value=value,
        ref=ref,
        footprint="Capacitor_SMD:C_0603_1608Metric",
        tag=tag or ref,
    )
    return _apply_catalog(part, C_0603_X7R_CATALOG[value])


def c_0805_x7r(value: str, *, ref: str, tag: str = "") -> Part:
    """Instantiate a 0805 50V X7R SMD capacitor."""
    if value not in C_0805_X7R_CATALOG:
        raise KeyError(f"Unverified 0805 X7R value {value!r}")
    part = Part(
        "Device",
        "C",
        value=value,
        ref=ref,
        footprint="Capacitor_SMD:C_0805_2012Metric",
        tag=tag or ref,
    )
    return _apply_catalog(part, C_0805_X7R_CATALOG[value])


def c_0805_c0g(value: str, *, ref: str, tag: str = "") -> Part:
    """Instantiate a 0805 50V 5% C0G/NP0 audio/timing capacitor."""
    if value not in C_0805_C0G_CATALOG:
        raise KeyError(f"Unverified 0805 C0G value {value!r}")
    part = Part(
        "Device",
        "C",
        value=value,
        ref=ref,
        footprint="Capacitor_SMD:C_0805_2012Metric",
        tag=tag or ref,
    )
    return _apply_catalog(part, C_0805_C0G_CATALOG[value])


def c_1206_c0g(value: str, *, ref: str, tag: str = "") -> Part:
    """Instantiate a 1206 50V 5% C0G/NP0 audio/timing capacitor."""
    if value not in C_1206_C0G_CATALOG:
        raise KeyError(f"Unverified 1206 C0G value {value!r}")
    part = Part(
        "Device",
        "C",
        value=value,
        ref=ref,
        footprint="Capacitor_SMD:C_1206_3216Metric",
        tag=tag or ref,
    )
    return _apply_catalog(part, C_1206_C0G_CATALOG[value])


def c_1206_x7r(value: str, *, ref: str, tag: str = "") -> Part:
    """Instantiate a 1206 50V X7R DC envelope/timing capacitor."""
    if value not in C_1206_X7R_CATALOG:
        raise KeyError(f"Unverified 1206 X7R value {value!r}")
    part = Part(
        "Device",
        "C",
        value=value,
        ref=ref,
        footprint="Capacitor_SMD:C_1206_3216Metric",
        tag=tag or ref,
    )
    return _apply_catalog(part, C_1206_X7R_CATALOG[value])


def trimmer_smd_3x3(value: str, *, ref: str, tag: str = "") -> Part:
    """Instantiate a 3x3 mm B.Cu SMD cermet trimmer potentiometer (TC33X footprint)."""
    if value not in TRIMMER_3X3_CATALOG:
        raise KeyError(f"Unverified 3x3 SMD trimmer value {value!r}")
    part = Part(
        "Device",
        "R_Potentiometer_Trim",
        value=value,
        ref=ref,
        footprint="Potentiometer_SMD:Potentiometer_Bourns_TC33X_Vertical",
        tag=tag or ref,
    )
    return _apply_catalog(part, TRIMMER_3X3_CATALOG[value])


def c_elec_47u_35v(*, ref: str, tag: str = "") -> Part:
    """Instantiate a 47uF 35V THT radial aluminum electrolytic bulk reservoir (D5xL11mm, P2.0mm)."""
    part = Part(
        "Device",
        "C_Polarized",
        value="47uF/35V",
        ref=ref,
        footprint="Capacitor_THT:CP_Radial_D5.0mm_P2.00mm",
        tag=tag or ref,
    )
    part.fields["MPN"] = "EWH1VM470D11OT"
    part.fields["Manufacturer"] = "AISHI"
    part.fields["Tayda"] = "A-6764"
    part.fields["JLCPCB_Class"] = "Manual THT"
    part.fields["Notes"] = (
        "Tayda A-6764; AISHI WH Series 47uF 35V 105C radial, D5xL11mm, 2.0mm pitch, 0.5mm leads"
    )
    part.exclude_from_pos_files = True
    return part


def c_elec_100u_35v(*, ref: str, tag: str = "") -> Part:
    """Instantiate a 100uF 35V THT radial electrolytic reservoir (D6.3xL11mm, P2.5mm)."""
    part = Part(
        "Device",
        "C_Polarized",
        value="100uF/35V",
        ref=ref,
        footprint="Capacitor_THT:CP_Radial_D6.3mm_P2.50mm",
        tag=tag or ref,
    )
    part.fields["MPN"] = "JRB1V101M02500630120000B"
    part.fields["Manufacturer"] = "JB Capacitors"
    part.fields["Tayda"] = "A-987"
    part.fields["JLCPCB_Class"] = "Manual THT"
    part.fields["Notes"] = (
        "Tayda A-987 (alt A-4538); JB Capacitors JRB 100uF 35V 105C radial, "
        "D6.3xL11mm, 2.5mm pitch, 0.5mm leads"
    )
    part.exclude_from_pos_files = True
    return part


def c_film_wima(
    value: str,
    *,
    ref: str,
    footprint: str = "Capacitor_THT:C_Rect_L7.2mm_W4.5mm_P5.00mm_FKS2_FKP2_MKS2_MKP2",
    mpn: str = "MKS2C032201B00",
    tag: str = "",
) -> Part:
    """Instantiate a WIMA MKS2 5.0 mm THT box film capacitor (manual THT, excluded from CPL)."""
    part = Part("Device", "C", value=value, ref=ref, footprint=footprint, tag=tag or ref)
    part.fields["MPN"] = mpn
    part.fields["Manufacturer"] = "WIMA"
    part.fields["JLCPCB_Class"] = "Manual THT"
    tayda_map = {
        "220nF": ("A-934", ""),
        "1uF": ("A-933", "Alt: A-8409 (Faratronic), A-4755 (KEMET)"),
    }
    if value in tayda_map:
        sku, note = tayda_map[value]
        part.fields["Tayda"] = sku
        if note:
            part.fields["Notes"] = note
    part.exclude_from_pos_files = True
    return part


def d_schottky_b5819w(*, ref: str, tag: str = "") -> Part:
    """Instantiate a SOD-123 B5819W 40V 1A Schottky diode."""
    part = Part(
        "Device",
        "D_Schottky",
        value="B5819W",
        ref=ref,
        footprint="Diode_SMD:D_SOD-123",
        tag=tag or ref,
    )
    return _apply_catalog(
        part,
        CatalogSpec(
            "C8598",
            "B5819W SL",
            "Jiangsu Changjing",
            "Basic",
            "Alt: D_SOD-323 B5819WS (C22624)",
        ),
    )


def d_schottky_ss34(*, ref: str, tag: str = "") -> Part:
    """Instantiate a SMA SS34 40V 3A Schottky diode."""
    part = Part(
        "Device",
        "D_Schottky",
        value="SS34",
        ref=ref,
        footprint="Diode_SMD:D_SMA",
        tag=tag or ref,
    )
    return _apply_catalog(
        part,
        CatalogSpec(
            "C8678",
            "SS34",
            "MDD(Microdiode Semiconductor)",
            "Basic",
            "3A 40V SMA reverse-polarity Schottky",
        ),
    )


def d_1n4148w(*, ref: str, tag: str = "") -> Part:
    """Instantiate a SOD-323 1N4148WS fast switching diode."""
    part = Part(
        "Device",
        "D",
        value="1N4148WS",
        ref=ref,
        footprint="Diode_SMD:D_SOD-323",
        tag=tag or ref,
    )
    return _apply_catalog(part, CatalogSpec("C2128", "1N4148WS", "Jiangsu Changjing", "Basic"))


def d_schottky_bat54ws(*, ref: str, tag: str = "") -> Part:
    """Instantiate a SOD-323 small-signal BAT54WS/LBAT54HT1G low-leakage Schottky diode."""
    part = Part(
        "Device",
        "D_Schottky",
        value="BAT54WS",
        ref=ref,
        footprint="Diode_SMD:D_SOD-323",
        tag=tag or ref,
    )
    return _apply_catalog(
        part,
        CatalogSpec(
            "C12744",
            "LBAT54HT1G",
            "LRC",
            "Extended",
            (
                "30V 200mA small-signal SOD-323 Schottky"
                " (I_R ~0.05uA typ @ 5-12V); Alt: BAT54WS (C2919746)"
            ),
        ),
    )


def d_bat54s(*, ref: str, preferred: bool = False, tag: str = "") -> Part:
    """Instantiate a SOT-23 BAT54S dual series Schottky clamp."""
    part = Part(
        "Diode",
        "BAT54S",
        value="BAT54S",
        ref=ref,
        footprint="Package_TO_SOT_SMD:SOT-23",
        tag=tag or ref,
    )
    if preferred:
        return _apply_catalog(
            part,
            CatalogSpec(
                "C7420333",
                "BAT54S",
                "RO",
                "Preferred Extended",
                "Zero feeder fee; Alt: BAT54SLT1G (C19726)",
            ),
        )
    return _apply_catalog(
        part,
        CatalogSpec(
            "C19726",
            "BAT54SLT1G",
            "onsemi",
            "Extended",
            "Alt: BAT54S,215 (C47546)",
        ),
    )


def q_bc848b(*, ref: str, tag: str = "") -> Part:
    """Instantiate a SOT-23 BC848B NPN BJT (explicit B gain bin)."""
    part = Part(
        "Transistor_BJT",
        "BC848",
        value="BC848B",
        ref=ref,
        footprint="Package_TO_SOT_SMD:SOT-23",
        tag=tag or ref,
    )
    return _apply_catalog(
        part,
        CatalogSpec("C181142", "BC848B", "Guangdong Hottech", "Extended", "Explicit B gain bin"),
    )


def q_bc548_tht_dnp(*, ref: str, tag: str = "") -> Part:
    """Instantiate a DNP TO-92 BC548B NPN BJT fallback (avalanche noise parallel site)."""
    part = Part(
        "Transistor_BJT",
        "BC548",
        value="BC548B",
        ref=ref,
        footprint="Package_TO_SOT_THT:TO-92_Inline",
        tag=tag or ref,
    )
    part.fields["MPN"] = "BC548B"
    part.fields["Tayda"] = "A-141"
    part.fields["Manufacturer"] = "KEC"
    part.fields["JLCPCB_Class"] = "DNP THT"
    part.fields["Notes"] = "DNP TO-92 avalanche fallback in parallel with VT2 (C=NC)"
    part.dnp = True
    part.exclude_from_bom = True
    part.exclude_from_pos_files = True
    return part


def q_bc858b(*, ref: str, tag: str = "") -> Part:
    """Instantiate a SOT-23 BC858B PNP BJT (explicit B gain bin)."""
    part = Part(
        "Transistor_BJT",
        "BC858",
        value="BC858B",
        ref=ref,
        footprint="Package_TO_SOT_SMD:SOT-23",
        tag=tag or ref,
    )
    return _apply_catalog(
        part,
        CatalogSpec("C181148", "BC858B", "Guangdong Hottech", "Extended", "Explicit B gain bin"),
    )


def q_mmbt3904(*, ref: str, tag: str = "") -> Part:
    """Instantiate a SOT-23 MMBT3904 NPN BJT (JLCPCB Basic, $0 feeder fee)."""
    part = Part(
        "Transistor_BJT",
        "MMBT3904",
        value="MMBT3904",
        ref=ref,
        footprint="Package_TO_SOT_SMD:SOT-23",
        tag=tag or ref,
    )
    return _apply_catalog(
        part,
        CatalogSpec("C20526", "MMBT3904", "JSCJ", "Basic"),
    )


def q_mmbt3906(*, ref: str, tag: str = "") -> Part:
    """Instantiate a SOT-23 MMBT3906 PNP BJT (JLCPCB Preferred Extended, $0 feeder fee)."""
    part = Part(
        "Transistor_BJT",
        "MMBT3906",
        value="MMBT3906",
        ref=ref,
        footprint="Package_TO_SOT_SMD:SOT-23",
        tag=tag or ref,
    )
    return _apply_catalog(
        part,
        CatalogSpec("C7420354", "MMBT3906", "RO", "Preferred Extended", "Zero feeder fee"),
    )


def u_tl074h(*, ref: str = "U1", tag: str = "") -> Part:
    """Instantiate a SOIC-14 TL074HIDR quad FET-input op-amp."""
    part = Part(
        "Amplifier_Operational",
        "TL074",
        value="TL074H",
        ref=ref,
        footprint="Package_SO:SOIC-14_3.9x8.7mm_P1.27mm",
        tag=tag or ref,
    )
    return _apply_catalog(
        part,
        CatalogSpec(
            "C2878713",
            "TL074HIDR",
            "Texas Instruments",
            "Extended",
            "Pin-compatible fallback: TL074CDR (C12594) / TL074IDR (C6964)",
        ),
    )


def u_cd40106bm(*, ref: str = "DD1", tag: str = "") -> Part:
    """Instantiate a SOIC-14 TI CD40106BM hex Schmitt-trigger inverter."""
    part = Part(
        "4xxx",
        "40106",
        value="CD40106BM",
        ref=ref,
        footprint="Package_SO:SOIC-14_3.9x8.7mm_P1.27mm",
        tag=tag or ref,
    )
    part.datasheet = "https://www.ti.com/lit/ds/symlink/cd40106b.pdf"
    return _apply_catalog(
        part,
        CatalogSpec(
            "C38184",
            "CD40106BM96",
            "Texas Instruments",
            "Extended",
            "TI 4000B 3V-18V Schmitt inverter; Alt: CD40106BM (C28847); 74HC14 strictly prohibited",
        ),
    )


def u_cd4015bm(*, ref: str = "DD1", tag: str = "") -> Part:
    """Instantiate a SOIC-16 TI CD4015BM96 dual 4-bit static shift register."""
    part = Part(
        "4xxx_IEEE",
        "4015",
        value="CD4015BM",
        ref=ref,
        footprint="Package_SO:SOIC-16_3.9x9.9mm_P1.27mm",
        tag=tag or ref,
    )
    part.datasheet = "https://www.ti.com/lit/ds/symlink/cd4015b.pdf"
    return _apply_catalog(
        part,
        CatalogSpec(
            "C2870719",
            "CD4015BM96",
            "Texas Instruments",
            "Extended",
            "TI 4000B 3V-18V dual 4-bit shift register; Alt: HEF4015BT,653 (C79999)",
        ),
    )


def u_cd4520bm(*, ref: str = "DA4", tag: str = "") -> Part:
    """Instantiate a SOIC-16 TI CD4520BM96 dual 4-bit binary up-counter."""
    part = Part(
        "4xxx",
        "4520",
        value="CD4520BM",
        ref=ref,
        footprint="Package_SO:SOIC-16_3.9x9.9mm_P1.27mm",
        tag=tag or ref,
    )
    part.datasheet = "https://www.ti.com/lit/ds/symlink/cd4520b.pdf"
    return _apply_catalog(
        part,
        CatalogSpec(
            "C2653014",
            "CD4520BM96",
            "Texas Instruments",
            "Extended",
            "TI 4000B 3V-18V dual 4-bit synchronous binary counter",
        ),
    )


def u_opa1688(*, ref: str = "U3", tag: str = "") -> Part:
    """Instantiate a SOIC-8 JEDEC TI OPA1688IDR dual SoundPlus headphone op-amp."""
    part = Part(
        "Amplifier_Operational",
        "OPA1678",
        value="OPA1688IDR",
        ref=ref,
        footprint="Package_SO:SOIC-8_3.9x4.9mm_P1.27mm",
        tag=tag or ref,
    )
    part.datasheet = "https://www.ti.com/lit/ds/symlink/opa1688.pdf"
    part.description = "Dual SoundPlus high-output-current audio operational amplifier, SOIC-8"
    return _apply_catalog(
        part,
        CatalogSpec(
            "C206212",
            "OPA1688IDR",
            "Texas Instruments",
            "Extended",
            "Dual +/-75mA SoundPlus audio op-amp (SOIC-8 JEDEC); replaces NJM4556AM DMP-8",
        ),
    )


def power_header_2x5(*, ref: str = "J_PWR", tag: str = "") -> Part:
    """Instantiate a 2x5 2.54 mm shrouded Eurorack power header (manual THT on B.Cu)."""
    part = Part(
        "Connector_Generic",
        "Conn_02x05_Odd_Even",
        value="Eurorack_Power_2x5",
        ref=ref,
        footprint="Connector_IDC:IDC-Header_2x05_P2.54mm_Vertical",
        tag=tag or ref,
    )
    part.fields["Tayda"] = "A-2939"
    part.fields["LCSC"] = "C53207560"
    part.fields["MPN"] = "IDC2.54-2*5PZ"
    part.fields["JLCPCB_Class"] = "Manual THT"
    part.fields["Silkscreen"] = "-12V / RED STRIPE"
    part.fields["Notes"] = "Tayda A-2939: ULO Group BHD10PHZT (9.0mm shroud)"
    part.exclude_from_pos_files = True
    return part


def jack_mono_switched(label: str, *, ref: str, tag: str = "") -> Part:
    """Instantiate a QingPu WQP-WQP518MA (PJ398SM) 3.5 mm mono jack (manual THT on F.Cu)."""
    part = Part(
        "Connector_Audio",
        "AudioJack2_SwitchT",
        value=label,
        ref=ref,
        footprint="Connector_Audio:Jack_3.5mm_QingPu_WQP-PJ398SM_Vertical_CircularHoles",
        tag=tag or ref,
    )
    part.fields["MPN"] = "WQP-WQP518MA"
    part.fields["Tayda"] = "A-7896"
    part.fields["Manufacturer"] = "QingPu"
    part.fields["JLCPCB_Class"] = "Manual THT"
    part.fields["Silkscreen"] = label
    part.fields["Notes"] = (
        "WQP-PJ398SM; sold without nut — pair with Tayda A-7899 (hex) or A-7900 (knurled)"
    )
    part.exclude_from_pos_files = True
    return part


def jack_trs_non_switching(label: str, *, ref: str, tag: str = "") -> Part:
    """Instantiate a QingPu WQP-WQP419GR (PJ366ST) 3.5 mm TRS jack (manual THT on F.Cu)."""
    part = Part(
        "Connector_Audio",
        "AudioJack3",
        value=label,
        ref=ref,
        footprint="Eurorack_Custom:Jack_3.5mm_QingPu_WQP-PJ366ST_Vertical",
        tag=tag or ref,
    )
    part.fields["MPN"] = "WQP-WQP419GR"
    part.fields["Tayda"] = "A-7897"
    part.fields["Manufacturer"] = "QingPu"
    part.fields["JLCPCB_Class"] = "Manual THT"
    part.fields["Silkscreen"] = label
    part.fields["Notes"] = (
        "WQP-PJ366ST; 10.0mm body width; sold without nut — pair with Tayda A-7899 or A-7900"
    )
    part.exclude_from_pos_files = True
    return part


def _build_pot_9mm(
    value: str,
    label: str,
    *,
    ref: str,
    catalog: dict[str, tuple[str, str]],
    footprint: str,
    manufacturer: str,
    notes: str = "",
    gnd: Net | None = None,
    tag: str = "",
) -> Part:
    """Create a 9 mm vertical PCB-mount potentiometer with grounded mounting bracket pins."""
    if value not in catalog:
        raise KeyError(f"Unverified 9mm pot value/taper {value!r}")
    mpn, tayda_sku = catalog[value]
    part = Part(
        "Device",
        "R_Potentiometer_MountingPin",
        value=value,
        ref=ref,
        footprint=footprint,
        tag=tag or ref,
    )
    part.fields["MPN"] = mpn
    part.fields["Tayda"] = tayda_sku
    part.fields["Manufacturer"] = manufacturer
    part.fields["JLCPCB_Class"] = "Manual THT"
    part.fields["Silkscreen"] = label
    if notes:
        part.fields["Notes"] = notes
    part.exclude_from_pos_files = True
    if gnd is not None:
        part["MP"] += gnd
    return part


def pot_9mm(
    value: str,
    label: str,
    *,
    ref: str,
    gnd: Net | None = None,
    tag: str = "",
) -> Part:
    """Instantiate an Alpha RD901F-40-15R1 9 mm vertical pot (manual THT on F.Cu)."""
    return _build_pot_9mm(
        value,
        label,
        ref=ref,
        catalog=POT_9MM_TAYDA_CATALOG,
        footprint="Eurorack_Custom:Potentiometer_Alpha_RD901F-40-00D_Single_Vertical_CircularHoles_MP",
        manufacturer="Alpha",
        gnd=gnd,
        tag=tag,
    )


def pot_9mm_trimmer(
    value: str,
    label: str,
    *,
    ref: str,
    gnd: Net | None = None,
    tag: str = "",
) -> Part:
    """Instantiate a Tayda RV9012NO-PA25B7.0 bushingless 9 mm vertical tall-trimmer pot."""
    return _build_pot_9mm(
        value,
        label,
        ref=ref,
        catalog=POT_9MM_TRIMMER_TAYDA_CATALOG,
        footprint="Eurorack_Custom:Potentiometer_RV09AF_40_Single_Vertical_CircularHoles_MP",
        manufacturer="Tayda",
        notes="Bushingless 25mm black 40T plastic tall trimmer; Ø6.0mm shaft; ~12.9mm above panel",
        gnd=gnd,
        tag=tag,
    )


def sw_toggle_spdt(label: str, *, ref: str, tag: str = "") -> Part:
    """Instantiate a 10-48 sub-miniature SPDT vertical toggle switch (manual THT on F.Cu)."""
    part = Part(
        "Switch",
        "SW_SPDT",
        value=label,
        ref=ref,
        footprint="Eurorack_Custom:SW_Toggle_SPDT_Dailywell_2MS1",
        tag=tag or ref,
    )
    part.fields["MPN"] = "2MS1T1B1M2QES"
    part.fields["Tayda"] = "A-6087"
    part.fields["Manufacturer"] = "Dailywell"
    part.fields["JLCPCB_Class"] = "Manual THT"
    part.fields["Silkscreen"] = label
    part.fields["Notes"] = "Tayda A-6087; 5.2 mm panel drill"
    part.exclude_from_pos_files = True
    return part


def sw_toggle_dpdt_on_on_on(label: str, *, ref: str, tag: str = "") -> Part:
    """Instantiate a 10-48 sub-miniature DPDT ON-ON-ON Type 1 vertical toggle (manual THT)."""
    part = Part(
        "Switch",
        "SW_DPDT_x2",
        value=label,
        ref=ref,
        footprint="Eurorack_Custom:SW_Toggle_DPDT_Dailywell_2MD6",
        tag=tag or ref,
    )
    part.fields["MPN"] = "2MD6-T1-B1-M2-Q-E-S"
    part.fields["Tayda"] = "A-7695"
    part.fields["Manufacturer"] = "Dailywell"
    part.fields["JLCPCB_Class"] = "Manual THT"
    part.fields["Silkscreen"] = label
    part.fields["Notes"] = "Tayda A-7695; Type 1 ON-ON-ON (Center=2-3,5-4); use .3<->.5 jumper"
    part.exclude_from_pos_files = True
    return part


def sw_cherry_mx(label: str, *, ref: str, with_led: bool = False, tag: str = "") -> Part:
    """Instantiate a 5-pin Cherry MX / Gateron switch (optionally with integrated 1.8 mm LED)."""
    if with_led:
        part = Part(
            "Switch",
            "SW_Push_LED",
            value=label,
            ref=ref,
            footprint="Eurorack_Custom:SW_Cherry_MX_1.00u_PCB_LED",
            tag=tag or ref,
        )
        part.fields["Notes"] = (
            "Tayda A-8765 Gateron Milky Yellow Pro (alt Cherry MX2A-L1NW) + "
            "Adafruit 4956 Frosted DSA cap + SunLED XLMDK61D 1.8mm red LED (alt Bivar 1.8RD)"
        )
    else:
        part = Part(
            "Switch",
            "SW_Push",
            value=label,
            ref=ref,
            footprint="Button_Switch_Keyboard:SW_Cherry_MX_1.00u_PCB",
            tag=tag or ref,
        )
        part.fields["Notes"] = (
            "Tayda A-8765 Gateron Milky Yellow Pro (alt Cherry MX2A-L1NW) + "
            "Adafruit 5011 Red Opaque DSA cap"
        )
    part.fields["MPN"] = "KS-3Y10B050NW-D11"
    part.fields["Tayda"] = "A-8765"
    part.fields["Manufacturer"] = "Gateron"
    part.fields["JLCPCB_Class"] = "Manual THT"
    part.fields["Silkscreen"] = label
    part.exclude_from_pos_files = True
    return part


def pin_header_1x12(label: str = "MX_RISER", *, ref: str = "J_MX", tag: str = "") -> Part:
    """Instantiate a 1x12 straight 2.54 mm male pin header (manual THT board-to-board)."""
    part = Part(
        "Connector_Generic",
        "Conn_01x12",
        value=label,
        ref=ref,
        footprint="Connector_PinHeader_2.54mm:PinHeader_1x12_P2.54mm_Vertical",
        tag=tag or ref,
    )
    part.fields["MPN"] = "PinHeader_1x12_2.54mm"
    part.fields["Manufacturer"] = "Generic"
    part.fields["JLCPCB_Class"] = "Manual THT"
    part.fields["Silkscreen"] = label
    part.fields["Notes"] = "Direct-soldered 1x12 2.54mm header across 3.90mm Main-to-Riser gap"
    part.exclude_from_pos_files = True
    return part


def sw_tact_12mm(label: str, *, ref: str, tag: str = "") -> Part:
    """Instantiate a 12x12x7.3 mm tactile push-button switch (manual THT on F.Cu)."""
    part = Part(
        "Switch",
        "SW_Push",
        value=label,
        ref=ref,
        footprint="Button_Switch_THT:SW_PUSH-12mm",
        tag=tag or ref,
    )
    part.fields["MPN"] = "TS-1112F"
    part.fields["Tayda"] = "A-4812"
    part.fields["Manufacturer"] = "Tayda"
    part.fields["JLCPCB_Class"] = "Manual THT"
    part.fields["Silkscreen"] = label
    part.fields["Notes"] = "Pair with snap-on red round cap (Tayda A-4819)"
    part.exclude_from_pos_files = True
    return part


def led_3mm(label: str, *, ref: str, value: str = "LED_3mm", tag: str = "") -> Part:
    """Instantiate a 3 mm diffused THT LED (manual THT on F.Cu)."""
    part = Part(
        "Device",
        "LED",
        value=value,
        ref=ref,
        footprint="LED_THT:LED_D3.0mm",
        tag=tag or ref,
    )
    part.fields["MPN"] = "A-261"
    part.fields["Tayda"] = "A-261"
    part.fields["Manufacturer"] = "Tayda"
    part.fields["JLCPCB_Class"] = "Manual THT"
    part.fields["Silkscreen"] = label
    part.fields["Notes"] = (
        "Tayda A-261 3mm red diffused LED (or color-matched 3mm diffused equivalent)"
    )
    part.exclude_from_pos_files = True
    return part


def led_3mm_bipolar(label: str, *, ref: str, value: str = "Tayda_A-1076", tag: str = "") -> Part:
    """Instantiate a 3 mm Tayda A-1076 anti-parallel bipolar R/G LED (manual THT on F.Cu)."""
    part = Part(
        "Device",
        "LED_Dual_Bidirectional",
        value=value,
        ref=ref,
        footprint="LED_THT:LED_D3.0mm",
        tag=tag or ref,
    )
    part.fields["MPN"] = "3ARG4HWC"
    part.fields["Tayda"] = "A-1076"
    part.fields["Manufacturer"] = "Kento / Tayda"
    part.fields["JLCPCB_Class"] = "Manual THT"
    part.fields["Silkscreen"] = label
    part.fields["Notes"] = (
        "Tayda A-1076 (3ARG4HWC) 3mm anti-parallel bipolar Red/Green diffused LED "
        "(pin 2 AK from R_LED, pin 1 KA to GND; + and - AC half-cycles illuminate opposite dies)"
    )
    part.exclude_from_pos_files = True
    return part


def test_point(signal_name: str, *, ref: str, tag: str = "") -> Part:
    """Instantiate a DNP B.Cu THT RH-5001 miniature oscilloscope loop test point."""
    part = Part(
        "Connector",
        "TestPoint",
        value=signal_name,
        ref=ref,
        footprint="TestPoint:TestPoint_Keystone_5000-5004_Miniature",
        tag=tag or ref,
    )
    part.fields["LCSC"] = "C5199801"
    part.fields["MPN"] = "RH-5001"
    part.fields["Manufacturer"] = "Ronghe"
    part.fields["JLCPCB_Class"] = "DNP THT"
    part.fields["Silkscreen"] = signal_name
    part.fields["Notes"] = (
        "Optional DNP (not stocked at Tayda; unstuffed 1.0mm PTH or wire loop usable)"
    )
    part.dnp = True
    part.exclude_from_bom = True
    part.exclude_from_pos_files = True
    return part
