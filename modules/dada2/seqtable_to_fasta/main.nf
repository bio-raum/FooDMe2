process DADA2_SEQTABLE_TO_FASTA {
    tag "$meta.sample_id"
    label 'short_parallel'

    conda "${moduleDir}/environment.yml"
    container "${ workflow.containerEngine == 'singularity' && !task.ext.singularity_pull_docker_container ?
        'quay.io/biocontainers/dada2-rs:0.5.0--hfa8f182_0' :
        'quay.io/biocontainers/dada2-rs:0.5.0--hfa8f182_0' }"

    input:
    tuple val(meta), path(asvs)

    output:
    tuple val(meta), path('*_ASVs.fasta')  , emit: fasta
    path 'versions.yml'                    , emit: versions

    when:
    task.ext.when == null || task.ext.when

    script:
    def args    = task.ext.args ?: ''
    def outFASTA = "\"${meta.sample_id}_ASVs.fasta\""

    """
    rc=0
    dada2-rs seq-table-to-fasta *.ASVtable.nochim.json \
        --output $outFASTA > dada2-rs.log 2>&1 || rc=\$?

    # force verbose output and error log to task log
    cat dada2-rs.log

    # On error, generate empty json
    rc=$?
    if [ "\$rc" -ne 0 ]; then
        echo "WARNING: dada2-rs failed with exit code \$rc. Writing empty output."
        touch $outFASTA
    fi

    cat <<-END_VERSIONS > versions.yml
    "${task.process}":
        dada2-rs: \$(dada2-rs -v 2>&1 | sed 's/^.*dada2-rs: //; s/ .*\$//')
    END_VERSIONS
    """
    }