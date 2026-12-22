process HELPER_DADA_STATS {
    tag "${meta.sample_id}"
    label 'short_serial'

    conda "${moduleDir}/environment.yml"
    container "${ workflow.containerEngine == 'singularity' && !task.ext.singularity_pull_docker_container ?
        'https://depot.galaxyproject.org/singularity/bioinfokit:2.1.3--pyh7cba7a3_0' :
        'quay.io/biocontainers/bioinfokit:2.1.3--pyh7cba7a3_0' }"

    input:
    tuple val(meta), path(trim_reads), path(filtjson), path(denoisingjson), path(mergejson), path(asvjson), path(chimjson)

    output:
    tuple val(meta), path('*.dada_stats.json')  , emit: json
    path 'versions.yml'                         , emit: versions

    script:
    def prefix = task.ext.prefix ?: meta.sample_id
    def sample_id = meta.sample_id

    """
    dada_stats.py --sample ${prefix} \
        --filtntrim ${filtjson} \
        --denoising ${denoisingjson} \
        --merging ${mergejson} \
        --sizefilt ${asvjson} \
        --chimfilt ${chimjson} \
        --output ${prefix}.dada_stats.json

    cat <<-END_VERSIONS > versions.yml
    "${task.process}":
        python: \$(python --version  | sed -e "s/Python //")
    END_VERSIONS
    """
}
