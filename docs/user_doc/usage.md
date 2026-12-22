# Usage information

## Running the pipeline

Please see our [installation guide](installation.md) to learn how to set up this pipeline first.

A basic execution of the pipeline looks as follows:

=== "Built-in profile"

    ``` bash
    nextflow run bio-raum/FooDMe2 \
      -profile apptainer \ # (1)!
      -r main \ # (2)!
      --input samples.tsv \
      --reference_base /path/to/references \ # (3)!
      --run_name pipeline-test \
      --primer_set amniotes_dobrovolny
    ```

    1.  In this example, the pipeline will assume it runs on a single computer with the conda engine. Available options to provision software are documented in the [installation section](installation.md).
    2.  We highly recommend pinning a release number(e.g. `-r 1.0.0`) instead of using the latest commit.
    3.  `path_to_references` corresponds to the location in which you have [installed](installation.md) the pipeline references.

=== "Site-specific profile"

    ``` bash
    nextflow run bio-raum/FooDMe2
      -profile myprofile \ # (1)!
      -r main \ # (2)!
      --input samples.tsv \
      --run_name pipeline-test \
      --primer_set amniotes_dobrovolny
    ```

    1.  In this example, both `--reference_base` and the choice of software provisioning are already set in the  configuration `lsh` and don't have to provided as command line argument. In addition, in your site-specific configuration, you can set additional site-specific parameters, such as your local resource manager, node configuration (CPU, RAM, wall time), desired cache directory for the configured package/container software etc. It is highly recommended to [set up](installation.md) such a config file.
    2.  We highly recommend pinning a release number(e.g. `-r 1.0.0`) instead of using the latest commit.

## Removing temporary data

Nextflow stores all the process data in a folder structure inside the `work` directory. All the relevant results are subsequently copied to the designated results folder (`--outdir`). The work directory is needed to resume completed or failed pipeline runs, but should be removed once you are satisified with the analysis to save space. To do so, run:

``` bash
nextflow clean -f
```

## Specifying a pipeline version

If you are running this pipeline in a production setting, you will want to lock the pipeline to a specific version. This is natively supported through nextflow with the `-r` argument:

```bash
nextflow run bio-raum/FooDMe2 -profile myprofile -r 1.0.0 <other options here>
```

The `-r` option specifies a github [release tag](https://github.com/bio-raum/FooDMe2/releases) or branch, so could also point to `main` for the very latest code release. Please note that every major release of this pipeline (1.0, 2.0 etc) comes with a new reference data set, which has the be [installed](installation.md) separately.

If you are feeling adventurous, you can also provide a specific commit hash, for example: `-r 59a710b`.

## Updating to a new release

To use a new release, you simply have to tell Nextflow to pull the last version from the source (e.g. Github):

```bash
nextflow pull bio-raum/FooDMe2
```

Then use the `-r` argument as explained above to run the workflow using the new release.

## Running a test

This pipeline has a built-in test to quickly check that your local setup is working correctly. To run it, do:

``` bash
nextflow run bio-raum/FooDMe2 -profile myprofile,test
```

where `myprofile` can either be a site-specific config file or one of the built-in [profiles](installation.md#software-provisioning). This test requires an active internet connection to download the test data. 

## Command-line option

### Basic options

`--binned_qual` [ default = false ]

:   Base qualitites are binned (e.g. NexSeq 2000, MiSeq i100, etc). This option has two different modes. 

    1) Automatically determine binning, i.e. do not specify the actual binning schema

    For example:

    ```bash
    nextflow run bio-raum/FooDMe2 -r 1.7.5 \\
    -profile my_profile \\
    --input samples.tsv \\
    --binned_qual [other options here]
    ```
    
    Please understand that this mode cannot be guaranteed to always detect the true binning as it can only go by what quality bins it sees in the first 10.000 reads.

    2) Specify the actual binning used (if the automatic detection does not correctly find the real binning)

    For example, assuming the basecaller used phred scores 12, 24 and 40 for binning

    ```bash
    nextflow run bio-raum/FooDMe2 -r 1.7.5 \\
    -profile my_profile \\
    --input samples.tsv \\
    --binned_qual "12,24,40"` [other options here]
    ```

    Binning schemas may change over time as the basecaller is updated, please check which binning was actually used with the manufacturer and/or software settings in your sequencer. 

    !!! tip Performance

        Please be aware that running with binned qualities is going to create a (potentially significant) performance cost on the error modelling. 

`--input samples.tsv` [default = null]

:   This pipeline expects a TSV-formatted sample sheet (tabulation-delimited text file) to properly pull various meta data through the processes. The required format looks as follows:

    ```TSV
    sample  fq1 fq2
    S100    /path/to/S100_R1.fastq.gz   /path/to/S100_R2.fastq.gz
    ```

    !!! note Single-end sequences

        To provide Single-end sequencing data, simply leave the `fq2` field empty.

    If the pipeline sees more than one set of reads for a given sample ID (i.e. from multi-lane sequencing runs), it will concatenate them automatically at the appropriate time.

    This option is the preferred way to provide data to FooDMe2 and it is mutually exclusive with `--reads`.

    !!! tip Automated sample sheet generation

        If you want to automatically generate sample sheets from files in a folder, you can use a companion pipeline of FooDMe2:

        ```bash
        nextflow run bio-raum/samplesheet -profile myprofile --input /path/to/folder
        ```

        The folder should contain reads with the extension .fastq.gz or .fq.gz. The pipeline will try to guess the proper grouping rules, but please check the resulting file (results/samples.tsv) for correctness. 

`--reads` [ default = null ]

:    This option is an alternative (but discouraged!) way to load data into FooDMe2 and expects a wildcard pattern to specify the location of files and how to group them. 

    Given a set of paired-end reads:

    ```
    Libary1-S01_R1_001.fastq.gz
    Libary1-S01_R2_001.fastq.gz
    Libary2-S02_R1_001.fastq.gz
    Libary2-S02_R1_001.fastq.gz
    ```

    data can be loaded like so (note the single-quotes around the search pattern!):

    ```
    nextflow run bio-raum/FooDMe2 -profile singularity --reads '/path/to/reads/*_R{1,2}_001.fastq.gz'
    ```

    which will be interpreted as two samples, Library1-S01 and Library2-S02, in paired-end configuration. It avoids having to create a samplesheet, but requires a well-constructed wildcard pattern to correctly match all the data as well as provides essentially no options to specifically name your samples or group reads across lanes. Read more about the underlying logic and options [here](https://www.nextflow.io/docs/latest/reference/channel.html#fromfilepairs).

    Here are a few examples for common file naming patterns:

    === "Illumina"

        Illumina paired-end file naming follows the convention:

        ```
        SampleName_SX_LYYY_R1_001.fastq.gz
        SampleName_SX_LYYY_R2_001.fastq.gz
        ```

        Where SX is the sample number and LYYY the lane number.
        These names can be parsed with the following pattern:

        ```
        '/path/to/reads/*_R{1,2}_001.fastq.gz'
        ```

        resulting in sample names being parsed as `SampleName_SX_LYYY`. However, as mentioned, there is no way to parse common sample names across lanes so you would need to merge multi-lane reads before using this input approach.

    === "SRA/ENA"

        Data downloaded from online archives like SRA or ENA follow the convention:

        ```
        SampleName_1.fastq.gz
        SampleName_2.fastq.gz
        ```

        Which can be parsed with:

        ```
        '/path/to/reads/*_{1,2}.fastq.gz'
        ```

    === "Single-end data"

        Collecting single-end data is also possible and fairly straightforward:

        ```
        '/path/to/reads/*.fastq.gz'
        ```

`--reference_base` [default = null ]

:   The location where the pipeline references are installed on your system. This will typically be pre-set in your site-specific config file and is only needed when you run without one.

    See our [installation guide](installation.md) to learn how to install the references permanently on your system.

`--outdir results` [default = results]

:   The location where the results are stored. Usually this will be `results` in the location from where you run the nextflow process. However, this option also accepts any other path in your file system(s).

`--run_name Fubar` [default = null]

:   A mandatory name for this run, to be included with the result files.

### Vernacular names

`--vernacular_lang` [ default = 'eng' ]

:   Provide a three-letter language code (ISO 639) to output vernacular taxa names in the outputs.
    The names are extracted for the [Catalogue of Life database](https://www.catalogueoflife.org) and are available for a very large choice of languages. Taxa coverage can vary a lot between according to languages and families. Check the `--common_names` option for an alternative.

`--common_names` [ default = null]

:   An optional lookup table to annotate results with common species names (in your language of choice). The table requires the following TSV format to work:

    | tax_id | scientific_name | common_name | translation |
    | ------ | --------------- | ----------- | ----------- |
    | 1234   | Equus unicornis | Unicorn | Einhorn |

    We do not provide official dictionaries for this command line option. If you wish to create your own list, you can look, for example, at [GBIF](https://www.gbif.org/) and combine the information from the venacular lookup table with e.g. a LLM (large-language model) to provide additional translations. 

    For the English and  German languages, we include a proof-of-principle produced in this manner with this code base under `assets/translations_EN.tsv` and `assets/translations_DE.tsv`.

    Providing this parameter will override the `--vernacular_lang` parameter.

### PCR primers

`--list_primers` [ default = false]

:   Get a list of pre-configured primer sets.

    ```bash
    nextflow run bio-raum/FooDMe2 --list_primers
    ```

    You can additionally narrow down the resulting list by specifying a target gene (e.g. 16S) or a sequencing technology (e.g. Illumina) to only get matching sets.

    ```bash
    nextflow run bio-raum/FooDMe2 --list_primers 16S
    ```

`--primer_set` [default = null]

:   The name of the pre-configured primer set to use for read clipping. More sets will be added over time

    Available options [here](../methods/methods.md).

    A list of pre-configured primer sets is also available from the pipeline directly, with `--list_primers`

`--primers_fa` [default = null]

:   If you do not wish to use a pre-configured primer set, you can alternatively provide primer sequences in FASTA format. This option requires `--db` or `--blast_db` to choose the appropriate database to compare your data against.
    Please make sure that your primer sequences only contain [IUPAC-compliant](https://www.bioinformatics.org/sms/iupac.html) bases.

### Database

Databases for taxonomic assignment can be specified in one of two ways - from the pre-installed references or as a user-supplied option.

`--list_dbs`

:   You can get a list of available databases and their origin as follows:

    ```bash
    nextflow run bio-raum/FooDMe2 --list_dbs
    ```

`--db` [default = null]

:   Use a pre-installed database (recommended!). Available options are (common choices in bold):

    | name | source |
    | ---- | ------ |
    | a6 | Midori |
    | a8 | Midori |
    | **srna** | Midori |
    | **lrna** | Midori |
    | **co1** | Midori |
    | co2 | Midori |
    | co3 | Midori |
    | **cytb** | Midori |
    | **genbank** | NCBI |
    | ncbi_its | NCBI |
    | nd1 | Midori |
    | nd2 | Midori |
    | nd3 | Midori |
    | nd4l | Midori |
    | nd5 | Midori |
    | nd6 | Midori |
    | **refseq** | RefSeq |

    The underlying databases are obtained from [Midori](https://www.reference-midori.info/) and [NCBI](https://ftp.ncbi.nlm.nih.gov/blast/db).

`--blast_db` [ default = null]

:   Provide your own blast database. This requires that the database has valid taxonomy IDs included and should only be attempted by experienced users. Databases must be created with the options `--parse_seqids` and `--taxid_map` using the NCBI taxonomy.

`--taxid_filter` [ default = null ]

:   In case you do not use a pre-configured [primer_set](#pcr-primers) or wish to use it against a different taxonomic group, you will have to tell the pipeline a taxonomic group you wish to screen. The argument must be an ID from the [NCBI taxonomy](https://www.ncbi.nlm.nih.gov/taxonomy). Some common examples are:

    | Taxonomic group | NCBI ID |
    | --------------- | ------- |
    | Amniotes        | 32524   |
    | Mammals         | 40674   |
    | Insects         | 50557   |
    | Teleost fishes  | 32443   |

    Please note that the higher the node (i.e. the broader the search space), the more RAM will be required. This is not a concern for the single gene databases (e.g. Midori), but will be a significant factor when screening against GenBank NT. If you need to use GenBank NT and find that your jobs crash due to an out-of-memory error, consider using a shallower taxonomic node. 

## Advanced options

### Benchmarking

It is possible to benchmark the pipelines performance against a set of known samples (e.g. for validation).
Therefore, predicted and expected components will be matched in a 'least distance' manner. A match will be deemed positive if the last common ancestor of both components
is at a maximum given rank and it's predicted (and expected) proportion in the sample is at least at a certain threshold.

Benchmarking is activated by providing following arguments:

`--ground_truth` [default = false]

:   Path to a tab-delimited text file giving expected sample composition. The file must be formatted as follows:

    ```TSV
    sample	taxid	proportion
    S100	9303	0.9
	S100	9013	0.1
	S200	9303	0.8
	S200	9313	0.2
    ```

    - `sample`: Sample name
    - `taxid`:Taxonomic identifier 
    - `proportion`: Expected proportion in the [0-1] interval, **not** in percent

`--benchmark_rank` [default = 'genus']

:   Maximum rank for a predicted match to be positive

`--benchmark_cutoff` [default = 0.001]

:   Minimum proportion to be considered predicted

### PCR primer trimming

Some possible usage examples:

=== "Default"

    ```bash
    nextflow run bio-raum/FooDMe2 -profile standard,conda --input samples.csv \\
    --primer_set amniotes_dobrovolny \\
    --run_name cutadapt-test
    ```

    This example uses a built-in primer set to perform primer removal.

=== "Custom primers"

    ```bash
    nextflow run bio-raum/FooDMe2 -profile standard,conda --input samples.csv \\
    --primers_fa my_primers.fasta \\
    --db srna \\
    --run_name cutadapt-test
    ```

    This example uses your custom primers, performs PCR primer site removal with cutadapt and performs taxonomic profiling against the srRNA database.

=== "Trim 3' ends"

    ```bash
    nextflow run bio-raum/FooDMe2 -profile standard,conda --input samples.csv \\
    --primer_set amniotes_dobrovolny \\
    --cutadapt_trim_3p \\
    --run_name cutadapt-test
    ```
    This example will additionally reverse complement your primer sequences and check for primer binding sites at both ends of each read.

`--cutadapt_trim_3p` [ default = false ]

:   Use this option if you know that your read length is as long or longer than your PCR product. In this case, the reads will carry both the forward and reverse primer site - something that Cutadapt will normally fail to detect.

`--cutadapt_trim_flex` [ default = false ]

:   Similar to `--cutadapt_trim_3p` but performs **optional** trimming on the 3' end. Usefull if you expect a mix of amplicons longer and shorter than the read length.

`--store_reads` [ default = false ]

:   Emit the primer-trimmed reads into the result folder. This option is mostly useful to debug errors that are related to failed primer site removal. This option is set to false by default to save storage space.

`--cutadapt_options` [ default = "" ]

:   Any additional options you feel should be passed to [Cutadapt](https://cutadapt.readthedocs.io/en/stable/reference.html#command-line-options). Use at your own risk.

### Read trimming

`--fastp_options` [ default = "-l 50 -3 --cut_tail_window_size 4 --cut_tail_mean_quatlity 25"]

:   Options for basic read trimming using [fastP](https://github.com/OpenGene/fastp?tab=readme-ov-file#input-and-output). You can overwrite the defaults if your data requires
it. Make sure to re-set any options you want to keep. 

### Clustering configuration

`--amplicon_min_length` [ default = 70 ]

:   The minimum size an amplicon is expected to have. Data that falls below this threshold will be discarded. This option does not need to be touched for pre-configured primer profiles.

`--amplicon_max_length` [ default = 100 ]

:   The maximum size an amplicon is expected to have. Data that lies above this threshold will be discarded. This option does not need to be touched for pre-configured primer profiles.

`--non_overlapping` [ default = false]

:   Flag to signal that forward and reverse reads are not expected to overlap. The workflow will always try to join reads but if the `non_overlapping` flag is set, a short N spacer will be added between the forward and reverse read sequences that cannot be merged. Works for both VSEARCH and DADA2 with paired-end reads. This is useful in case long amplicons and/or short sequencing reads lead to R1 and R2 having no overlap.

    !!! warning "Non-overlapping reads and BLAST"

        Concatenation of non-overlapping reads with a N spacer still allows BLAST to find most similar sequences based on local alignment.
        In most cases each half of the query will produce an independent local alignement. This is handled in FooDMe2 by: (1) halving the value of the required query coverage for the BLAST search, (2) matching groups of BLAST hits that are on the same strand and within the span of the amplicon size (as defined by the parameters above), (3) recalculating BLAST metrics (score, bitscore, evalue, etc...) on the merged HSPs and (4) producing a consolidated BLAST report. Note that this comes with some caveats and you should consider such experimental design very carefully.

`--vsearch` [ default = false ]

:   The default tool to compute OTUs/ASVs is DADA2. Use this option to run VSEARCH instead (short reads only).

`--vsearch_min_cov` [ default = 5 ]

:   The minimum amount of coverage required for an OTU to be created from the read data.

`--vsearch_cluster_id` [ default = 98 ]

:   The percentage similarity for ASUs to be collapsed into OTUs. If you set this to 100, ASUs will not be collapsed at all, which will generate a higher resolution call set at the cost of added noise. In turn, setting this value too low may collapse separate species into "hybrid" OTUs.
	The default of 98 seems to work quite well for our data, but will occasionally fragment individual taxa into multiple OTUs if sequencing error rate is high. For the TSV output, OTUs with identical taxonimic assignments will be counted as one, whereas the JSON output leaves this step to the user.

`--remove_chimera` [ default = true ]

:   Toggle chimera filtering step on or off.

`--max_expected_errors` [ default = 2.0 ]

:   Maximum allowed amount of expected errors in reads.

`--max_ns` [ default = 0 ]

:   Maximum allowed number of undetermined ('N') nucleotides in reads.

`--merging_max_mismatch` [ default = 1 ]

:   Maximum allowed number of mismatches in the overlap region for read merging. Only for paired-end reads.

### BLAST configuration

`--blocklist`

:   Provide a list of NCBI taxonomy IDs (one per line) that should be masked from the BLAST database (and thus the result). FooDMe2 uses a built-in [block list](https://raw.githubusercontent.com/bio-raum/FooDMe2/main/assets/blocklist.txt) - but you can use this option to overwrite it, if need be. A typical use case would be a list of taxa that you know for a fact to be false positive hits. Consider merging your list with the built-in block list to make sure you mask previously identified problematic taxa. 

`--disable_low_complexity` [ default = false]

:   By default, Blast with filter/main low complexity sequences. If your amplicons have very low complexity, you may wish to set this option to disable the masking of low complexity motifs. Effectively deactivates DUST fileter and soft masking.

	```bash
	nextflow run bio-ram/FooDMe2 
	-profile apptainer \
	--input samples.tsv \
	--disable_low_complexity ...
	```

`--blast_evalue` [ default = "1e-20" ]

:   Maximal e-value of BLAST results

`--blast_qcov` [ default = "100" ]

:   Amount of the query that has to be covered by a BLAST hit, in percent.

`--blast_perc_id` [ default = "97" ]

:   Minimal identity level between query and BLAST hit, in percent

`--blast_bitscore_diff` [ default = 4 ]

:   Maximal difference between the best BLAST hit's bitscore and the other hits to be kept.

`--blast_min_consensus` [ default = 0.51 ]

:   Minimal consensus level between all BLAST results for a given query to be assigned to a taxonomic node.

`--blast_task` [ default = 'megablast']

:   BLAST algorithm to use. Use 'blastn' for very short amplicons (<~30 nt). Since 'megablast' word size is 28nt is will likely not return results for amplicons shorter than that. In this case prefer 'blastn' that has a word size of 11.

### ONT options

Pipeline options specifically for ONT data. 

`--ont_clustering` [ default = false ]

:   Generate ONT OTUs using read clustering with [SAVONT](https://github.com/bluenote-1577/savont). Else, OTUs will be generated using a mapping-based approach. Note that some databases can only be used when setting `--ont_clustering` to true. 