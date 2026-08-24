virsorter2 2.2.4-r1

Purpose:
  Identify diverse DNA and RNA viral sequences with VirSorter2 2.2.4.
  The app packages the CLI and runtime tools; database v0.4 is external.

Usage:
  taf-virsorter2 -- --help
  taf-virsorter2 virsorter SUBCOMMAND [OPTIONS]
  taf-virsorter2 virsorter run [OPTIONS] WORKFLOW

Install a personal database once:
  mkdir -p "$HOME/.local/share/taffish/databases/virsorter2"
  TAFFISH_VIRSORTER2_DB_INSTALL_ROOT="$HOME/.local/share/taffish/databases/virsorter2" \
    taf-virsorter2 virsorter2-download-db --jobs 4

Install one site-wide copy:
  sudo mkdir -p /usr/local/share/taffish/databases/virsorter2
  sudo chown "$(id -u):$(id -g)" /usr/local/share/taffish/databases/virsorter2
  TAFFISH_VIRSORTER2_DB_INSTALL_ROOT=/usr/local/share/taffish/databases/virsorter2 \
    taf-virsorter2 virsorter2-download-db --jobs 4
  sudo chown -R root:root /usr/local/share/taffish/databases/virsorter2
  sudo chmod -R a+rX /usr/local/share/taffish/databases/virsorter2

Database behavior:
  The helper installs record-4269607 with resume, verified cache, retries,
  official OSF fallback, lock, staging, manifest and shared read permissions.
  It requires network and normally at least 20 GiB free; --dry-run writes none.
  Normal analysis discovers personal, /usr/local, then /opt site paths and
  mounts the completed database at /db read-only for all supported backends.
  TAFFISH_VIRSORTER2_DATA_PATH selects another complete database.
  TAFFISH_VIRSORTER2_AUTO_MOUNT=0 disables automatic discovery.

Run the complete workflow with the discovered database:
  taf-virsorter2 virsorter run \
    --working-dir sample-vs2 --seqfile contigs.fa \
    --jobs 4 --use-conda-off all

Use a project-specific database explicitly:
  taf-virsorter2 virsorter run \
    -w sample-vs2 -i contigs.fa -d project-db \
    -j 4 --use-conda-off all

Public subcommands:
  run            Run all analysis steps or re-run classification.
  setup          Run the original upstream database setup interface.
  train-feature  Extract features for a custom classifier.
  train-model    Train a custom classifier from feature tables.
  config         Inspect or change VirSorter2 configuration.

Important run options:
  -w, --working-dir DIR   Output and working directory.
  -i, --seqfile FILE      Required FASTA/FASTQ; gzip/bzip2 is accepted.
  -d, --db-dir DIR        Explicit completed database directory.
  -j, --jobs INT          Maximum parallel jobs.
  --include-groups LIST   Comma-separated classifier groups, without spaces.
  --min-score FLOAT       Minimum prediction score.
  --use-conda-off         Use dependency tools already in this image.

Key outputs:
  final-viral-combined.fa   Predicted viral sequences.
  final-viral-score.tsv     Scores and supporting features.
  final-viral-boundary.tsv  Viral and proviral boundary calls.

Packaged commands:
  virsorter, virsorter2-download-db, snakemake, prodigal, HMMER, LAST,
  ncbi-genome-download, mamba/conda, cookiecutter and Git.

Boundaries:
  Database smoke uses tiny local data; it does not download the production
  database or prove a scientific production run. Dataset license is CC-BY-4.0.
  Rootless backends need write access during site installation; analysis is RO.
  Automatic command mode splits whitespace inside one argument; keep paths and
  option values whitespace-free. Predictions are not taxonomy/quality calls.

Detailed documentation:
  https://github.com/taffish/virsorter2

Wrapper options:
  taf-virsorter2 --help       Show this TAFFISH help.
  taf-virsorter2 --version    Show the TAFFISH wrapper version.
  taf-virsorter2 --compile    Print generated shell code.
  taf-virsorter2 -- --help    Show upstream VirSorter2 help.
