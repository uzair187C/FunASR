import pynini
from fun_text_processing.text_normalization.zh.graph_utils import GraphFst, insert_space
from fun_text_processing.text_normalization.zh.taggers.cardinal import Cardinal
from fun_text_processing.text_normalization.zh.utils import get_abs_path
from pynini.lib import pynutil


class Measure(GraphFst):
    """
    1kg  -> tokens { measure { cardinal { integer: "一" } units: "千克" } }
    """

    def __init__(self, deterministic: bool = True, lm: bool = False):
        super().__init__(name="measure", kind="classify", deterministic=deterministic)

        units_en = pynini.string_file(get_abs_path("data/measure/units_en.tsv"))
        units_zh = pynini.string_file(get_abs_path("data/measure/units_zh.tsv"))
        graph = (
            pynutil.insert("cardinal { ")
            + pynutil.insert('integer: "')
            + Cardinal().graph_cardinal
            + pynutil.insert('"')
            + pynutil.insert(" }")
            + insert_space
            + pynutil.insert('units: "')
            + (units_en | units_zh)
            + pynutil.insert('"')
        )
        # A "-" before these units is mostly a range: 20-30人 -> 二十到三十人
        # The other Chinese units (20-30个, 3-5天, 1-2年) count things too
        units_unsigned = pynini.string_file(get_abs_path("data/measure/units_zh_unsigned.tsv")) | units_zh
        unsigned = Cardinal().graph_unsigned
        to = pynini.cross(pynini.union("-", "~"), "到")
        # Years are read digit by digit: 2020-2021年 -> 二零二零到二零二一年
        year = (
            pynini.string_file(get_abs_path("data/number/digit.tsv"))
            | pynini.string_file(get_abs_path("data/number/zero.tsv"))
        ) ** 4
        graph |= (
            pynutil.insert('cardinal { integer: "')
            + (
                ((unsigned + to).ques + unsigned + pynutil.insert('" } units: "') + units_unsigned)
                | pynutil.add_weight(year + to + year + pynutil.insert('" } units: "') + "年", -0.1)
            )
            + pynutil.insert('"')
        )
        percent_graph = (
            pynutil.insert("decimal { ")
            + pynutil.insert('integer_part: "')
            + Cardinal().graph_cardinal
            + pynutil.delete("%")
            + pynutil.insert('"')
            + pynutil.insert(" }")
        )
        graph |= percent_graph

        self.fst = self.add_tokens(graph).optimize()
