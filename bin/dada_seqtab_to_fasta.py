#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Convert seqtab into vsearch-style fasta
"""

import argparse
import json


parser = argparse.ArgumentParser(description="Script options")
parser.add_argument("--seqtab", help="seqtab json")
parser.add_argument("--fasta", help="Path to fasta output")
args = parser.parse_args()


def safe_read_json(file_path):
    try:
        with open(file_path, "r") as fi:
            j = json.load(fi)
    except ValueError:
        j = {}
    return j


def main(seqtab, fasta):
    j = safe_read_json(seqtab)
    records = []
    
    counts = j.get("counts", [[]])[0]
    seqs = j.get("sequences", [])
    
    for i in range(len(seqs)):
        records.append(f">ASV_{i+1};size={counts[i]}\n{seqs[i]}\n")

    with open(fasta, "w") as fo:
        for r in records:
            fo.write(r)


if __name__ == '__main__':
    main(
        args.seqtab,
        args.fasta,
    )
