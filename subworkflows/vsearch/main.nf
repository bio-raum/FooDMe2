/*
Include Modules
*/
include { VSEARCH_FASTQMERGE }          from './../../modules/vsearch/fastqmerge'
include { VSEARCH_FASTQMERGE as VSEARCH_FASTQMERGE_FOR_JOIN } from './../../modules/vsearch/fastqmerge'
include { VSEARCH_FASTQJOIN }           from './../../modules/vsearch/fastqjoin'
include { VSEARCH_DEREPFULL }           from './../../modules/vsearch/derep'
include { VSEARCH_FASTQFILTER }         from './../../modules/vsearch/fastqfilter'
include { VSEARCH_FASTQFILTER_READS }   from './../../modules/vsearch/fastqfilter_reads'
include { VSEARCH_CLUSTER_SIZE  }       from './../../modules/vsearch/cluster_size'
include { VSEARCH_SORTBYSIZE }          from './../../modules/vsearch/sortbysize'
include { VSEARCH_UCHIME_DENOVO }       from './../../modules/vsearch/uchime/denovo'
include { HELPER_VSEARCH_STATS }        from './../../modules/helper/vsearch_stats'

workflow VSEARCH_WORKFLOW {
    take:
    reads

    main:

    /*
    Set default channels
    */
    ch_versions = channel.from([])
    ch_qc_files = channel.from([])
    ch_reporting = channel.from([])
    ch_otus_clean = channel.from([])

    ch_reporting = reads
    /*
    Quality filtr fastq prior to merging
    */
    VSEARCH_FASTQFILTER_READS(
        reads
    )
    ch_reporting = ch_reporting.join(VSEARCH_FASTQFILTER_READS.out.reads)
    /*
    Find paired-end files
    */
    VSEARCH_FASTQFILTER_READS.out.reads.branch { m,_r ->
        paired: !m.single_end
        unpaired: m.single_end
    }.set { ch_trimmed_reads }

    
    /*
    Merge PE files
    */
    if (params.non_overlapping) {
        // Join reads when reads are not overlapping
        // this should be avoided by using longer read lengths!

        // First, all mergable reads are merged
        VSEARCH_FASTQMERGE_FOR_JOIN(
            ch_trimmed_reads.paired.map { m, r -> [m, r[0], r[1]] }
        )
        ch_merged_reads = VSEARCH_FASTQMERGE_FOR_JOIN.out.fastq

        // then all unmergable reads are joined
        VSEARCH_FASTQJOIN(
            VSEARCH_FASTQMERGE_FOR_JOIN.out.unmerged_reads
        )

        ch_joined_reads = VSEARCH_FASTQJOIN.out.fastq
        ch_versions = ch_versions.mix(VSEARCH_FASTQJOIN.out.versions)

        // Combine merged and joined reads into one fastq file
        // this loses us the meta hash, but we get it back later...
        ch_merged_reads
        .mix(ch_joined_reads)
        .collectFile { meta, fastq ->
            [ "${meta.sample_id}.combined.fastq", fastq ]
        }.map { fastq ->
            [ fastq.simpleName ,fastq]
        }.set { ch_all_reads }

        // Rejoin the merged reads with the meta hash
        ch_trimmed_reads.paired.map { m,_r -> 
            [ m.sample_id, m]
        }.join(ch_all_reads).map { _key,m,f ->
            [ m,f ]
        }.set { ch_merged_reads }

    } else {
        // merge overlapping reads - this should be the default
        VSEARCH_FASTQMERGE(
            ch_trimmed_reads.paired.map { m, r -> [m, r[0], r[1]] }
        )
        ch_versions = ch_versions.mix(VSEARCH_FASTQMERGE.out.versions)
        ch_merged_reads = VSEARCH_FASTQMERGE.out.fastq
    }

    /*
    paired and unpaired reads after optional merging and read name tagging
    we now have [ meta, fastq ]
    */
    ch_merged_reads = ch_merged_reads.mix(ch_trimmed_reads.unpaired)

    ch_reporting = ch_reporting.join(ch_merged_reads, remainder: true) // add to reporting for vsearch stats, single-end reads will yield null here
    
    /*
    Filter merged reads by length
    This is not ideal and could be improved!
    */
    VSEARCH_FASTQFILTER(
        ch_merged_reads
    )
    ch_versions = ch_versions.mix(VSEARCH_FASTQFILTER.out.versions)
    ch_reporting = ch_reporting.join(VSEARCH_FASTQFILTER.out.fasta)

    /*
    Dereplicate the filtered reads
    */
    VSEARCH_DEREPFULL(
        VSEARCH_FASTQFILTER.out.fasta
    )
    ch_versions = ch_versions.mix(VSEARCH_DEREPFULL.out.versions)

    /*
    Cluster dereplicated sequences
    */
    VSEARCH_CLUSTER_SIZE(
        VSEARCH_DEREPFULL.out.fasta
    )
    ch_versions = ch_versions.mix(VSEARCH_CLUSTER_SIZE.out.versions)
    ch_reporting = ch_reporting.join(VSEARCH_CLUSTER_SIZE.out.fasta)

    /*
    Remove clusters below minimum size
    */
    VSEARCH_SORTBYSIZE(
        VSEARCH_CLUSTER_SIZE.out.fasta
    )
    ch_otus = VSEARCH_SORTBYSIZE.out.fasta
    ch_versions = ch_versions.mix(VSEARCH_SORTBYSIZE.out.versions)
    ch_reporting = ch_reporting.join(VSEARCH_SORTBYSIZE.out.fasta)

    /*
    Detect chimeras denovo and remove from OTU set
    If we do not want to detect chimeria, we short-circuit this step
    and just pass the filtered fasta file; the reporting script has been updated
    to be able to deal with that. 
    */
    VSEARCH_UCHIME_DENOVO(
        ch_otus
    )
    ch_versions = ch_versions.mix(VSEARCH_UCHIME_DENOVO.out.versions)
    ch_otus_clean = VSEARCH_UCHIME_DENOVO.out.fasta
    ch_reporting = ch_reporting.join(VSEARCH_UCHIME_DENOVO.out.fasta)

    /*
    Clustering statistics
    Input should be: [meta, fastq, merged, filtered, nonchimera]
    merged may be null for single-end reads
    */
    HELPER_VSEARCH_STATS(
        ch_reporting
    )
    ch_qc_files = ch_qc_files.mix(HELPER_VSEARCH_STATS.out.json)
    
    emit:
    versions = ch_versions
    otus = ch_otus_clean
    stats = HELPER_VSEARCH_STATS.out.json
    qc = ch_qc_files
    }
