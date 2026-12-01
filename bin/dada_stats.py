#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Collect dada2-rs read processing statistics in a JSOn report
"""

import argparse
import json


parser = argparse.ArgumentParser(description="Script options")
parser.add_argument("--sample", help="sample_name")
parser.add_argument("--filtntrim", help="JSON filtering report")
parser.add_argument("--denoising", nargs='+', help="JSON denoising report")
parser.add_argument("--merging", help="JSON merging report")
parser.add_argument("--sizefilt", help="JSON ASV-length filtering report")
parser.add_argument("--chimfilt", help="JSON chimera detection report")
parser.add_argument("--output", help="Path to JSON output")
args = parser.parse_args()


def safe_read_json(file_path):
    try:
        with open(file_path, "r") as fi:
            j = json.load(fi)
    except ValueError:
        j = {}
    return j


def main(sample, filtntrim, denoising, merging, sizefilt, chimfilt, output):
    outdict = {
        sample: {
            "reads_tracking": {},
            "asvs_tracking": {},
            "reads_loss": {},
        }
    }
    
    # filtntrim
    j = safe_read_json(filtntrim)
    outdict[sample]["reads_tracking"]["total_reads"] = j.get("reads_in", 0)
    outdict[sample]["reads_tracking"]["quality_pass"] = j.get("reads_out", 0)
    outdict[sample]["reads_loss"]["filtered_quality"] = j.get("reads_in", 0) - j.get("reads_out", 0)

    # denoising - there can be 1 or 2 files
    # Taking the min number of ASV and reads here
    total_reads_values = []
    num_asvs_values = []

    for denoising_file in denoising:
        j = safe_read_json(denoising_file)
        total_reads_values.append(j.get("total_reads", 0))
        num_asvs_values.append(j.get("num_asvs", 0))

    outdict[sample]["reads_tracking"]["denoising_pass"] = min(total_reads_values)
    outdict[sample]["asvs_tracking"]["denoising_pass"] = min(num_asvs_values)
    outdict[sample]["reads_loss"]["denoising_failure"] = outdict[sample]["reads_tracking"]["quality_pass"] - min(total_reads_values)

    # merging
    j = safe_read_json(merging)

    jsamples = j.get("samples", [])
    if jsamples:
        jdict = jsamples[0]
        outdict[sample]["reads_tracking"]["paired_reads"] = jdict.get("total_pairs", 0)
        outdict[sample]["reads_tracking"]["merging_pass"] = jdict.get("accepted_pairs", 0)
        outdict[sample]["asvs_tracking"]["merging_pass"] = jdict.get("num_merged", 0)
        outdict[sample]["reads_loss"]["unpaired"] = outdict[sample]["reads_tracking"]["denoising_pass"] - jdict.get("total_pairs", 0)
        outdict[sample]["reads_loss"]["merging_failure"] = jdict.get("total_pairs", 0) - jdict.get("accepted_pairs", 0)
    else:
        outdict[sample]["reads_tracking"]["paired_reads"] = j.get("total_reads", 0)
        outdict[sample]["reads_tracking"]["merging_pass"] = j.get("total_reads", 0)
        outdict[sample]["asvs_tracking"]["merging_pass"] = j.get("num_asvs", 0)
        outdict[sample]["reads_loss"]["unpaired"] = outdict[sample]["reads_tracking"]["denoising_pass"] - j.get("total_reads", 0)
        outdict[sample]["reads_loss"]["merging_failure"] = j.get("total_reads", 0) - j.get("total_reads", 0)

    # sizefilt
    j = safe_read_json(sizefilt)
    counts = j.get("counts", [[0]])[0]
    outdict[sample]["reads_tracking"]["length_pass"] = sum([int(c) for c in counts])
    outdict[sample]["asvs_tracking"]["length_pass"] = len(j.get("sequences", []))
    outdict[sample]["reads_loss"]["filtered_length"] = outdict[sample]["reads_tracking"]["merging_pass"] - outdict[sample]["reads_tracking"]["length_pass"]

    # chimfilt
    j = safe_read_json(chimfilt)
    counts = j.get("counts", [[0]])[0]
    outdict[sample]["reads_tracking"]["chimeras_pass"] = sum([int(c) for c in counts])
    outdict[sample]["asvs_tracking"]["chimeras_pass"] = len(j.get("sequences", []))
    outdict[sample]["reads_loss"]["filtered_chimeras"] = outdict[sample]["reads_tracking"]["length_pass"] - outdict[sample]["reads_tracking"]["chimeras_pass"]

    # For compatibility with Vsearch report:
    outdict[sample]["passing"] = outdict[sample]["reads_tracking"]["chimeras_pass"]
    outdict[sample]["not_merged"] = outdict[sample]["reads_tracking"]["total_reads"] - outdict[sample]["asvs_tracking"]["merging_pass"]
    outdict[sample]["filtered"] = outdict[sample]["reads_loss"]["filtered_length"] 
    outdict[sample]["chimeras"] =  outdict[sample]["reads_loss"]["filtered_chimeras"]

    # And for compatibility with the parsing for HTML report
    outdict[sample]["reads_loss"]["passing"] = outdict[sample]["reads_tracking"]["chimeras_pass"]

    # Output
    with open(output, "w") as fo:
         json.dump(outdict, fo)


if __name__ == '__main__':
    main(
        args.sample,
        args.filtntrim,
        args.denoising,
        args.merging,
        args.sizefilt,
        args.chimfilt,
        args.output,
    )
