#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Create table mapping taxid to vernacular names in language of choice
"""

import argparse
import taxidTools


parser = argparse.ArgumentParser(description="Script options")
parser.add_argument("--lang", help="language 3-letters code")
parser.add_argument("--taxonomy", help="path to taxonomy json")
parser.add_argument("--vernacular", help="path to VernacularName.tsv from COL")
parser.add_argument("--names", help="path to NameUsage.tsv from COL")
parser.add_argument("--out", help="Path to output")
args = parser.parse_args()


def main(lang, taxonomy, vernacular, names, out):
    tax = taxidTools.read_json(taxonomy)

    vernacular_map = {}
    with open(vernacular, "r") as f:
        for line in f.readlines():
            if not line.strip():
                continue
            li = line.rstrip("\r\n").split("\t")
            if li[4] == lang:
                vernacular_map.setdefault(li[0], set()).add(li[3])  # {ID: {vernacular1, vernacular2, ...}}

    sciname_map = {}
    with open(names, "r") as f:
        for line in f.readlines():
            if not line.strip():
                continue
            li = line.rstrip("\r\n").split("\t")
            sciname_map.setdefault(li[7], set()).add(li[0])  # {sciname: {ID1, ID2, ...}}

    with open(out, "w") as fo:
        fo.write("tax_id\tscientific_name\tvernacular_names\n")
        for taxid in tax:
            sciname = tax[taxid].name
            ids = sciname_map.get(sciname, ())
            vernacular_names = {name for id in ids for name in vernacular_map.get(id, ())} or {"not available"}
            fo.write(f"{taxid}\t{sciname}\t{'; '.join(vernacular_names)}\n")


if __name__ == '__main__':
    main(
        args.lang,
        args.taxonomy,
        args.vernacular,
        args.names,
        args.out
    )
