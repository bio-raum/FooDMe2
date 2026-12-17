#!/usr/bin/env python3
# -*- coding: utf-8 -*-


import argparse
import json
import gzip
from Bio import SeqIO


parser = argparse.ArgumentParser(description="Script options")
parser.add_argument("--sample_id", help="sample ID", type=str)
parser.add_argument("--fwd", help="Path to forward reads fastq", type=str)
parser.add_argument("--fwdfilt", help="Path to forward filtered reads fastq", type=str)
parser.add_argument("--merged", help="Path to merged reads fastq", type=str)
parser.add_argument("--filtered", help="Path to filtered reads fasta", type=str)
parser.add_argument("--clusters", help="Path to clusters fasta", type=str)
parser.add_argument("--clusters_filt", help="Path to size-filtered clusters fasta", type=str)
parser.add_argument("--nonchimera", help="Path to non-chimeric reads fasta", type=str)
parser.add_argument("--output", type=str)
args = parser.parse_args()


def count_reads(path, fmt="fastq", gzipped=False):
    """Count records in a FASTA/FASTQ file.

    fmt:     "fasta" or "fastq"
    gzipped: True if the file is gzip-compressed
    """
    opener = gzip.open if gzipped else open
    with opener(path, "rt") as handle:
        return sum(1 for _ in SeqIO.parse(handle, fmt))


def count_reads_from_clusters(path):
    """Count reads from a VSearch dereplicated fasta with ;size= in header"""
    path = str(path)
    n = 0
    with open(path, "rt") as handle:
        for record in SeqIO.parse(handle, "fasta"):
            if "size=" in record.id:
                n += int(record.id.split(";size=")[1])
            else:
                n += 1
    return n


def main(sample, fwd, fwdfilt, merged, filtered, clusters, clusters_filt, nonchimera, output):
    outdict = {
        sample: {
            "reads_tracking": {},
            "otus_tracking": {},
            "reads_loss": {},
        }
    }

    # Total reads
    total_reads = count_reads(fwd, fmt="fastq", gzipped=True)
    outdict[sample]["reads_tracking"]["total_reads"] = total_reads

    # filter qual
    filter_qual = count_reads(fwdfilt, fmt="fastq")
    outdict[sample]["reads_tracking"]["quality_pass"] = filter_qual
    outdict[sample]["reads_loss"]["filtered_quality"] = total_reads - filter_qual

    # Merged reads
    if merged:
        merged_reads = count_reads(merged, fmt="fastq")
    else:
        merged_reads = filter_qual
    outdict[sample]["reads_tracking"]["merging_pass"] = merged_reads
    outdict[sample]["reads_loss"]["merging_failure"] = filter_qual - merged_reads

    # Filtered length
    if filtered:
        filter_length = count_reads(filtered, fmt="fasta")
    else:
        filter_length = merged_reads
    outdict[sample]["reads_tracking"]["length_pass"] = filter_length
    outdict[sample]["reads_loss"]["filtered_length"] = merged_reads - filter_length

    # clustered
    clustered_reads = count_reads_from_clusters(clusters)
    nclusters = count_reads(clusters, fmt="fasta")
    outdict[sample]["reads_tracking"]["cluster_pass"] = clustered_reads
    outdict[sample]["reads_loss"]["cluster_fail"] = filter_length - clustered_reads
    outdict[sample]["otus_tracking"]["cluster_pass"] = nclusters

    # filtered clusters
    cluster_filt_reads = count_reads_from_clusters(clusters_filt)
    n_cluster_filt = count_reads(clusters_filt, fmt='fasta')
    outdict[sample]["reads_tracking"]["size_filtered_clusters"] = cluster_filt_reads
    outdict[sample]["reads_loss"]["size_filtered_clusters"] = clustered_reads- cluster_filt_reads
    outdict[sample]["otus_tracking"]["size_filtered_clusters"] = n_cluster_filt

    # Non-chimeric reads
    non_chimeric = count_reads_from_clusters(nonchimera)
    nclusters_non_chimeric = count_reads(nonchimera, fmt="fasta")
    outdict[sample]["reads_tracking"]["chimeras_pass"] = non_chimeric
    outdict[sample]["reads_loss"]["filtered_chimeras"] = cluster_filt_reads - non_chimeric
    outdict[sample]["otus_tracking"]["chimeras_pass"] = nclusters_non_chimeric


    # JSON output
    outdict[sample]["passing"] = outdict[sample]["reads_tracking"]["chimeras_pass"]
    outdict[sample]["not_merged"] = outdict[sample]["reads_tracking"]["total_reads"] - outdict[sample]["reads_tracking"]["merging_pass"]
    outdict[sample]["filtered"] = outdict[sample]["reads_loss"]["filtered_length"]
    outdict[sample]["chimeras"] = outdict[sample]["reads_loss"]["filtered_chimeras"]

    # And for compatibility with the parsing for HTML report
    outdict[sample]["reads_loss"]["passing"] = outdict[sample]["reads_tracking"]["chimeras_pass"]

    # Output
    with open(output, "w") as fo:
            json.dump(outdict, fo)


if __name__ == '__main__':
    main(
        args.sample_id,
        args.fwd,
        args.fwdfilt,
        args.merged,
        args.filtered,
        args.clusters,
        args.clusters_filt,
        args.nonchimera,
        args.output
    )
