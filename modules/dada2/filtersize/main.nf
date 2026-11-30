process DADA2_FILTERSIZE {
    tag "$meta.sample_id"
    label 'medium_serial'

    conda "${moduleDir}/environment.yml"
    container "${ workflow.containerEngine == 'singularity' && !task.ext.singularity_pull_docker_container ?
        'quay.io/biocontainers/dada2-rs:0.5.0--hfa8f182_0' :
        'quay.io/biocontainers/dada2-rs:0.5.0--hfa8f182_0' }"

    input:
    tuple val(meta), path(seqtab)

    output:
    tuple val(meta), path('*.ASVtable.json')     , emit: seqtable
    path 'versions.yml'                          , emit: versions

    when:
    task.ext.when == null || task.ext.when

    script:
    def args    = task.ext.args ?: ''
    def outJSON = "\"${meta.sample_id}.ASVtable.json\""
    """
    rc=0
    dada2-rs make-sequence-table *.merged.json $args \
        --order-by "abundance" \
        --output $outJSON > dada2-rs-1.log 2>&1 || rc=\$?
    
    # force verbose output and error log to task log
    cat dada2-rs-1.log
    
    # On error, generate empty json
    rc=$?
    if [ "\$rc" -ne 0 ]; then
        echo "WARNING: dada2-rs failed with exit code \$rc. Writing empty output."
        touch $outJSON
    fi

    cat <<-END_VERSIONS > versions.yml
    "${task.process}":
        dada2-rs: \$(dada2-rs -v 2>&1 | sed 's/^.*dada2-rs: //; s/ .*\$//')
    END_VERSIONS
    """
}
