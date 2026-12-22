process HELPER_VERNACULAR_MAPPING {
    tag 'Translations'
    label 'short_serial'

    conda "${moduleDir}/environment.yml"
    container 'gregdenay/taxidtools:3.2.1'

    input:
    tuple path(vernacular), path(names), path(taxonomy) // taxonomy.json, VernacularName.tsv and NameUsage.tsv from the COL
    val(lang)  // language code

    output:
    path('*.tsv')       , emit: tsv
    path 'versions.yml' , emit: versions

    script:
    tsv='vernacular_names.tsv'
    """
    vernacular_mapping.py --lang $lang \\
        --taxonomy $taxonomy \\
        --vernacular $vernacular \\
        --names $names \\
        --out $tsv

    cat <<-END_VERSIONS > versions.yml
    "${task.process}":
        python3: \$(python3 --version  | sed -e "s/Python //")
    END_VERSIONS
    """
}
