## dev

### BREAKING CHANGES!

This update requires a new verison of the references (1.9). Install it with `--build_references` before running the pipeline.
  - Now fetches VernacularName.tsv and NameUsage.tsv from the latest Catalogue of Life extended archive

### Features

  - Migrated the entirety of the DADA2 workflow to use `dada2-rs`, a Rust re-implementation of DADA2. The workflow is now noticeably faster.
  - Improved error logging, reads tracking, and reporting of the DADA2 and VSEARCH worfkflows.
  - Can now provide a three-letter language code (ISO 639) to `--vernacular_lang` to have the vernacular names in the langugage of your choosing. Alternatively, providing a TSV file to `--common_names` will try to map taxids (first col) to vernacular names (last column).

### Documentation

  - Clarified some sections in the user manual

### Bugfix

  - VSERCH post-merging filtering now correctly uses the `--amplicon_max_length` and `--amplicon_min_length` parameters
  - Reverted VSEARCH worfklow using `UNOISE` to using `CLUSTER_SIZE` in order to run an identity-based clustering using the `--cluster_id` parameter, as written in the documentation.

## 1.8.1

### Features

  - Updated how `--binned_qual` works to add auto-detection if no actual binning schema is provided
  - Added a new option `--common_names` to add translated species names to reports

### Bugfix

  - Long overdue fix of the HTML report for ONT data
  - Fixed an issue with missing container image directives for docker/podman users
  - Fixed an issue where HTML reports could not be generated for IonTorrent data

## 1.8.0

### Bugfix

  - Updating Dada2 to version 1.38.0 throughout to fix missing support for binned quality scores when modelling errors
  - The --binned_qual option now requires the actual binning schema (see documentation)
  - Experimental support for ont read clustering using savont (undocumented)

### Documentation

  - Updated documentation to clarify use of binned quality scores

## 1.7.2

  - Found and corrected an issue with the installation of references
  - Changed the detection of binned read qualities to a more robust mechanism
  
## 1.7.1

  - Fixing an issue with Midori databases no longer installing after move to Zenodo
  - Updating documentation

## 1.7.0

### Methods

  - We are changing the processing of IonTorrent data for all built-in primer sets
    - Quality trimming after the primer removal uses a new set of parameters better geared towards Torrent data
    - OTU clustering is now based on Vsearch instead of Dada2 for the built-in primer sets
    - Using Vsearch cluster_unoise to cluster reads into ASVs rather than OTUs
    - The Vsearch tool chain now includes a torrent-specific step at the end to derive the final cluster sizes by mapping the original reads back to the final OTUs
    - Lowered expected error for Torrent primer sets to be capped at 10.0 for the longest amplicons

  Further adjustment may be introduced in later releases as we monitor the effects of this set of changes. 

### Documentation

- Update the technology section to clarify potential limits with IonTorrent data and FooDMe2

## 1.6.1

### Methods

  - Added the `-A` option to `fast_options` for all Illumina methods to prevent aggressive adapter detection

### Bugfix

  - Added the `-A -Q -L` options to `FASTP_METRICS` to prevent any trimming at this point of the workflow. Trimming is performed after primer detection with cutadapt.
  - Reporting read length after trimming in the Illumina Workflow now uses the correct read files.

## 1.6.0

  - Added a Nextflow version check to prevent execution with non-verified versions of Nextflow
  
### Methods

  - Improved trnlLong Method's resolution by reducing the `blast_bitscore_diff` parameter from 8 to 4

### Features

  - It is now possible to provide a complete method configuration as a JSON file with the `--params-file` argument
  - Environmental and synthetic taxa are now ignored from BLAST results
  - Environmental and synthetic taxa are now ignored for taxonomy consensus determination

### Documentation

  - Added a section on how to provide complete method configuration via JSON files. This can be used to share method that are not yet implemented as standards.

### Bugfix

  - fixed a bug leading to taxomies not being resolved by taxidtools for merged nodes after a taxonomy was pruned
  - fixed an issue where Nextflow could not stage files from NCBI ftp servers by moving downloads to a discrete process
  - fixed the HSP_merger script to correctly handle missing accession information in the BLAST database
  - fixed Groovy strict syntax errors introduced by Nextflow 26
  - fixed read counting in report for single-end data
  - added missing metrics in report for ONT
  - added missing metrics in report for non-overlapping paired-end and single-end data

## 1.5.1

### Methods

Hotfix for methods improvements:
  - 16S Insects (Hillinger): Increased `max_amplicon_size` to 192bp from 190bp and deactivated BLAST low-complexity filter
  - ITS2 plants (AGES): Modified the BLAST parameters to 90% identity, 96% query coverage, and 2 delta-bitscore.
  - tnrL plants (Little): increased BLAST consensus threshold to 0.65 from 0.51

### Documentation:

  - Method documentation is now more explicit on the Illumina read length expectations.

### Bugfix:

  - Fix a layout problem in the HTML reporting of taxonomy results
  - Corrected the warning about potentially remaining primer sequences at the 3' end of reads so that it is correctly calculated and worded. There is a risk when insert size is **lower** than the read length.
  - Fix a UID problem in the build reference workflow when using podman. Thanks to @phyden.

## 1.5.0

### **!! Breaking change !!**

THe UNITE database, while free to use does require contact information for download. For this reason we decided to end automated deployement with FooDMe2.
The database can still be used when provided as a custom database (see Documentation).

### Documentation

- Added a step-by-step installation guide (under "Help").
- Improve description of standardized methods.
- Added documentation for three plant methods.
- Added documentation regarding the use of custom databases.
- Added a disclaimer on Licensing of FooDMe2 dependencies.
- Added a section on configuring FooDMe2 to work behing proxies in the troobleshooting section.

### Methods

#### Added following methods for Illumina plant metabarcoding (experimental - validation pending):

- trnL metabarcoding of plants (Taberlet et al. 1991 and Eugster et al. 2012)
- rbcL metabarcoding of plants (Little 2013)
- ITS2 metabarcoding of plants (unpublished - primers not included)

#### Changes to existing methods:

- The `max_expected_errors` value is set to 2.5% (Illumina) or 5% (ONT and IonTorrent) of the maximum expected amplicon size. FOr Illumina this is capped at 6 to account for 2x150bp sequencing. If you use other read length, consider adapting this value.
- The `min_amplicon_size` and `max_amplicon_size` parameters were adjusted based on *in silico* barcode analysis with [BarBeQuE](https://github.com/bio-raum/BarBeQuE).

### Features

- Parrallelizing of the `DADA2_ERROR` module for a performance increase
- Now using cutadapt's ability to work with ambiguous nucleotide to remove the disambiguation step of the `CUTADAPT_WORKFLOW`.
- Reverse complementing of primer sequences is now fdone with `seqfu` instead of `fastx_tools` allowing processing of ambigugous nucleotide.
- Removed the `default` channel of all conda environments to circumvent licensing issues as far as possible.
- Improved checks on samplesheet structure.

### Bugfix

- when using `--non_overlapping`, use default values of `--min_amplicon_size 0 --max_amplicon_size 1000` for the preclustering filtering step. Sequences are filtered using user input during the `HSP_MERGING` step. Overlapping read workflow is not affected.
- prevent adapter trimming by `fastp`
- fixed cat_fastq module conda environment and docker/singularity images
- fixed fastplong module conda environment
- fixed a problem in JSON report generation when filenames contained points `.`.
- fixed reporting of taxid in the Call Support section of the Excel report

## 1.4.0

### **!! Breaking change !!**

Database version was upgraded to 1.4.

This requires a new installation of the databases. The MIDORI databases were upgraded to GB267 (from GB259).
The other databases were not modified, and can therefore be symlinked instead of a complete reinstallation (especially core_nt).

### Methods

Added following methods (experimental - validation pending):

- 16S metabarcoding of insects (Hillinger et al. 2023)
- 16S metabarcoding of fish (Dobrovolny et al. 2019; using ASU L 00.00-184 )
- COI metabarcoding of fish (Guenther et al.)
- COI metabarcoding of insects (Park et al. 2001)
- CYTB metabarcoding of fish (German ASU L 10.00-12)

Each of these primer system has a method for Illumina, IonTorrent, and Oxford Nanopore. Check the doc to learn more.

### Features

- Improved BLAST module performance by switching to serial mode.
- Reworked how the BLAST search is configured and processed for non-ovelapping data: (1) halving the value of the required query coverage for the BLAST search, (2) matching groups of BLAST hits that are on the same strand and within the span of the amplicon size (as defined by the parameters above), (3) recalculating BLAST metrics (score, bitscore, evalue, etc...) on the merged HSPs and (4) producing a consolidated BLAST report. Note that this comes with some caveats and you should consider such experimental design very carefully.
- Sequences from the MIDORI Database now retain their Genbank accession number as `GENBANKACC_COUNTER` (starting with database version 1.4)

### Bugs

- Skip SSL verification for hard-coded databses downloads as some certificates are regularly outdated.
- Proxy options can be passed on from the user's config for file staging using `HTTPS_PROXY`.
- BLAST search now correctly takes the minimal query coverage argument `--blast_qcov` into account.
- Fixed a crash occuring when trying to analyze non-overlapping data with DADA2.
- Fixed a crash occuring when trying to skip chimera detection with DADA2.
- It is now possible to use the `genbank` and `ncbi_its` databases, as well as any database without fasta file available.

## 1.3.0

### Features

- Add experimental support for ONT and IonTorrent data (not fully documented yet, check the `--help`)
- Improved error handling in the DADA2 workflow to prevent pipeline crash when few reads are available for error estimation.
- Added metadata to primer sets to simplify search
- Add nf-schema and nf-validation support: including a new improved `--help` and argument summary.
- Added new primer set profiles, these are mostly untested for now. Validation will follow in future releases.

### Reporting

- Now collecting QC filtering stats in the DADA worflow (max EE and max Ns).
- Now writting estimated error rates, obeerved transisitons, and various sequence tables in the DADA2 workflowto the results directory.
- .RDS files are not written to the results directory anymore.
- Settings used for the analysis are now part of the HTML report.
- Sample sheet is now stored in the results folder for documentation purposes

### Documentation

- Improved description of `--non_overlapping` to correctly reflect that it always tries to merge reads before joining.
- Improved output description.

### Bugs

- Fixed an error with dada2 filtering not seeing the correct trimming parameters
- Fixed an error with dada2 processing not all writing to the correct output folder
- Fixed several errors with processes not requesting the correct system resources

## 1.2.0

### Features

- The initial FASTP step (prior to primer trimming) now only perfoms adapter detection and metrics output. A new FASTP step was added after primer trimming which can be used to perform additonal trimming and filtering operations using the `--fastp_options` argument. The default value of this argument performs sliding window 3' quality trimming and filters reads absed on size (see usage documentation).
- The `--non_overlapping` option will now always try to merge reads first. Reads that cannot be merged with the provided rules (overlap size and number of mismatches for example) will be concatenated with an `N` stretch separating the forward and reverse sequences.
- Conda users will now see a message warning against conda usage in production.


### Reporting

- Improved reporting in the Excel table to help user identify potentially problematic assignements:

  - Added reporting of the cluster sequence IDs making up a taxonomic call to the Excel report
  - Added a worksheet to the Excel report detailling taxonmic call support for each cluster sequence

- Improved QC reporting of the trimming and filtering steps:

  - Added a tabset to the insert size histogram to show fragment size after primer trimming.
  - The summary table, read quality plots, and filtering barchart now show the results of the newly added FASTP step.

- Reports files should be more systematically sorted.

### Bugs

- Fix a ZeroDivisionError in the report creation when attempting to analyse a sample with no reads.

## 1.1.0

### Features

- New argument `--reads` is mutually exclusive with `--input` and takes a glob path as argument. File names are parsed with the glob pattern and paired. This allows bypassing the need for a sample-sheet. It is not recommended way to provide input data but can be helpful in many cases.

  ```
  nextflow run bio-raum/FooDMe2 -profile singularity --reads '/path/to/reads/*_R{1,2}_001.fastq.gz'
  ```

- Add the parameter `--non_overlapping` to simply concatenate R1 and R2 reads instead of merging with an overlapping sequence. This is useful in case the amplicon or seuqnce length produce reads with no overlaps.
- Add the argument `--cutadapt_trim_flex` to attempt trimming on both 5' and 3' of reads but also keep reads where only a 5' trimming was performed.

### Reporting

- Complete rework of the HTML report: now uses a fully customized markdown template.
- Disabled hard filtering of samples based on read number after the primer trimming step. Samples will now soft fail in subsequent steps (e.g. clustering) or keep going to the end.
- All samples (including) failed samples now appear in the end report. Samples where no primmer trimming or clustering could be performed are marked as fail.
- Added read counts to the excel report

### Documentation

- Added ressource usage arguments to usage documentation
- Added some information on the `--reference_base` argument in the troobleshooting section
- Added information on the new `--reads` argument
- Added information on the use of a local configuration file
- Added information on BLAST, and clustering-specific arguments

### Bugs

- Fix conda environment definition path for module DADA2:RMCHIMERA that could lead to a failure to genreate the environment for conda user depending on the channel settings.
- Actually implements chimera removal skipping behaviour for `--remove_chimera false`
- Enforce similar filtering procedure for both VSEARCH and DADA2 workflows:
  - Filtering of sequences based on expected amplicon size (`amplicon_min_size` and `amplicon_max_size`) now correctly happens **after** read merging instead on being applied to the read length.
  - Filtering based on maxEE and maxNs now happens at the read level, prior to merging for VSEARCH
  - For both Workflows, read pairs are filtered baed on MaxEE and MaxNs, then merged, then merged pairs are filtered for expected size

## 1.0.0

First release.

Re-implements FooDMe1 functions in a Nextflow pipeline. We designed FooDMe 2 to be more flexible and take away some of the complexity encountered in FooDMe 1. This not only concerns the installation procedure, which is vastly streamlined now, but also the process of configuring and starting individual analysis runs. The new implementation also maes it easier to deploy, maintain, and to add additonal functionalities in the future.
Check the [migration doc](https://bio-raum.github.io/FooDMe2/dev/help/migration/) for more info.

## 1.0.0.alpha.x

Pre-release for public test. Currently implements only 16S Illumina sequencing of Birds and Mammals prepared according to the Dobrovolny method.

Check the documentation for installation and usage.

This release is for test purposes, things will probably break and the documentation is lacking in many parts.
Should you encounter any problem or have questions, please raise an issue directly on the repository or contact the developpers directly.
