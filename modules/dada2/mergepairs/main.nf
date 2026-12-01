process DADA2_MERGE_PAIRS {
    tag "$meta.sample_id"
    label 'short_parallel'

    conda "${moduleDir}/environment.yml"
    container "${ workflow.containerEngine == 'singularity' && !task.ext.singularity_pull_docker_container ?
        'quay.io/biocontainers/dada2-rs:0.5.0--hfa8f182_0' :
        'quay.io/biocontainers/dada2-rs:0.5.0--hfa8f182_0' }"

    input:
    tuple val(meta), path(filtered), path(denoised)

    output:
    tuple val(meta), path('*.merged.json')  , emit: mergers
    path 'versions.yml'                     , emit: versions

    when:
    task.ext.when == null || task.ext.when

    script:
    def args    = task.ext.args ?: ''
    def prefix  = task.ext.prefix ?: meta.sample_id
    def outJSON = "\"${meta.sample_id}.merged.json\""

    if (meta.single_end) {
        """
        # Nothing to merge, copying the dada json into a merged json for the seqtable module
        cp *.dada.json $outJSON

        cat <<-END_VERSIONS > versions.yml
        "${task.process}":
            dada2-rs: \$(dada2-rs -v 2>&1 | sed 's/^.*dada2-rs: //; s/ .*\$//')
        END_VERSIONS
        """
    } else {
        """
        rc=0
        dada2-rs merge-pairs $args \
            --fwd-dada ${prefix}_1.dada.json \
            --rev-dada ${prefix}_2.dada.json \
            --fwd-fastq ${prefix}_1.filt.fastq.gz \
            --rev-fastq ${prefix}_2.filt.fastq.gz \
            --output $outJSON $args\
            --threads $task.cpus \
            --verbose > dada2-rs.log 2>&1 || rc=\$?
        
        # force verbose output and error log to task log
        cat dada2-rs.log

        # On error, generate empty json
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
}