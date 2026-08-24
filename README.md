# virsorter2

`virsorter2` packages [VirSorter2](https://github.com/jiarong/VirSorter2) for
TAFFISH. VirSorter2 uses multiple expert-guided classifiers to identify diverse
DNA and RNA viral sequences in assembled sequence data.

Package identity:

- name: `virsorter2`
- command: `taf-virsorter2`
- kind: `tool`
- version: `2.2.4-r1`
- image: `ghcr.io/taffish/virsorter2:2.2.4-r1`
- TAFFISH package license: Apache-2.0
- upstream license: GPL-2.0-or-later
- native platforms: `linux/amd64`, `linux/arm64`

## What This App Packages

The default command is the VirSorter2 `virsorter` CLI. The image installs the
exact Bioconda `virsorter 2.2.4` build 2 package, its compatible Python and
Snakemake stack, and the external executables used by the public workflows.
The upstream source archive, runtime package, and their checksums are pinned.

`virsorter2-download-db` is the TAFFISH database installer for the fixed
VirSorter2 dataset v0.4 (Zenodo record 4269607). It adds resumable verified
downloads, a persistent cache, an install lock, staging and atomic promotion,
an installation manifest, personal/site paths, and shared read-only permissions
without changing the upstream scientific database content.

A small wrapper keeps VirSorter2 configuration in `.virsorter/` under the
current working directory, which is durable across normal TAFFISH container
runs. It also gives `run` a clear preflight error when the selected database is
missing or incomplete. One container-specific patch makes upstream
configuration initialization use that user configuration directory instead of
mutating the installed Python package. The original upstream CLI entry point
remains available as `virsorter-upstream` for diagnosis.

## Supported Interfaces

The app supports the complete public VirSorter2 2.2.4 command surface:

- `run all` for the complete viral identification workflow;
- `run classify` for reclassification of an existing working directory;
- `setup` for the official production database download and preparation;
- `train-feature` and `train-model` for custom classifier training;
- `config` for inspecting and changing upstream configuration;
- `virsorter2-download-db` for versioned personal or site-wide database
  installation and reuse;
- the `dsDNAphage`, `ssDNA`, `RNA`, `NCLDV`, and `lavidaviridae` classifier
  groups exposed by upstream.

The image also contains Snakemake, Prodigal, HMMER, LAST,
`ncbi-genome-download`, mamba/conda, Cookiecutter, Git, and standard shell and
compression helpers needed by these public workflows.

## Database Installation and Sharing

Production analysis needs VirSorter2 database v0.4 from Zenodo record 4269607.
The installed data is approximately 10 GB; the primary compressed file set is
1,537,018,932 bytes. The installer conservatively requires 20 GiB free by
default for downloads, extraction and staging. The database is not inside the
tool image.

Personal installation:

```sh
mkdir -p "$HOME/.local/share/taffish/databases/virsorter2"
TAFFISH_VIRSORTER2_DB_INSTALL_ROOT="$HOME/.local/share/taffish/databases/virsorter2" \
  taf-virsorter2 virsorter2-download-db --jobs 4
```

The wrapper mounts the selected host root read-write at `/db-install` only for
this explicit installer invocation. The helper creates
`record-4269607/` plus a reusable `downloads/record-4269607/` cache.

For one site-wide download, an administrator prepares the standard root for a
single installer account, runs the download once, then makes the completed
copy root-owned and shared read-only:

```sh
sudo mkdir -p /usr/local/share/taffish/databases/virsorter2
sudo chown "$(id -u):$(id -g)" /usr/local/share/taffish/databases/virsorter2
TAFFISH_VIRSORTER2_DB_INSTALL_ROOT=/usr/local/share/taffish/databases/virsorter2 \
  taf-virsorter2 virsorter2-download-db --jobs 4
sudo chown -R root:root /usr/local/share/taffish/databases/virsorter2
sudo chmod -R a+rX /usr/local/share/taffish/databases/virsorter2
```

This avoids depending on whether `sudo` can reach the invoking user's Docker or
rootless Podman service. A site that deliberately runs TAFFISH and its backend
as root may instead execute the installer command itself under `sudo`. With
rootless Podman or Apptainer, the invoking site account must have write
permission to the prepared root while installation runs. Completed directories
are mode `0755` and ordinary files are `0644`, so all users can read the single
site copy while normal analysis mounts it read-only. `/opt/taffish/databases/
virsorter2` is the alternate site root.

The helper performs up to eight parallel downloads, uses byte-range resume,
validates every Zenodo compressed file against the official record, falls back
to the official OSF archive with pinned MD5/SHA256, keeps a reusable cache,
rejects concurrent installation with a lock, extracts into same-filesystem
staging, verifies installed HMM files, writes `TAFFISH_DB_MANIFEST.json`, and
only then promotes `record-4269607`. `--force`, `--remove-downloads`,
`--verify-only`, `--source`, `--min-free-gb`, and `--dry-run` are available.

The original `virsorter setup --skip-deps-install` interface remains packaged
for upstream compatibility. The TAFFISH helper is recommended for large shared
downloads because upstream setup deletes partial downloads after failure and
does not provide the same lock, cache or atomic installation contract.

## Analysis Usage

Show TAFFISH and upstream help:

```sh
taf-virsorter2 --help
taf-virsorter2 -- --help
taf-virsorter2 virsorter run --help
```

Run the full workflow:

```sh
taf-virsorter2 virsorter run \
  --working-dir sample-vs2 \
  --seqfile contigs.fa \
  --jobs 4 \
  --use-conda-off \
  all
```

`--use-conda-off` makes Snakemake use the already packaged tools instead of
creating per-rule Conda environments. It is the recommended mode for this
image. To re-run only classification with new scoring or filtering options,
reuse the same working directory and run `classify`:

```sh
taf-virsorter2 virsorter run \
  -w sample-vs2 -i contigs.fa \
  -j 4 --use-conda-off --min-score 0.7 classify
```

The wrapper discovers a complete database in this order: the explicit
`TAFFISH_VIRSORTER2_DATA_PATH`, the personal path, `/usr/local/share`, then
`/opt/taffish`. It resolves symlinks and mounts the selected directory at
`/db` read-only for Docker, Podman and Apptainer. Set
`TAFFISH_VIRSORTER2_AUTO_MOUNT=0` to disable discovery. A project-specific
database remains supported with the upstream `--db-dir PATH` option; an
explicit upstream option takes precedence over `/db` in the VirSorter2 config.

For custom classifier workflows:

```sh
taf-virsorter2 virsorter train-feature --help
taf-virsorter2 virsorter train-model --help
```

## Command Mode

TAFFISH automatic command mode is enabled. Because `run`, `setup`, and the
training commands are subcommands of `virsorter`, use the explicit and
unambiguous form `taf-virsorter2 virsorter <subcommand> ...`. For an
option-leading argument to the default command, use `taf-virsorter2 --
--help`.

Packaged executables can also be called directly through command mode, for
example `taf-virsorter2 virsorter2-download-db --help`,
`taf-virsorter2 prodigal -h`, or `taf-virsorter2 hmmsearch -h`.

The current automatic command mode does not preserve whitespace inside one
argument, even when the invoking shell quotes it. Keep input, output, database,
and option values whitespace-free. A working directory itself may contain
spaces when paths passed to the command are relative, as in the examples.

## Inputs

`run` requires `--seqfile`. Upstream accepts nucleotide sequence files in
FASTA or FASTQ format, optionally compressed with gzip or bzip2. In normal
use these are assembled contigs rather than raw sequencing reads. Use unique,
whitespace-safe sequence identifiers and retain the original input alongside
the result for reproducibility.

Important options include:

- `--include-groups`: comma-separated classifiers, with no spaces;
- `--min-score` and `--min-length`: reporting filters;
- `--high-confidence-only`: upstream high-confidence criteria;
- `--prep-for-dramv`: additional FASTA and affiliation table for DRAM-v;
- `--provirus-off`: disable provirus boundary detection;
- `--keep-original-seq`: avoid upstream end trimming and circular adjustment.

## Outputs

The directory given by `--working-dir` contains upstream logs, configuration,
intermediates, per-group results, and final outputs. The most commonly used
files include:

- `final-viral-combined.fa`: combined predicted viral sequences;
- `final-viral-score.tsv`: scores and supporting features;
- `final-viral-boundary.tsv`: predicted viral/proviral boundaries;
- `final-viral-combined-for-dramv.fa` and `viral-affi-contigs-for-dramv.tab`
  when `--prep-for-dramv` is enabled.

VirSorter2 predictions are classifier results, not complete taxonomic or
quality assignments. Follow-on quality control such as CheckV and appropriate
domain review remain separate scientific steps.

## Database and Configuration Boundary

Automatic discovery accepts only directories containing `group/`, `hmm/` and
`rbs/`. An explicit `TAFFISH_VIRSORTER2_DATA_PATH` that is absent or incomplete
prints an error. The host path and any symlink target must be visible to the
selected container backend. For unusual layouts, use that override or a manual
backend bind to `/db`; for project data already below the working directory,
pass upstream `--db-dir` explicitly.

The wrapper records the last explicitly supplied database in
`.virsorter/template-config.yaml` below the working directory. Normal shared
analysis does not modify `/db` and can run without network. Only the explicit
installer or upstream `setup` needs network and write access.

## Platform and Resource Notes

Both declared platforms use native Conda packages. The same noarch VirSorter2
package is combined with architecture-specific native builds of HMMER, LAST,
Prodigal, Python, NumPy/SciPy, and their libraries. Memory, CPU, and temporary
storage requirements scale with input size and selected classifier groups.

The image uses a multi-stage build and removes package caches, headers, static
libraries, bytecode caches, and development documentation. Runtime Python
`tests/` directories are retained where required: PuLP 2.7 imports its test
module during normal initialization, and removing it breaks Snakemake.
The configuration patch changes only the destination chosen by upstream
`init_config_template`: it always uses the per-user `.virsorter/` location,
which keeps setup/config state outside the immutable installed package. The
two public training rules read that same upstream `TEMPLATE` selection rather
than a hard-coded package path, so custom configuration remains consistent.

## GUI and Ecosystem Boundary

VirSorter2 2.2.4 exposes no local GUI, browser server, GUI package extra, or GUI
entry point. The publication describes a separately hosted CyVerse/iVirus Web
integration; that remote service is not a redistributable local interface and
is not packaged here. Therefore this is a CLI app and GUI lifecycle rules do
not apply to its runtime.

Internal `scripts/sandbox/` and database-development utilities are not public
stable entry points. Their optional research dependencies, such as clustering
and database-construction tools used only by those internal scripts, are not a
promise of this app. The supported custom training interfaces are the public
`train-feature` and `train-model` commands.

## Validation Scope

The independent offline smoke tests cover:

- exact wrapper, upstream package, commit, and runtime artifact identity;
- help for every public subcommand and identities for core helper tools;
- persistent configuration initialization and retrieval;
- an offline dry-run of the official database setup DAG;
- resumable downloader, checksum-failure, install-lock, staging/promotion,
  manifest, idempotency and shared-permission behavior using local tiny data;
- real-wrapper explicit and standard-path discovery, symlink resolution,
  disabled discovery and read-only `/db` mounting;
- real Prodigal, HMMER, and LAST operations on tiny sequence fixtures;
- a real public `train-model --use-conda-off` workflow and output model;
- a clear missing-database failure before the main workflow starts.

The approximately 10 GB installed production database is not downloaded during
smoke. Tiny installer fixtures prove packaging mechanics, not current remote
availability or end-to-end scientific correctness of a production `run all`.
Those remain explicit extended-validation boundaries.

## Provenance, License, and Citation

- upstream release: <https://github.com/jiarong/VirSorter2/releases/tag/v2.2.4>
- upstream commit: `9f8ae48279ebfb906558b233f6fc84fa5cc1d390`
- source archive SHA256:
  `f9d1c291f773d9c4d70d7ec096e76c21208950d74d7bd5046da7c4a77cd54c07`
- Bioconda artifact: `virsorter-2.2.4-pyhdfd78af_2.tar.bz2`
- Bioconda artifact SHA256:
  `4f5aaf1b084bc88827f0b94df7f2d8f2dbf141fc1a39c5bb45ae2f42286f4de8`
- builder base digest:
  `sha256:e3797091302382ea841498bc93a7b0a50f7c1448333d5e946d2d1608d0c5f43d`
- final base digest:
  `sha256:abd67ffcfa541b485a3dff59865ab629aa048a6c613e639d36e7456b0b229241`
- complete resolved Conda package list:
  `/opt/virsorter2/share/doc/virsorter2/conda-packages.txt` inside the image

TAFFISH packaging files use Apache-2.0. Upstream VirSorter2 retains its
GPL-2.0-or-later terms. Zenodo record 4269607 declares the database dataset
under CC-BY-4.0. Cite Guo et al., *Microbiome* 9:37 (2021), DOI
[`10.1186/s40168-020-00990-y`](https://doi.org/10.1186/s40168-020-00990-y),
PMID [`33522966`](https://pubmed.ncbi.nlm.nih.gov/33522966/).
