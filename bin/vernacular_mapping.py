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
            l = line.split("\t")
            if l[4] == lang:
                vernacular_map.setdefault(l[0], set()).add(l[3])  # {ID: {vernacular1, vernacular2, ...}}

    sciname_map = {}
    with open(names, "r") as f:
        for line in f.readlines():
            l = line.split("\t")
            sciname_map[l[7]] = l[0]  # {sciname: ID}

    with open(out, "w") as fo:
        fo.write("tax_id\tscientific_name\tvernacular_names\n")
        for taxid in tax:
            sciname = tax[taxid].name
            id = sciname_map.get(sciname, None)
            if id:
                vernacular_names = vernacular_map.get(id, ["not available"])
            else:
                vernacular_names = ["not available"]
            fo.write(f"{taxid}\t{sciname}\t{'; '.join(vernacular_names)}\n")


if __name__ == '__main__':
    main(
        args.lang,
        args.taxonomy,
        args.vernacular,
        args.names,
        args.out
    )
