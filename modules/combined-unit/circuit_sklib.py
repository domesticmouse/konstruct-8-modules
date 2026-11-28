from skidl import SKIDL, TEMPLATE, Alias, Part, Pin, SchLib
from skidl.pin import pin_types

SKIDL_lib_version = "0.0.1"

circuit = SchLib(tool=SKIDL).add_parts(
    *[
        Part(
            **{
                "name": "Conn_02x05_Odd_Even",
                "dest": TEMPLATE,
                "tool": SKIDL,
                "aliases": Alias({"Conn_02x05_Odd_Even"}),
                "ref_prefix": "J",
                "fplist": [""],
                "footprint": "Connector_IDC:IDC-Header_2x05_P2.54mm_Vertical",
                "keywords": "connector",
                "description": "Generic connector, double row, 02x05, odd/even pin numbering scheme (row 1 odd numbers, row 2 even numbers), script generated (kicad-library-utils/schlib/autogen/connector/)",
                "datasheet": "",
                "pins": [
                    Pin(num="1", name="Pin_1", func=pin_types.PASSIVE, unit=1),
                    Pin(num="2", name="Pin_2", func=pin_types.PASSIVE, unit=1),
                    Pin(num="3", name="Pin_3", func=pin_types.PASSIVE, unit=1),
                    Pin(num="4", name="Pin_4", func=pin_types.PASSIVE, unit=1),
                    Pin(num="5", name="Pin_5", func=pin_types.PASSIVE, unit=1),
                    Pin(num="6", name="Pin_6", func=pin_types.PASSIVE, unit=1),
                    Pin(num="7", name="Pin_7", func=pin_types.PASSIVE, unit=1),
                    Pin(num="8", name="Pin_8", func=pin_types.PASSIVE, unit=1),
                    Pin(num="9", name="Pin_9", func=pin_types.PASSIVE, unit=1),
                    Pin(num="10", name="Pin_10", func=pin_types.PASSIVE, unit=1),
                ],
                "unit_defs": [],
            }
        ),
        Part(
            **{
                "name": "D_Schottky",
                "dest": TEMPLATE,
                "tool": SKIDL,
                "aliases": Alias({"D_Schottky"}),
                "ref_prefix": "D",
                "fplist": [""],
                "footprint": "Diode_SMD:D_SMA",
                "keywords": "diode Schottky",
                "description": "Schottky diode",
                "datasheet": "",
                "pins": [
                    Pin(num="1", name="K", func=pin_types.PASSIVE, unit=1),
                    Pin(num="2", name="A", func=pin_types.PASSIVE, unit=1),
                ],
                "unit_defs": [],
            }
        ),
        Part(
            **{
                "name": "C_Polarized",
                "dest": TEMPLATE,
                "tool": SKIDL,
                "aliases": Alias({"C_Polarized"}),
                "ref_prefix": "C",
                "fplist": [""],
                "footprint": "Capacitor_SMD:CP_Elec_6.3x7.7",
                "keywords": "cap capacitor",
                "description": "Polarized capacitor",
                "datasheet": "",
                "pins": [
                    Pin(num="1", func=pin_types.PASSIVE, unit=1),
                    Pin(num="2", func=pin_types.PASSIVE, unit=1),
                ],
                "unit_defs": [],
            }
        ),
        Part(
            **{
                "name": "C",
                "dest": TEMPLATE,
                "tool": SKIDL,
                "aliases": Alias({"C"}),
                "ref_prefix": "C",
                "fplist": [""],
                "footprint": "Capacitor_SMD:C_0805_2012Metric",
                "keywords": "cap capacitor",
                "description": "Unpolarized capacitor",
                "datasheet": "",
                "pins": [
                    Pin(num="1", func=pin_types.PASSIVE, unit=1),
                    Pin(num="2", func=pin_types.PASSIVE, unit=1),
                ],
                "unit_defs": [],
            }
        ),
        Part(
            **{
                "name": "TestPoint",
                "dest": TEMPLATE,
                "tool": SKIDL,
                "aliases": Alias({"TestPoint"}),
                "ref_prefix": "TP",
                "fplist": [""],
                "footprint": "TestPoint:TestPoint_Keystone_5000-5004_Miniature",
                "keywords": "test point tp",
                "description": "test point",
                "datasheet": "",
                "pins": [Pin(num="1", name="1", func=pin_types.PASSIVE, unit=1)],
                "unit_defs": [],
            }
        ),
        Part(
            **{
                "name": "R",
                "dest": TEMPLATE,
                "tool": SKIDL,
                "aliases": Alias({"R"}),
                "ref_prefix": "R",
                "fplist": [""],
                "footprint": "Resistor_SMD:R_1206_3216Metric",
                "keywords": "R res resistor",
                "description": "Resistor",
                "datasheet": "",
                "pins": [
                    Pin(num="1", func=pin_types.PASSIVE, unit=1),
                    Pin(num="2", func=pin_types.PASSIVE, unit=1),
                ],
                "unit_defs": [],
            }
        ),
        Part(
            **{
                "name": "TL074",
                "dest": TEMPLATE,
                "tool": SKIDL,
                "aliases": Alias({"TL074"}),
                "ref_prefix": "U",
                "fplist": ["", ""],
                "footprint": "Package_SO:SOIC-14_3.9x8.7mm_P1.27mm",
                "keywords": "quad opamp",
                "description": "Quad Low-Noise JFET-Input Operational Amplifiers, DIP-14/SOIC-14",
                "datasheet": "http://www.ti.com/lit/ds/symlink/tl071.pdf",
                "pins": [
                    Pin(num="1", func=pin_types.OUTPUT, unit=1),
                    Pin(num="2", name="-", func=pin_types.INPUT, unit=1),
                    Pin(num="3", name="+", func=pin_types.INPUT, unit=1),
                    Pin(num="5", name="+", func=pin_types.INPUT, unit=2),
                    Pin(num="6", name="-", func=pin_types.INPUT, unit=2),
                    Pin(num="7", func=pin_types.OUTPUT, unit=2),
                    Pin(num="8", func=pin_types.OUTPUT, unit=3),
                    Pin(num="9", name="-", func=pin_types.INPUT, unit=3),
                    Pin(num="10", name="+", func=pin_types.INPUT, unit=3),
                    Pin(num="12", name="+", func=pin_types.INPUT, unit=4),
                    Pin(num="13", name="-", func=pin_types.INPUT, unit=4),
                    Pin(num="14", func=pin_types.OUTPUT, unit=4),
                    Pin(num="4", name="V+", func=pin_types.PWRIN, unit=5),
                    Pin(num="11", name="V-", func=pin_types.PWRIN, unit=5),
                ],
                "unit_defs": [
                    {"label": "uA", "num": 1, "pin_nums": ["1", "3", "2"]},
                    {"label": "uB", "num": 2, "pin_nums": ["7", "6", "5"]},
                    {"label": "uC", "num": 3, "pin_nums": ["10", "9", "8"]},
                    {"label": "uD", "num": 4, "pin_nums": ["14", "13", "12"]},
                    {"label": "uE", "num": 5, "pin_nums": ["11", "4"]},
                ],
            }
        ),
        Part(
            **{
                "name": "AudioJack2_SwitchT",
                "dest": TEMPLATE,
                "tool": SKIDL,
                "aliases": Alias({"AudioJack2_SwitchT"}),
                "ref_prefix": "J",
                "fplist": [""],
                "footprint": "Connector_Audio:Jack_3.5mm_QingPu_WQP-PJ398SM_Vertical_CircularHoles",
                "keywords": "audio jack receptacle mono headphones phone TS connector",
                "description": "Audio Jack, 2 Poles (Mono / TS), Switched T Pole (Normalling)",
                "datasheet": "",
                "pins": [
                    Pin(num="S", func=pin_types.PASSIVE, unit=1),
                    Pin(num="T", func=pin_types.PASSIVE, unit=1),
                    Pin(num="TN", func=pin_types.PASSIVE, unit=1),
                ],
                "unit_defs": [],
            }
        ),
        Part(
            **{
                "name": "D",
                "dest": TEMPLATE,
                "tool": SKIDL,
                "aliases": Alias({"D"}),
                "ref_prefix": "D",
                "fplist": [""],
                "footprint": "Diode_SMD:D_SOD-323",
                "keywords": "diode",
                "description": "Diode",
                "datasheet": "",
                "pins": [
                    Pin(num="1", name="K", func=pin_types.PASSIVE, unit=1),
                    Pin(num="2", name="A", func=pin_types.PASSIVE, unit=1),
                ],
                "unit_defs": [],
            }
        ),
        Part(
            **{
                "name": "SW_Push",
                "dest": TEMPLATE,
                "tool": SKIDL,
                "aliases": Alias({"SW_Push"}),
                "ref_prefix": "SW",
                "fplist": [""],
                "footprint": "Button_Switch_THT:SW_PUSH-12mm",
                "keywords": "switch normally-open pushbutton push-button",
                "description": "Push button switch, generic, two pins",
                "datasheet": "",
                "pins": [
                    Pin(num="1", name="1", func=pin_types.PASSIVE),
                    Pin(num="2", name="2", func=pin_types.PASSIVE),
                ],
                "unit_defs": [],
            }
        ),
        Part(
            **{
                "name": "BAT54S",
                "dest": TEMPLATE,
                "tool": SKIDL,
                "aliases": Alias({"BAT54S"}),
                "ref_prefix": "D",
                "fplist": ["Package_TO_SOT_SMD:SOT-23"],
                "footprint": "Package_TO_SOT_SMD:SOT-23",
                "keywords": "schottky diode",
                "description": "Vr 30V, If 200mA, Dual schottky barrier diode, in series, SOT-323",
                "datasheet": "https://www.diodes.com/assets/Datasheets/ds11005.pdf",
                "pins": [
                    Pin(num="1", name="A", func=pin_types.PASSIVE, unit=1),
                    Pin(num="2", name="K", func=pin_types.PASSIVE, unit=1),
                    Pin(num="3", name="COM", func=pin_types.PASSIVE, unit=1),
                ],
                "unit_defs": [],
            }
        ),
        Part(
            **{
                "name": "BC858",
                "dest": TEMPLATE,
                "tool": SKIDL,
                "aliases": Alias({"BC858"}),
                "ref_prefix": "Q",
                "fplist": ["", "Package_TO_SOT_SMD:SOT-23"],
                "footprint": "Package_TO_SOT_SMD:SOT-23",
                "keywords": "PNP transistor",
                "description": "0.1A Ic, 30V Vce, PNP Transistor, SOT-23",
                "datasheet": "https://www.onsemi.com/pub/Collateral/BC860-D.pdf",
                "pins": [
                    Pin(num="1", name="B", func=pin_types.INPUT, unit=1),
                    Pin(num="2", name="E", func=pin_types.PASSIVE, unit=1),
                    Pin(num="3", name="C", func=pin_types.PASSIVE, unit=1),
                ],
                "unit_defs": [],
            }
        ),
        Part(
            **{
                "name": "BC848",
                "dest": TEMPLATE,
                "tool": SKIDL,
                "aliases": Alias({"BC848"}),
                "ref_prefix": "Q",
                "fplist": ["", "Package_TO_SOT_SMD:SOT-23"],
                "footprint": "Package_TO_SOT_SMD:SOT-23",
                "keywords": "NPN Small Signal Transistor",
                "description": "0.1A Ic, 30V Vce, NPN Transistor, SOT-23",
                "datasheet": "http://www.infineon.com/dgdl/Infineon-BC847SERIES_BC848SERIES_BC849SERIES_BC850SERIES-DS-v01_01-en.pdf?fileId=db3a304314dca389011541d4630a1657",
                "pins": [
                    Pin(num="1", name="B", func=pin_types.INPUT, unit=1),
                    Pin(num="2", name="E", func=pin_types.PASSIVE, unit=1),
                    Pin(num="3", name="C", func=pin_types.PASSIVE, unit=1),
                ],
                "unit_defs": [],
            }
        ),
        Part(
            **{
                "name": "LED",
                "dest": TEMPLATE,
                "tool": SKIDL,
                "aliases": Alias({"LED"}),
                "ref_prefix": "D",
                "fplist": [""],
                "footprint": "LED_THT:LED_D3.0mm",
                "keywords": "LED diode",
                "description": "Light emitting diode",
                "datasheet": "",
                "pins": [
                    Pin(num="1", name="K", func=pin_types.PASSIVE, unit=1),
                    Pin(num="2", name="A", func=pin_types.PASSIVE, unit=1),
                ],
                "unit_defs": [],
            }
        ),
        Part(
            **{
                "name": "SW_SPDT",
                "dest": TEMPLATE,
                "tool": SKIDL,
                "aliases": Alias({"SW_SPDT"}),
                "ref_prefix": "SW",
                "fplist": [""],
                "footprint": "Eurorack_Custom:SW_Toggle_SPDT_Dailywell_2MS1",
                "keywords": "switch single-pole double-throw spdt ON-ON",
                "description": "Switch, single pole double throw",
                "datasheet": "",
                "pins": [
                    Pin(num="1", name="A", func=pin_types.PASSIVE, unit=1),
                    Pin(num="2", name="B", func=pin_types.PASSIVE, unit=1),
                    Pin(num="3", name="C", func=pin_types.PASSIVE, unit=1),
                ],
                "unit_defs": [],
            }
        ),
        Part(
            **{
                "name": "R_Potentiometer",
                "dest": TEMPLATE,
                "tool": SKIDL,
                "aliases": Alias({"R_Potentiometer"}),
                "ref_prefix": "RV",
                "fplist": [""],
                "footprint": "Potentiometer_THT:Potentiometer_Alps_RK09K_Single_Vertical",
                "keywords": "resistor variable",
                "description": "Potentiometer",
                "datasheet": "",
                "pins": [
                    Pin(num="1", name="1", func=pin_types.PASSIVE, unit=1),
                    Pin(num="2", name="2", func=pin_types.PASSIVE, unit=1),
                    Pin(num="3", name="3", func=pin_types.PASSIVE, unit=1),
                ],
                "unit_defs": [],
            }
        ),
        Part(
            **{
                "name": "BC548",
                "dest": TEMPLATE,
                "tool": SKIDL,
                "aliases": Alias({"BC548"}),
                "ref_prefix": "Q",
                "fplist": ["", "Package_TO_SOT_THT:TO-92_Inline"],
                "footprint": "Package_TO_SOT_THT:TO-92_Inline",
                "keywords": "NPN Transistor",
                "description": "0.1A Ic, 30V Vce, Small Signal NPN Transistor, TO-92",
                "datasheet": "https://www.onsemi.com/pub/Collateral/BC550-D.pdf",
                "pins": [
                    Pin(num="1", name="C", func=pin_types.PASSIVE, unit=1),
                    Pin(num="2", name="B", func=pin_types.INPUT, unit=1),
                    Pin(num="3", name="E", func=pin_types.PASSIVE, unit=1),
                ],
                "unit_defs": [],
            }
        ),
        Part(
            **{
                "name": "R_Potentiometer_Trim",
                "dest": TEMPLATE,
                "tool": SKIDL,
                "aliases": Alias({"R_Potentiometer_Trim"}),
                "ref_prefix": "RV",
                "fplist": [""],
                "footprint": "Potentiometer_SMD:Potentiometer_Bourns_TC33X_Vertical",
                "keywords": "resistor variable trimpot trimmer",
                "description": "Trim-potentiometer",
                "datasheet": "",
                "pins": [
                    Pin(num="1", name="1", func=pin_types.PASSIVE, unit=1),
                    Pin(num="2", name="2", func=pin_types.PASSIVE, unit=1),
                    Pin(num="3", name="3", func=pin_types.PASSIVE, unit=1),
                ],
                "unit_defs": [],
            }
        ),
        Part(
            **{
                "name": "40106",
                "dest": TEMPLATE,
                "tool": SKIDL,
                "aliases": Alias({"40106"}),
                "ref_prefix": "U",
                "fplist": [""],
                "footprint": "Package_SO:SOIC-14_3.9x8.7mm_P1.27mm",
                "keywords": "CMOS",
                "description": "Hex Schmitt trigger inverter",
                "datasheet": "https://assets.nexperia.com/documents/data-sheet/HEF40106B.pdf",
                "pins": [
                    Pin(num="1", func=pin_types.INPUT, unit=1),
                    Pin(num="2", func=pin_types.OUTPUT, unit=1),
                    Pin(num="3", func=pin_types.INPUT, unit=2),
                    Pin(num="4", func=pin_types.OUTPUT, unit=2),
                    Pin(num="5", func=pin_types.INPUT, unit=3),
                    Pin(num="6", func=pin_types.OUTPUT, unit=3),
                    Pin(num="8", func=pin_types.OUTPUT, unit=4),
                    Pin(num="9", func=pin_types.INPUT, unit=4),
                    Pin(num="10", func=pin_types.OUTPUT, unit=5),
                    Pin(num="11", func=pin_types.INPUT, unit=5),
                    Pin(num="12", func=pin_types.OUTPUT, unit=6),
                    Pin(num="13", func=pin_types.INPUT, unit=6),
                    Pin(num="7", name="VSS", func=pin_types.PWRIN, unit=7),
                    Pin(num="14", name="VDD", func=pin_types.PWRIN, unit=7),
                ],
                "unit_defs": [
                    {"label": "uA", "num": 1, "pin_nums": ["2", "1"]},
                    {"label": "uB", "num": 2, "pin_nums": ["4", "3"]},
                    {"label": "uC", "num": 3, "pin_nums": ["5", "6"]},
                    {"label": "uD", "num": 4, "pin_nums": ["9", "8"]},
                    {"label": "uE", "num": 5, "pin_nums": ["11", "10"]},
                    {"label": "uF", "num": 6, "pin_nums": ["13", "12"]},
                    {"label": "uG", "num": 7, "pin_nums": ["7", "14"]},
                ],
            }
        ),
        Part(
            **{
                "name": "OPA1678",
                "dest": TEMPLATE,
                "tool": SKIDL,
                "aliases": Alias({"OPA1678"}),
                "ref_prefix": "U",
                "fplist": ["", ""],
                "footprint": "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm",
                "keywords": "dual opamp",
                "description": "Low-Distortion Audio Operational Amplifiers, SOIC-8/VSSOP-8",
                "datasheet": "http://www.ti.com/lit/ds/symlink/opa1678.pdf",
                "pins": [
                    Pin(num="1", func=pin_types.OUTPUT, unit=1),
                    Pin(num="2", name="-", func=pin_types.INPUT, unit=1),
                    Pin(num="3", name="+", func=pin_types.INPUT, unit=1),
                    Pin(num="5", name="+", func=pin_types.INPUT, unit=2),
                    Pin(num="6", name="-", func=pin_types.INPUT, unit=2),
                    Pin(num="7", func=pin_types.OUTPUT, unit=2),
                    Pin(num="4", name="V-", func=pin_types.PWRIN, unit=3),
                    Pin(num="8", name="V+", func=pin_types.PWRIN, unit=3),
                ],
                "unit_defs": [
                    {"label": "uA", "num": 1, "pin_nums": ["3", "2", "1"]},
                    {"label": "uB", "num": 2, "pin_nums": ["6", "5", "7"]},
                    {"label": "uC", "num": 3, "pin_nums": ["8", "4"]},
                ],
            }
        ),
        Part(
            **{
                "name": "AudioJack3",
                "dest": TEMPLATE,
                "tool": SKIDL,
                "aliases": Alias({"AudioJack3"}),
                "ref_prefix": "J",
                "fplist": [""],
                "footprint": "Eurorack_Custom:Jack_3.5mm_QingPu_WQP-PJ366ST_Vertical",
                "keywords": "audio jack receptacle stereo headphones phones TRS connector",
                "description": "Audio Jack, 3 Poles (Stereo / TRS)",
                "datasheet": "",
                "pins": [
                    Pin(num="R", func=pin_types.PASSIVE, unit=1),
                    Pin(num="S", func=pin_types.PASSIVE, unit=1),
                    Pin(num="T", func=pin_types.PASSIVE, unit=1),
                ],
                "unit_defs": [],
            }
        ),
    ]
)
