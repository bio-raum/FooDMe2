#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import argparse
import json
import pandas as pd


parser = argparse.ArgumentParser(description="Script options")
parser.add_argument("--json", help="Path to blast report as json with delta-bitscore values")
parser.add_argument("--sample_id", help="sample name")
parser.add_argument("--output_tsv")
parser.add_argument("--output_json")
parser.add_argument("--tax_lookup", help="Path to tabular file with taxid and common english name columns")
args = parser.parse_args()


def load_tax_lookup(tax_lookup_file):
    """Load taxid to common english name mapping from file"""
    if not tax_lookup_file:
        return {}

    tax_lookup = {}
    try:
        with open(tax_lookup_file, 'r', encoding="utf-8-sig") as f:
            header = f.readline().rstrip('\r\n').split("\t")
            for line in f:
                if not line.strip():
                    continue

                parts = line.rstrip('\r\n').split('\t')
                tax_lookup[parts[0]] = parts[-1]  # taxid in first col, vernacular name in last. 

    except Exception as e:
        print(f"Warning: Could not load tax lookup file {tax_lookup_file}: {e}")

    return tax_lookup


def process_clusters(clusters):
    """Process clusters to aggregate data by taxid"""
    size, cluster_names, rank, name = {}, {}, {}, {}
    total = 0

    for cluster in clusters:
        tax_id = cluster["taxid"]
        size.setdefault(tax_id, []).append(cluster["size"])
        rank.setdefault(tax_id, cluster["rank"])
        name.setdefault(tax_id, cluster["name"])
        cluster_names.setdefault(tax_id, []).append(
            f"{cluster['query']}[{round(cluster['support'], 2)}]"
        )
        total += int(cluster["size"])

    return size, cluster_names, rank, name, total


def create_results_data(size, cluster_names, rank, name, total, sample):
    """Create the results data structure"""
    d = [{
        "sample": sample,
        "name": name[id],
        "taxid": id,
        "reads": sum([int(i) for i in size[id]]),
        "rank": rank[id],
        "proportion": round(sum([float(i) for i in size[id]]) / float(total), 4),
        "cluster_ids": "; ".join(cluster_names[id]),
    } for id in size.keys()]

    return d


def add_taxonomic_info(results, tax_lookup):
    """Add common english name and translation info to results"""
    MISSING_ENTRY = "not available"
    for entry in results:
        taxid = entry["taxid"]
        translations = tax_lookup.get(taxid, MISSING_ENTRY)
        entry["vernacular_name"] = translations


def main(json_in, sample_id, output_tsv, output_json, tax_lookup_in):
    # Load tax lookup dictionary
    tax_lookup = load_tax_lookup(tax_lookup_in)

    with open(json_in, "r", encoding="utf-8") as fi:
        j = json.load(fi)

    # Process clusters
    size, cluster_names, rank, name, total = process_clusters(j)

    # Create results data
    d = create_results_data(size, cluster_names, rank, name, total, sample_id)

    # Add taxonomic information
    add_taxonomic_info(d, tax_lookup)

    # Create and sort DataFrame
    if d:
        df = pd.DataFrame.from_records(d)
        df = df.sort_values("proportion", ascending=False)
    else:
        df = pd.DataFrame(columns=[
            "sample", "name", "taxid", "reads", "rank",
            "proportion", "cluster_ids", "common_english", "common_translated"
        ])

    with open(output_tsv, "w", encoding="utf-8", newline="") as f:
        df.to_csv(f, sep="\t", index=False)

    # Aggregate data for JSON output
    aggd = {}
    for entry in d:
        sample_name = entry["sample"]
        if sample_name not in aggd:
            aggd[sample_name] = []
        aggd[sample_name].append({k: v for k, v in entry.items() if k != "sample"})

    with open(output_json, "w", encoding="utf-8") as fo:
        json.dump(aggd, fo, indent=4, sort_keys=True)


if __name__ == '__main__':
    main(
        args.json,
        args.sample_id,
        args.output_tsv,
        args.output_json,
        args.tax_lookup,
    )
