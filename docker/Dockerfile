FROM docker.io/mambaorg/micromamba:1.5.10-bookworm-slim@sha256:e3797091302382ea841498bc93a7b0a50f7c1448333d5e946d2d1608d0c5f43d AS builder

ARG VIRSORTER2_VERSION=2.2.4
ARG VIRSORTER2_COMMIT=9f8ae48279ebfb906558b233f6fc84fa5cc1d390
ARG VIRSORTER2_SOURCE_URL=https://codeload.github.com/jiarong/VirSorter2/tar.gz/refs/tags/v2.2.4
ARG VIRSORTER2_SOURCE_SHA256=f9d1c291f773d9c4d70d7ec096e76c21208950d74d7bd5046da7c4a77cd54c07
ARG VIRSORTER2_CONDA_PACKAGE=virsorter-2.2.4-pyhdfd78af_2.tar.bz2
ARG VIRSORTER2_CONDA_URL=https://conda.anaconda.org/bioconda/noarch/virsorter-2.2.4-pyhdfd78af_2.tar.bz2
ARG VIRSORTER2_CONDA_SHA256=4f5aaf1b084bc88827f0b94df7f2d8f2dbf141fc1a39c5bb45ae2f42286f4de8

USER root

RUN set -eux; \
    apt-get -o Acquire::Retries=5 update; \
    apt-get -o Acquire::Retries=5 install -y --no-install-recommends ca-certificates curl; \
    rm -rf /var/lib/apt/lists/*

RUN set -eux; \
    curl --http1.1 --retry 5 --retry-delay 5 --retry-all-errors -fsSL \
      "${VIRSORTER2_SOURCE_URL}" -o /tmp/virsorter2-source.tar.gz; \
    echo "${VIRSORTER2_SOURCE_SHA256}  /tmp/virsorter2-source.tar.gz" | sha256sum -c -; \
    curl --http1.1 --retry 5 --retry-delay 5 --retry-all-errors -fsSL \
      "${VIRSORTER2_CONDA_URL}" -o "/tmp/${VIRSORTER2_CONDA_PACKAGE}"; \
    echo "${VIRSORTER2_CONDA_SHA256}  /tmp/${VIRSORTER2_CONDA_PACKAGE}" | sha256sum -c -; \
    case "$(dpkg --print-architecture)" in \
      amd64) conda_subdir=linux-64 ;; \
      arm64) conda_subdir=linux-aarch64 ;; \
      *) echo "unsupported architecture" >&2; exit 1 ;; \
    esac; \
    mkdir -p "/tmp/virsorter2-channel/${conda_subdir}" /tmp/virsorter2-channel/noarch; \
    cp "/tmp/${VIRSORTER2_CONDA_PACKAGE}" /tmp/virsorter2-channel/noarch/; \
    printf '%s\n' \
      "{\"info\":{\"subdir\":\"${conda_subdir}\"},\"packages\":{},\"packages.conda\":{},\"removed\":[],\"repodata_version\":1}" \
      > "/tmp/virsorter2-channel/${conda_subdir}/repodata.json"; \
    printf '%s\n' \
      "{\"info\":{\"subdir\":\"noarch\"},\"packages\":{\"${VIRSORTER2_CONDA_PACKAGE}\":{\"build\":\"pyhdfd78af_2\",\"build_number\":2,\"depends\":[\"click >=7\",\"conda-package-handling <=1.9\",\"cookiecutter\",\"git\",\"mamba <2\",\"python >=3.6,<=3.10\",\"ruamel.yaml 0.16.*\",\"snakemake-minimal >=5.18,<=5.26\"],\"license\":\"GPL-2.0\",\"md5\":\"6e7ac50254675343113d77b7b4f6ca66\",\"name\":\"virsorter\",\"noarch\":\"python\",\"sha256\":\"${VIRSORTER2_CONDA_SHA256}\",\"size\":105166,\"subdir\":\"noarch\",\"timestamp\":1732777893304,\"version\":\"${VIRSORTER2_VERSION}\"}},\"packages.conda\":{},\"removed\":[],\"repodata_version\":1}" \
      > /tmp/virsorter2-channel/noarch/repodata.json; \
    micromamba create -y -n virsorter2 \
      -c file:///tmp/virsorter2-channel -c conda-forge -c bioconda \
      virsorter="${VIRSORTER2_VERSION}"=pyhdfd78af_2 \
      python=3.8.20 \
      ruamel.yaml=0.16.6 \
      snakemake-minimal=5.26.0 \
      click=8.1.7 \
      git \
      cookiecutter=2.6.0 \
      mamba=1.5.1 \
      last=1654 \
      ncbi-genome-download=0.3.3 \
      prodigal=2.6.3 \
      screed=1.1.3 \
      hmmer=3.4 \
      scikit-learn=0.22.1 \
      imbalanced-learn=0.7.0 \
      pandas=1.2.5 \
      seaborn=0.13.2 \
      numpy=1.23.5 \
      pulp=2.7.0; \
    config_module=/opt/conda/envs/virsorter2/lib/python3.8/site-packages/virsorter/config.py; \
    test "$(grep -Fxc '    if os.access(src_template_ori, os.W_OK):' "$config_module")" -eq 1; \
    sed -i \
      's/^    if os.access(src_template_ori, os.W_OK):$/    if False:  # TAFFISH: persist configuration outside the image./' \
      "$config_module"; \
    grep -Fq 'if False:  # TAFFISH: persist configuration outside the image.' "$config_module"; \
    for train_rule in train-feature.smk train-model.smk; do \
      train_rule_path="/opt/conda/envs/virsorter2/lib/python3.8/site-packages/virsorter/rules/${train_rule}"; \
      test "$(grep -Fxc "src_template = os.path.join(src_config_dir, 'template-config.yaml')" "$train_rule_path")" -eq 1; \
      sed -i \
        "s|^src_template = os.path.join(src_config_dir, 'template-config.yaml')$|from virsorter.config import TEMPLATE\\nsrc_template = TEMPLATE|" \
        "$train_rule_path"; \
      grep -Fq 'src_template = TEMPLATE' "$train_rule_path"; \
    done; \
    mkdir -p \
      /opt/virsorter2/share/doc/virsorter2 \
      /opt/virsorter2/share/licenses/virsorter2 \
      /opt/virsorter2/share/testdata; \
    tar -xzf /tmp/virsorter2-source.tar.gz -C /tmp; \
    cp "/tmp/VirSorter2-${VIRSORTER2_VERSION}/README.md" \
       "/tmp/VirSorter2-${VIRSORTER2_VERSION}/Changelog.md" \
       /opt/virsorter2/share/doc/virsorter2/; \
    cp "/tmp/VirSorter2-${VIRSORTER2_VERSION}/LICENSE" \
       /opt/virsorter2/share/licenses/virsorter2/LICENSE; \
    cp "/tmp/VirSorter2-${VIRSORTER2_VERSION}/test/4seq.fa" \
       /opt/virsorter2/share/testdata/4seq.fa; \
    micromamba list -n virsorter2 > /opt/virsorter2/share/doc/virsorter2/conda-packages.txt; \
    printf '%s\n' \
      "upstream_repo=https://github.com/jiarong/VirSorter2" \
      "upstream_tag=v${VIRSORTER2_VERSION}" \
      "upstream_commit=${VIRSORTER2_COMMIT}" \
      "source_url=${VIRSORTER2_SOURCE_URL}" \
      "source_sha256=${VIRSORTER2_SOURCE_SHA256}" \
      "runtime_package=bioconda::${VIRSORTER2_CONDA_PACKAGE}" \
      "runtime_package_url=${VIRSORTER2_CONDA_URL}" \
      "runtime_package_sha256=${VIRSORTER2_CONDA_SHA256}" \
      "container_patch=Keep configuration in the user directory and make public training rules read that same configuration instead of mutating or hard-coding the installed package." \
      "database_primary=https://zenodo.org/record/4269607" \
      "database_fallback=https://osf.io/v46sc/download" \
      "database_dataset_version=v0.4" \
      "database_zenodo_compressed_bytes=1537018932" \
      "database_osf_sha256=5aa4285a470059b547593dd9ea0bd0adda5fb95e712b3b292f6908767a0a4553" \
      "database_note=The approximately 10 GB production database is not included in this image." \
      > /opt/virsorter2/share/doc/virsorter2/source.txt; \
    micromamba clean --all --yes; \
    rm -rf \
      /opt/conda/envs/virsorter2/include \
      /opt/conda/envs/virsorter2/share/aclocal \
      /opt/conda/envs/virsorter2/share/cmake \
      /opt/conda/envs/virsorter2/share/doc \
      /opt/conda/envs/virsorter2/share/easel/demotic \
      /opt/conda/envs/virsorter2/share/easel/documentation \
      /opt/conda/envs/virsorter2/share/git-gui \
      /opt/conda/envs/virsorter2/share/info \
      /opt/conda/envs/virsorter2/share/man \
      /opt/conda/envs/virsorter2/man; \
    find /opt/conda/envs/virsorter2 -type f \( -name '*.a' -o -name '*.pyc' \) -delete; \
    find /opt/conda/envs/virsorter2 -type d \
      \( -name '__pycache__' -o -name '.pytest_cache' \) -prune -exec rm -rf '{}' '+'; \
    rm -rf /opt/conda/pkgs /tmp/virsorter2-channel /tmp/virsorter2-source.tar.gz \
      "/tmp/${VIRSORTER2_CONDA_PACKAGE}" "/tmp/VirSorter2-${VIRSORTER2_VERSION}"

FROM docker.io/library/debian:12-slim@sha256:abd67ffcfa541b485a3dff59865ab629aa048a6c613e639d36e7456b0b229241

ARG VIRSORTER2_VERSION=2.2.4

LABEL maintainer="taffish@163.com"

ENV DEBIAN_FRONTEND=noninteractive

RUN set -eux; \
    apt-get -o Acquire::Retries=5 update; \
    apt-get -o Acquire::Retries=5 install -y --no-install-recommends \
      bash \
      bzip2 \
      ca-certificates \
      coreutils \
      findutils \
      gawk \
      grep \
      gzip \
      sed \
      tar \
      wget; \
    rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/*

COPY --from=builder /opt/conda/envs/virsorter2 /opt/conda/envs/virsorter2
COPY --from=builder /opt/virsorter2 /opt/virsorter2
COPY docker/virsorter-wrapper.py /usr/local/bin/virsorter
COPY docker/virsorter2-download-db /usr/local/bin/virsorter2-download-db
COPY docker/virsorter2-smoke /usr/local/bin/virsorter2-smoke

ENV PATH=/usr/local/sbin:/usr/local/bin:/opt/conda/envs/virsorter2/bin:/usr/sbin:/usr/bin:/sbin:/bin
ENV MAMBA_ROOT_PREFIX=/opt/conda
ENV PYTHONNOUSERSITE=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV HOME=/root

RUN set -eux; \
    mv /opt/conda/envs/virsorter2/bin/virsorter /opt/conda/envs/virsorter2/bin/virsorter-upstream; \
    chmod 0755 /usr/local/bin/virsorter /usr/local/bin/virsorter2-download-db /usr/local/bin/virsorter2-smoke; \
    ln -s /opt/conda/envs/virsorter2/bin/virsorter-upstream /usr/local/bin/virsorter-upstream; \
    python -c "import importlib.metadata as md; import click, numpy, pandas, ruamel.yaml, screed, sklearn, snakemake; assert md.version('virsorter') == '${VIRSORTER2_VERSION}'"; \
    virsorter2-smoke identity; \
    virsorter2-smoke commands; \
    virsorter2-download-db --dry-run --db-root /tmp/virsorter2-db-plan --min-free-gb 0 \
      | grep -F 'Zenodo record 4269607' >/dev/null; \
    test -s /opt/virsorter2/share/licenses/virsorter2/LICENSE; \
    test -s /opt/virsorter2/share/testdata/4seq.fa

WORKDIR /root

ENTRYPOINT []
CMD []

ENV TAFFISH_ENV=TAFFISH
ENV TAFFISH_NAME=virsorter2
